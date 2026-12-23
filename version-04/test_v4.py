"""Check V4 on a clean checkout or with the sample produced by training."""
import json
import unittest

import numpy as np
import pandas as pd

from features_v4 import MODELS
from bs_greeks import bs_price_and_greeks, implied_volatility_vec
from features_v4 import FEATURES, OPTIONS, SPOT, build_v4_dataset


def sample_bars():
    sample = MODELS / "example.csv"
    if sample.is_file():
        return pd.read_csv(sample, parse_dates=["timestamp"])
    # Offline test fixture only. Keep both sides of the chain and a full lookback.
    t = np.arange(180)
    spot = 23900 + 8 * np.sin(t / 10)
    frames = []
    for side, sign in (("CE", 1), ("PE", -1)):
        price = 150 + sign * (spot - 23900) / 2 + np.cos(t / 5)
        frames.append(pd.DataFrame({
            "timestamp": pd.date_range("2026-05-27 09:15", periods=len(t), freq="min"),
            "expiry": "2026-06-02", "strike": 23900, "option_type": side,
            "open": price, "close": price, "high": price + 1, "low": price - 1,
            "volume": 1000 + t, "open_interest": 2000 + t,
            "spot_close": spot, "spot_high": spot + 1, "spot_low": spot - 1,
        }))
    return pd.concat(frames, ignore_index=True)


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = sample_bars()
        cls.full = build_v4_dataset(cls.raw[OPTIONS], cls.raw[SPOT])
        cls.report = json.loads((MODELS / "v4_report.json").read_text())

    def test_inversion(self):
        spot, strikes, years = np.array([24000.] * 2), np.array([23950., 24050.]), np.array([4/365] * 2)
        calls = np.array([True, False])
        reference = np.array([.16, .35])
        px = bs_price_and_greeks(spot, strikes, years, .065, reference, calls)["price"]
        np.testing.assert_allclose(implied_volatility_vec(px, spot, strikes, years, calls), reference, atol=1e-6)
        self.assertTrue(np.isnan(implied_volatility_vec([0, 25000], spot, strikes, years, calls)).all())

    def test_prefix_invariance(self):
        cutoff = self.raw.timestamp.max() - pd.Timedelta(minutes=90)
        history = self.raw[self.raw.timestamp <= cutoff]
        prefix = build_v4_dataset(history[OPTIONS], history[SPOT], targets=False)
        def latest(frame):
            return frame.loc[frame.timestamp.eq(cutoff)].set_index(["strike", "option_type"])[FEATURES].sort_index()
        self.assertGreater(len(latest(prefix)), 0)
        pd.testing.assert_frame_equal(latest(prefix), latest(self.full))
        self.assertFalse(any(col.startswith("target") for col in prefix))

    def test_future_window(self):
        row = self.full.dropna(subset=["target_range_30m"]).iloc[0]
        bars = self.raw.loc[(self.raw.strike == row.strike) & (self.raw.option_type == row.option_type)
                            & (self.raw.timestamp > row.timestamp)].sort_values("timestamp")
        future = bars.iloc[1:31]
        self.assertAlmostEqual(row.target_range_30m, future.high.max() - future.low.min())
        self.assertAlmostEqual(row.entry_px_30m, bars.iloc[0].close)
        self.assertAlmostEqual(row.exit_px_30m, bars.iloc[30].close)
        self.assertAlmostEqual(row.future_px_15m, bars.iloc[15].close)
        gap = self.raw[self.raw.timestamp != bars.iloc[1].timestamp]
        gap_df = build_v4_dataset(gap[OPTIONS], gap[SPOT])
        self.assertTrue(gap_df[gap_df.timestamp == row.timestamp].exit_px_30m.isna().all())

    def test_replay(self):
        self.assertEqual(len(self.report["by_expiry"]), self.report["test_expiries"])
        for fold in self.report["folds"]:
            self.assertLess(fold["train_through"], fold["calibration_through"])
            self.assertLess(fold["calibration_through"], fold["test_through"])
            self.assertNotIn("classification", fold["metrics"])
            self.assertTrue(0 <= fold["metrics"]["coverage"] <= 100)

    def test_option_groups(self):
        sides = self.report["by_type"]
        self.assertEqual(set(sides), {"CE", "PE"})
        overall = self.report["test"]
        self.assertEqual(sum(s["range_rows"] for s in sides.values()), overall["range_rows"])
        for key in ("range_mae", "coverage", "coverage90", "width", "width90"):
            weighted = sum(s[key] * s["range_rows"] for s in sides.values())
            self.assertAlmostEqual(weighted / overall["range_rows"], overall[key])

    def test_interval_ordering(self):
        for group in [*self.report["by_expiry"].values(), *self.report["by_type"].values()]:
            self.assertLessEqual(group["coverage"], group["coverage90"])
            self.assertLessEqual(group["coverage90"], 100)
            self.assertLessEqual(group["width"], group["width90"])
