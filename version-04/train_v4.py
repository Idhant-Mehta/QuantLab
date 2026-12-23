"""Expanding weekly replays. The API uses the exact final fold, including its cutoff."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRegressor
from sklearn.metrics import classification_report, confusion_matrix, mean_absolute_error, r2_score

from bs_greeks import bs_price_and_greeks
from costs_nse_2026 import compute_nse_trade_pnl
from features_v4 import FEATURES, RATE, YEAR

PARAMS = dict(iterations=180, depth=5, learning_rate=.065, random_seed=42,
              verbose=False, allow_writing_files=False, thread_count=4)
FILES = ["engine_a_range", "engine_b_iv", "engine_c_regime"]


def cutoff_signal(p, threshold):
    if threshold is None:
        return np.zeros(len(p), dtype=int)
    return np.where(p.max(axis=1) >= threshold, p.argmax(axis=1) - 1, 0)


def pnl(d, signal):
    valid = d.exit_px_30m.notna().to_numpy()
    result = compute_nse_trade_pnl(d.timestamp, d.entry_px_30m, d.exit_px_30m,
                                   np.where(valid, signal, 0), expiries=d.expiry)
    result["unpriced_signals"] = int(((signal != 0) & ~valid).sum())
    return result


def choose_threshold(model, cal):
    candidates = cal[cal.slot]
    if candidates.empty:
        return None, []
    p = model.predict_proba(candidates[FEATURES])
    grid = []
    minimum = max(50, 2 * cal.session_date.nunique())
    for threshold in range(35, 86, 5):
        stats = pnl(candidates, cutoff_signal(p, threshold / 100))
        grid.append(dict(threshold=threshold / 100, **stats))
    usable = [row for row in grid if row["trades"] >= minimum and row["net_per_unit"] > 0]
    best = max(usable, key=lambda row: row["net_per_unit"], default={})
    return best.get("threshold"), grid


def fit(train, cal):
    a = train.dropna(subset=["target_range_30m", "target_rv_30m"])
    quantile = CatBoostRegressor(loss_function="MultiQuantile:alpha=0.1,0.5,0.9", **PARAMS)
    quantile.fit(a[FEATURES], a.target_range_30m)
    rv = CatBoostRegressor(**PARAMS).fit(a[FEATURES], a.target_rv_30m)
    valid = cal.dropna(subset=["target_range_30m"])
    lo, mid, hi = np.sort(quantile.predict(valid[FEATURES]), axis=1).T
    width = np.maximum(hi - lo, .01)
    scores = np.maximum(lo - valid.target_range_30m, valid.target_range_30m - hi) / width
    adjustment = float(np.quantile(scores, .80, method="higher"))
    # Predict change, so the reference level is today's observed IV.
    b = train.dropna(subset=["target_iv_15m"])
    iv = CatBoostRegressor(**PARAMS).fit(b[FEATURES], b.target_iv_15m - b.iv)
    c = train.dropna(subset=["target_regime_30m"])
    regime = CatBoostClassifier(loss_function="MultiClass", **PARAMS)
    regime.fit(c[FEATURES], c.target_regime_30m.astype(int))
    if list(regime.classes_) != [-1, 0, 1]:
        raise ValueError("Need all three regime classes")
    threshold, grid = choose_threshold(regime, cal)
    return (dict(model=quantile, rv=rv, adjustment=adjustment),
            dict(model=iv), dict(model=regime, threshold=threshold,
                                majority=int(c.target_regime_30m.mode().iat[0]))), grid


def score(d, engines):
    a, b, c = engines
    X = d[FEATURES]
    out = d.copy()
    lo, mid, hi = np.sort(np.maximum(a["model"].predict(X), 0), axis=1).T
    offset = a["adjustment"] * np.maximum(hi - lo, .01)
    out["p10"], out["p50"], out["p90"] = lo, mid, hi
    out["lower"] = np.clip(lo - offset, 0, mid)
    out["upper"] = np.maximum(hi + offset, mid)
    out["rv_hat"] = np.maximum(a["rv"].predict(X), 0)
    out["iv_hat"] = np.clip(d.iv + b["model"].predict(X), .01, 4.)
    out["fair"] = bs_price_and_greeks(
        d.spot_close.to_numpy(), d.strike.to_numpy(), d.T_years.to_numpy() - 16 / YEAR,
        RATE, out.iv_hat.to_numpy(), d.is_call.to_numpy(bool))["price"]
    p = c["model"].predict_proba(X)
    out[["bear", "chop", "bull"]] = p
    out["classification"] = p.argmax(axis=1) - 1
    out["majority"] = c["majority"]
    out["signal"] = np.where(d.slot, cutoff_signal(p, c["threshold"]), 0)
    return out


def evaluate(d):
    a = d.dropna(subset=["target_range_30m"])
    b = d.dropna(subset=["target_iv_15m"])
    c = d[d.slot]
    labeled = c.dropna(subset=["target_regime_30m"])
    y = labeled.target_regime_30m
    pred = labeled.classification
    days = d.session_date.nunique()
    trades = pnl(c, c.signal.to_numpy())
    return dict(
        sessions=days, eligible_rows=len(d), range_rows=len(a), iv_rows=len(b),
        range_r2=r2_score(a.target_range_30m, a.p50),
        range_mae=mean_absolute_error(a.target_range_30m, a.p50),
        range_baseline=mean_absolute_error(a.target_range_30m, a.past_range),
        coverage=100 * a.target_range_30m.between(a.lower, a.upper).mean(),
        width=(a.upper - a.lower).mean(),
        raw_coverage=100 * a.target_range_30m.between(a.p10, a.p90).mean(),
        rv_r2=r2_score(a.target_rv_30m, a.rv_hat),
        rv_mae=100 * mean_absolute_error(a.target_rv_30m, a.rv_hat),
        rv_baseline=100 * mean_absolute_error(a.target_rv_30m, a.past_rv),
        iv_r2=r2_score(b.target_iv_15m, b.iv_hat),
        iv_mae=100 * mean_absolute_error(b.target_iv_15m, b.iv_hat),
        iv_baseline=100 * mean_absolute_error(b.target_iv_15m, b.iv),
        price_mae=mean_absolute_error(b.future_px_15m, b.fair),
        price_baseline=mean_absolute_error(b.future_px_15m, b.close),
        candidates=len(c), labeled_slots=len(y),
        accuracy=100 * (y == pred).mean(), majority_accuracy=100 * (y == labeled.majority).mean(),
        classification=classification_report(y, pred, labels=[-1, 0, 1], target_names=["bear","chop","bull"],
                                              output_dict=True, zero_division=0),
        confusion=confusion_matrix(y, pred, labels=[-1, 0, 1]).tolist(),
        trades_per_day=trades["trades"] / days, pnl=trades,
        ungated=pnl(c, c.classification.to_numpy()), always_short=pnl(c, -np.ones(len(c))))


def train_and_evaluate(df, out_dir="models"):
    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)
    expiries = sorted(df.expiry.unique())
    start = int(.85 * len(expiries))
    ncal = start - int(.70 * len(expiries))
    if ncal < 2 or len(expiries) - start < 2:
        raise ValueError("Too few distinct expiries for two replays")
    folds, predictions = [], []
    for block in np.array_split(expiries[start:], 2):
        train = df[df.expiry.isin(expiries[:start-ncal])]
        cal = df[df.expiry.isin(expiries[start-ncal:start])]
        test = df[df.expiry.isin(block)]
        if not (train.timestamp.max() < cal.timestamp.min() and cal.timestamp.max() < test.timestamp.min()):
            raise ValueError("Trading dates overlap between expiry groups")
        print(f"Training on {len(train):,} rows through {train.expiry.max().date()}", flush=True)
        engines, grid = fit(train, cal)
        predictions.append(score(test, engines))
        folds.append(dict(train_through=str(train.expiry.max().date()),
                          calibration_through=str(cal.expiry.max().date()),
                          test_through=str(test.expiry.max().date()),
                          threshold=engines[2]["threshold"], grid=grid, metrics=evaluate(predictions[-1])))
        start += len(block)
    scored = pd.concat(predictions).sort_values("timestamp")
    report = dict(rows=len(df), sessions=df.session_date.nunique(), features=FEATURES,
                  test_start=str(scored.session_date.min().date()), test_end=str(scored.session_date.max().date()),
                  test_expiries=scored.expiry.nunique(), folds=folds, test=evaluate(scored),
                  by_expiry={str(k.date()): evaluate(v) for k, v in scored.groupby("expiry")})
    data = json.dumps(report, indent=2, allow_nan=False)
    for name, engine in zip(FILES, engines):
        joblib.dump(dict(features=FEATURES, **engine), dest / (name + ".joblib"))
    (dest / "v4_report.json").write_text(data, encoding="utf8")
    scored.loc[scored.slot, ["timestamp", "expiry", "strike", "entry_px_30m", "exit_px_30m",
                              "bear", "chop", "bull", "classification", "target_regime_30m",
                              "signal"]].to_csv(dest / "replay.csv", index=False)
    return report

