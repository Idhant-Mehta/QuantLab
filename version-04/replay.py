"""Build historical playback inputs independently of the forecast features."""
import pandas as pd
from features_v4 import MODELS


def prepare(df, options, spot):
    expiries = sorted(df.expiry.unique())
    start = int(.85 * len(expiries))
    split = start + (len(expiries) - start + 1)//2
    ncal = start - int(.70 * len(expiries))
    cal = df[df.expiry.isin(expiries[split-ncal:split])]
    # Empirical, symmetric terminal-price interval centered on last close.
    scale = ((cal.exit_px_30m - cal.close).abs()/cal.past_range.clip(lower=.05)).quantile(.8)
    examples = df[df.slot & df.expiry.isin(expiries[split:])].dropna(subset=["exit_px_30m"]).sort_values("timestamp").copy()
    examples["radius"] = scale * examples.past_range.clip(lower=.05)
    examples.to_parquet(MODELS/"slots.parquet", index=False)
    options[options.timestamp.dt.normalize().isin(examples.session_date)].merge(
        spot, on="timestamp").to_parquet(MODELS/"bars.parquet", index=False)


