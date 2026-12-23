"""Local QuantLab replay. Only the locally trained bundles are deserialized."""
import io
import json
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse

from features_v4 import FEATURES, MODELS, OPTIONS, SPOT, build_v4_dataset, ist
from train_v4 import FILES, score, pnl
from catboost import Pool
from costs_nse_2026 import compute_nse_trade_pnl

ROOT = Path(__file__).resolve().parent
LIMIT = 8 * 1024 * 1024
MAX_ROWS = 50_000
REQUIRED = OPTIONS + SPOT[1:]
app = FastAPI(title="QuantLab V4.0", description="NIFTY option research replay")


@lru_cache(maxsize=1)
def engines(report_mtime):
    bundles = [joblib.load(MODELS / (name + ".joblib")) for name in FILES]
    if any(bundle["features"] != FEATURES for bundle in bundles):
        raise RuntimeError("The feature schema changed. Retrain with python run_v4.py")
    return bundles


def read_slice(filename, content):
    if len(content) > LIMIT:
        raise HTTPException(413, "Upload a file smaller than 8 MiB")
    file = io.BytesIO(content)
    if filename.lower().endswith(".csv"):
        frame = pd.read_csv(file, nrows=MAX_ROWS + 1, usecols=lambda col: col in REQUIRED)
    elif filename.lower().endswith(".parquet"):
        pf = pq.ParquetFile(file)
        size = sum(pf.metadata.row_group(i).total_byte_size for i in range(pf.num_row_groups))
        if pf.metadata.num_rows > MAX_ROWS or size > 8 * LIMIT:
            raise HTTPException(413, "Parquet exceeds the 50,000 row or 64 MiB decoded limit")
        frame = pf.read(columns=REQUIRED).to_pandas(ignore_metadata=True)
    else:
        raise HTTPException(415, "Choose CSV or Parquet")
    if len(frame) > MAX_ROWS:
        raise HTTPException(413, "Maximum 50,000 bars")
    missing = set(REQUIRED) - set(frame)
    if missing:
        raise HTTPException(422, "Missing columns " + ", ".join(sorted(missing)))
    return frame


def predict(frame):
    frame.timestamp = ist(frame.timestamp)
    if frame.empty or frame.timestamp.dt.normalize().nunique() != 1 or frame.expiry.nunique() != 1:
        raise ValueError("Use a single NIFTY session and expiry")
    for col in set(REQUIRED) - {"timestamp", "expiry", "option_type"}:
        frame[col] = pd.to_numeric(frame[col], errors="raise")
    if (not frame.close.between(frame.low, frame.high).all()
            or not frame.open.between(frame.low, frame.high).all()
            or not frame.spot_close.between(frame.spot_low, frame.spot_high).all()):
        raise ValueError("Inconsistent high, low, open or close prices")
    d = build_v4_dataset(frame[OPTIONS], frame[SPOT], targets=False)
    latest = frame.timestamp.max()
    d = d.loc[d.timestamp.eq(latest)].copy()
    if d.empty:
        raise ValueError("Need 31 continuous traded minutes, spot and paired CE/PE at the latest bar")
    if d.min_from_open.iat[0] > 343 or d.dte_days.iat[0] > 7:
        raise ValueError("Use a weekly expiry within 7 days and a latest bar by 14:58 IST")
    d["distance"] = (d.strike - d.spot_close).abs()
    d = d.sort_values(["distance", "strike", "option_type"]).head(50)
    bundles = engines((MODELS / "v4_report.json").stat().st_mtime_ns)
    out = score(d, bundles)
    contributions = bundles[0]["model"].get_feature_importance(
        Pool(d[FEATURES]), type="ShapValues", thread_count=2)[:, 1, :-1]
    out["regime_signal"] = out.signal.map({0: "NO_TRADE", 1: "BULLISH_EXPANSION", -1: "BEARISH_EXPANSION"})
    out["mispricing"] = out.close - out.fair
    out["timestamp"] = (out.timestamp + pd.Timedelta(minutes=1)).dt.strftime("%Y-%m-%d %H:%M")
    out["expiry"] = out.expiry.dt.strftime("%Y-%m-%d")
    cols = """timestamp expiry strike option_type spot_close close iv iv_hat fair mispricing p10 p50 p90
              lower upper rv_hat delta gamma theta vega atm_straddle pcr_oi skew bear chop bull slot regime_signal""".split()
    names = dict(close="market_px", fair="fair_px_15m", iv_hat="iv_15m", rv_hat="rv_30m",
                 p10="range_30m_p10", p50="range_30m_p50", p90="range_30m_p90")
    records = json.loads(out[cols].rename(columns=names).to_json(orient="records"))
    for row, weights in zip(records, contributions):
        row["drivers"] = [(FEATURES[i], float(weights[i])) for i in np.argsort(-abs(weights))[:4]]
        row["cost"] = compute_nse_trade_pnl([row["timestamp"]], [row["market_px"]],
            [row["market_px"]], [1], expiries=[row["expiry"]])["cost_per_unit"]
        history = frame.loc[(frame.strike == row["strike"]) & (frame.option_type == row["option_type"])]
        history = history.drop_duplicates("timestamp").sort_values("timestamp")
        times = (history.timestamp + pd.Timedelta(minutes=1)).dt.strftime("%H:%M")
        row["candles"] = history[["open","high","low","close","volume"]].astype(float).values.tolist()
        row["history"] = list(zip(times, history.close.astype(float)))
    return records


@app.get("/")
def home():
    return FileResponse(ROOT / "dashboard.html")


@app.get("/report")
def report():
    return FileResponse(MODELS / "v4_report.json")


@app.get("/sample.csv")
def sample():
    return FileResponse(MODELS / "example.csv", filename="nifty_sample.csv")


@app.get("/demo")
def demo():
    return predict(pd.read_csv(MODELS / "example.csv"))


@app.post("/predict")
def predict_csv(file: UploadFile):
    try:
        return predict(read_slice(file.filename or "", file.file.read(LIMIT + 1)))
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, OSError, OverflowError, AttributeError, pa.ArrowException) as exc:
        raise HTTPException(422, "Check the sample format. " + str(exc)[:180]) from exc


@app.get("/playback")
def playback():
    slots = pd.read_parquet(MODELS / "slots.parquet")
    bundles = engines((MODELS / "v4_report.json").stat().st_mtime_ns)
    probs = bundles[2]["model"].predict_proba(slots[FEATURES])
    return dict(times=slots.timestamp.dt.strftime("%d %b · %H:%M").tolist(),
                strongest=int(np.maximum(probs[:, 0], probs[:, 2]).argmax()),
                opening=int(slots.index[(slots.min_from_open == 30) & (slots.target_regime_30m == 1)][0]),
                midday=int(slots.index[(slots.min_from_open.between(150, 250)) & (slots.target_regime_30m == 0)][0]))


@app.get("/playback/{index}")
def play(index: int, reveal: bool = False):
    slots = pd.read_parquet(MODELS / "slots.parquet")
    if not 0 <= index < len(slots):
        raise HTTPException(404, "Unknown replay")
    row = slots.iloc[index]
    bars = pd.read_parquet(MODELS / "bars.parquet")
    contract = bars[(bars.strike == row.strike) & (bars.option_type == "CE")]
    if reveal:
        future = contract[contract.timestamp.between(row.timestamp + pd.Timedelta(minutes=1),
                          row.timestamp + pd.Timedelta(minutes=31))].sort_values("timestamp")
        return dict(candles=future[["open","high","low","close","volume"]].values.tolist(),
                    realized=row.target_range_30m, exit=row.exit_px_30m, price=row.future_px_15m,
                    move=row.exit_px_30m-row.entry_px_30m)
    prefix = bars[bars.timestamp.between(row.session_date, row.timestamp)]
    match = next(r for r in predict(prefix.copy()) if r["strike"] == row.strike and r["option_type"] == "CE")
    return dict(match, radius=row.radius)


@app.get("/costs")
def costs():
    d = pd.read_csv(MODELS / "replay.csv").dropna(subset=["entry_px_30m","exit_px_30m"])
    d.timestamp = pd.to_datetime(d.timestamp)
    d.expiry = pd.to_datetime(d.expiry)
    result = {}
    for key, side in [("Filtered", d.signal), ("Unfiltered", d.classification),
                      ("Always short", -np.ones(len(d)))]:
        net = pnl(d, np.asarray(side))
        values = (d.exit_px_30m - d.entry_px_30m) * side
        gross = values[side != 0]
        loss = -gross[gross < 0].sum()
        result[key] = dict(net=net, gross=dict(trades=len(gross),
            win_rate=100*(gross > 0).mean() if len(gross) else None,
            profit_factor=gross[gross > 0].sum()/loss if loss else None,
            net_per_unit=gross.mean() if len(gross) else None, cost_per_unit=0))
    return result



@app.get("/demo.js")
def script():
    return FileResponse(ROOT / "demo.js", media_type="text/javascript")
