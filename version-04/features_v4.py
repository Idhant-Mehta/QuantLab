"""Minute bars are stamped at open in IST. Features become available at bar close."""
from pathlib import Path
import numpy as np
import pandas as pd

from bs_greeks import bs_price_and_greeks, implied_volatility_vec

RATE = 0.065
MODELS = Path(__file__).resolve().parent / "models"
YEAR = 365 * 24 * 60
KEY = ["expiry", "timestamp"]
CONTRACT = ["expiry", "strike", "option_type"]
OPTIONS = ["timestamp", *CONTRACT, "open", "high", "low", "close", "volume", "open_interest"]
SPOT = ["timestamp", "spot_close", "spot_high", "spot_low"]
FEATURES = """
close is_call log_moneyness abs_moneyness dte_days is_expiry_day min_from_open
iv delta gamma theta vega atm_iv atm_straddle implied_move_pct pcr_oi skew
spot_ret_1m spot_ret_5m spot_ret_15m spot_ret_30m spot_rvol_15m spot_rvol_30m
spot_range_15m spot_mean_dist opt_ret_5m opt_ret_15m iv_chg_5m iv_chg_15m
oi_chg_15m rel_vol_20m past_range past_rv
""".split()


def ist(values):
    time = pd.to_datetime(values)
    if time.dt.tz is not None:
        time = time.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    return time


def load_bars(cache=Path(__file__).resolve().parents[1] / "version-02/data/trademarkk"):
    cache = Path(cache)
    spot = pd.read_parquet(cache / "index/NIFTY.parquet", columns=["timestamp", "close", "high", "low"])
    spot.columns = SPOT
    spot.timestamp = ist(spot.timestamp)
    spot = spot.loc[spot.timestamp.between("2025-11-19", "2026-06-03")].drop_duplicates()
    start = spot.loc[spot.timestamp.dt.strftime("%H:%M") == "09:15"]
    opening = (start.set_index(start.timestamp.dt.strftime("%Y-%m-%d")).spot_close / 50).round() * 50
    previous = "2025-11-18"
    parts = []
    for path in sorted((cache / "options/NIFTY").glob("*.parquet")):
        if previous < path.stem <= "2026-06-02":
            frame = pd.read_parquet(path, columns=OPTIONS + ["trading_day"],
                                    filters=[("trading_day", ">", previous), ("trading_day", "<=", path.stem)])
            near = (frame.strike - frame.trading_day.map(opening)).abs() <= 150
            parts.append(frame.loc[near & frame.expiry.eq(path.stem), OPTIONS])
            previous = path.stem
    if len(parts) != 28:
        raise ValueError("Expected 28 weekly files for Nov 25, 2025 through Jun 2, 2026")
    opt = pd.concat(parts, ignore_index=True).drop_duplicates()
    opt.timestamp = ist(opt.timestamp)
    return opt, spot


def clean(data, columns, key):
    frame = data[columns].drop_duplicates().copy()
    frame.timestamp = ist(frame.timestamp)
    if "expiry" in key:
        frame.expiry = ist(frame.expiry).dt.normalize()
        if not frame.option_type.isin(["CE", "PE"]).all():
            raise ValueError("Use CE and PE for option_type")
    if frame.duplicated(key).any() or frame[key].isna().any().any():
        raise ValueError("Missing or conflicting contract or spot keys")
    for col in set(columns) - set(key) | ({"strike"} & set(columns)):
        frame[col] = pd.to_numeric(frame[col], errors="raise").astype(float)
        if not np.isfinite(frame[col]).all() or (frame[col] < 0).any():
            raise ValueError(f"Invalid {col}")
    t = frame.timestamp
    if not t.eq(t.dt.floor("min")).all():
        raise ValueError("Expected whole-minute bar timestamps")
    frame["min_from_open"] = t.dt.hour * 60 + t.dt.minute - 555
    frame["session_date"] = t.dt.normalize()
    return frame.loc[frame.min_from_open.between(0, 374)].sort_values(key).reset_index(drop=True)


def rolling(frame, column, window, op):
    # Contiguous contract/session segments are sorted. Mask rows with insufficient history.
    return getattr(frame[column].rolling(window), op)().where(frame.age >= window - 1)


def segments(frame, keys):
    boundary = frame.timestamp.diff().ne(pd.Timedelta(minutes=1))
    for key in keys:
        boundary |= frame[key].ne(frame[key].shift())
    frame["segment"] = boundary.cumsum()
    frame["age"] = frame.groupby("segment").cumcount()


def chain_context(df):
    pairs = df[df.volume > 0].pivot(index=KEY + ["strike"], columns="option_type",
                                    values=["close", "iv", "lag_oi"])
    pairs.columns = ["_".join(col) for col in pairs.columns]
    pairs = pairs.dropna(subset=["close_CE", "close_PE"]).reset_index()
    if pairs.empty:
        raise ValueError("Need simultaneous traded CE and PE bars at a common strike")
    spot = df[KEY + ["spot_close"]].drop_duplicates(KEY)
    pairs = pairs.merge(spot, on=KEY)
    pairs["dist"] = (pairs.strike - pairs.spot_close).abs()
    pairs["atm_straddle"] = pairs.close_CE + pairs.close_PE
    pairs["atm_iv"] = (pairs.iv_CE + pairs.iv_PE) / 2
    atm = pairs.sort_values(["dist", "strike"]).drop_duplicates(KEY).set_index(KEY)
    ctx = atm[["atm_straddle", "atm_iv", "strike"]].rename(columns={"strike": "atm_strike"})
    oi = pairs.dropna(subset=["lag_oi_PE", "lag_oi_CE"]).groupby(KEY)[["lag_oi_PE", "lag_oi_CE"]].sum()
    ctx["pcr_oi"] = oi.lag_oi_PE / oi.lag_oi_CE.replace(0, np.nan)
    surface = pairs.set_index(KEY + ["strike"])
    def wing(side, offset):
        idx = pd.MultiIndex.from_frame((ctx.atm_strike + offset).rename("strike").reset_index())
        return surface["iv_" + side].reindex(idx).to_numpy()
    ctx["skew"] = wing("PE", -50) - wing("CE", 50)
    return ctx.reset_index()


def build_v4_dataset(options_df, spot_df, *, targets=True):
    opt = clean(options_df, OPTIONS, CONTRACT + ["timestamp"])
    spot = clean(spot_df, SPOT, ["timestamp"])
    if not {"CE", "PE"}.issubset(opt.option_type.unique()):
        raise ValueError("Include both calls and puts")
    if (spot.spot_low <= 0).any() or (opt.strike <= 0).any():
        raise ValueError("Spot and strike must be positive")
    segments(spot, [])
    g = spot.groupby("segment")
    for w in (1, 5, 15, 30):
        spot[f"spot_ret_{w}m"] = g.spot_close.pct_change(w, fill_method=None)
    for w in (15, 30):
        spot[f"spot_rvol_{w}m"] = rolling(spot, "spot_ret_1m", w, "std")
    spot["spot_range_15m"] = (rolling(spot, "spot_high", 15, "max")
                              - rolling(spot, "spot_low", 15, "min")) / spot.spot_close
    spot["spot_mean_dist"] = 1 - g.spot_close.cumsum() / (spot.age + 1) / spot.spot_close
    df = opt.merge(spot.drop(columns=["segment", "age", "session_date", "min_from_open"]),
                   on="timestamp", validate="many_to_one")
    df["dte_days"] = (df.expiry - df.session_date).dt.days
    df = df.loc[(df.dte_days >= 0) & (df.low > 0) & (df.volume > 0)].reset_index(drop=True)
    if df.empty:
        raise ValueError("No valid trades aligned with spot")
    df["T_years"] = (df.dte_days * 1440 + 374 - df.min_from_open) / YEAR
    df["is_expiry_day"] = (df.dte_days == 0).astype(int)
    df["is_call"] = df.option_type.eq("CE").astype(int)
    args = (df.spot_close.to_numpy(), df.strike.to_numpy(), df.T_years.to_numpy())
    call = df.is_call.to_numpy(bool)
    df["iv"] = implied_volatility_vec(df.close.to_numpy(), *args, call, RATE)
    greeks = bs_price_and_greeks(*args, RATE, df.iv.to_numpy(), call)
    for name in ["delta", "gamma", "theta", "vega"]:
        df[name] = greeks[name]
    df["log_moneyness"] = np.log(df.spot_close / df.strike)
    df["abs_moneyness"] = df.log_moneyness.abs()
    segments(df, CONTRACT)
    gc = df.groupby("segment", sort=False)
    df["lag_oi"] = gc.open_interest.shift().replace(0, np.nan).groupby(df.segment).ffill(limit=4)
    df["oi_chg_15m"] = gc.lag_oi.pct_change(15, fill_method=None)
    for w in (5, 15):
        df[f"opt_ret_{w}m"] = gc.close.pct_change(w, fill_method=None)
        df[f"iv_chg_{w}m"] = gc.iv.diff(w)
    df["rel_vol_20m"] = df.volume / rolling(df, "volume", 20, "mean")
    df["bar_range"] = df.high - df.low
    df["hurdle"] = (1.5 * rolling(df, "bar_range", 15, "mean")).clip(lower=2)
    df["squared"] = np.log(df.close / gc.close.shift()) ** 2
    df["past_rv"] = np.sqrt(rolling(df, "squared", 30, "sum"))
    df["past_range"] = rolling(df, "high", 30, "max") - rolling(df, "low", 30, "min")
    if targets:
        # Enter at t+1 close. A and C span the following 30 completed bars.
        df["target_range_30m"] = gc.past_range.shift(-31)
        df["target_rv_30m"] = gc.past_rv.shift(-31)
        df["target_iv_15m"] = gc.iv.shift(-16)
        df["future_px_15m"] = gc.close.shift(-16)
        df["entry_px_30m"] = gc.close.shift(-1)
        df["exit_px_30m"] = gc.close.shift(-31)
        move = (df.exit_px_30m - df.entry_px_30m) * np.where(call, 1, -1)
        df["target_regime_30m"] = np.sign(move).where(move.abs() >= df.hurdle, 0).where(move.notna())
    ctx = chain_context(df)
    # Keep the latest available row for inference even without any future prices.
    eligible = (df.age >= 30) & df.spot_ret_30m.notna() & (df.close >= 5) & df.iv.notna()
    df = df.loc[eligible].merge(ctx, on=KEY, how="inner", validate="many_to_one")
    df["implied_move_pct"] = df.atm_straddle / df.spot_close
    df["slot"] = (df.min_from_open.between(30, 310) & ((df.min_from_open - 30) % 40 == 0)
                  & df.strike.eq(df.atm_strike) & (df.strike - df.spot_close).abs().le(25)
                  & df.is_call.eq(1))
    return df.replace([np.inf, -np.inf], np.nan)


def training_data():
    options, spot = load_bars()
    print(f"Read {len(options):,} option bars", flush=True)
    df = build_v4_dataset(options, spot)
    # Retain all candidate slots, including missing outcomes, until after selection.
    df = df.loc[(df.min_from_open % 5 == 0) & (df.min_from_open <= 340)].copy()
    sample_time = df.loc[df.slot, "timestamp"].max()
    example = options.loc[options.timestamp.between(sample_time.normalize(), sample_time)]
    MODELS.mkdir(exist_ok=True)
    from replay import prepare
    prepare(df, options, spot)
    example.merge(spot, on="timestamp").to_csv(MODELS / "example.csv", index=False)
    return df


