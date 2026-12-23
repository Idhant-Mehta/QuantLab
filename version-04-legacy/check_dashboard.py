"""Run after training with python -m unittest -v check_dashboard."""
import json
import unittest

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from app_v4 import app, MODELS
from bs_greeks import bs_price_and_greeks, implied_volatility_vec
from costs_nse_2026 import compute_nse_trade_pnl, get_nifty_lot_size, get_sell_stt_rate
from features_v4 import FEATURES, OPTIONS, SPOT, build_v4_dataset


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.raw = pd.read_csv(MODELS / "example.csv", parse_dates=["timestamp"])
        cls.full = build_v4_dataset(cls.raw[OPTIONS], cls.raw[SPOT])
        cls.report = json.loads((MODELS / "v4_report.json").read_text())

    def test_inversion(self):
        spot, strikes, years = np.array([24000.] * 2), np.array([23950., 24050.]), np.array([4/365] * 2)
        calls = np.array([True, False])
        reference = np.array([.16, .35])
        px = bs_price_and_greeks(spot, strikes, years, .065, reference, calls)["price"]
        np.testing.assert_allclose(implied_volatility_vec(px, spot, strikes, years, calls), reference, atol=1e-6)
        self.assertTrue(np.isnan(implied_volatility_vec([0, 25000], spot, strikes, years, calls)).all())

    def test_costs(self):
        np.testing.assert_equal(get_nifty_lot_size(["2025-12-30", "2026-01-06"]), [75, 65])
        np.testing.assert_equal(get_sell_stt_rate(["2026-03-31", "2026-04-01"]), [.001, .0015])
        r = compute_nse_trade_pnl(["2026-04-01"], [110], [100], [-1])
        self.assertAlmostEqual(r["net_per_unit"], 10 - (.165 + .003 + 1.18*(40/65 + .0003563*210) + .3))
        self.assertIsNone(compute_nse_trade_pnl(["2026-04-01"], [110], [100], [0])["net_per_unit"])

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

    def test_upload_formats(self):
        demo = self.client.get("/demo").json()
        self.assertTrue(len(demo) >= 2)
        for name, data in [("input.csv", self.client.get("/sample.csv").content),
                           ("input.parquet", self.raw.to_parquet(index=False))]:
            response = self.client.post("/predict", files={"file": (name, data)})
            self.assertEqual(response.status_code, 200, response.text[:200])
            self.assertEqual(demo, response.json())
        self.assertEqual(self.client.post("/predict", files={"file": ("bad.csv", b"a,b\n1,2")}).status_code, 422)
        self.assertEqual(self.client.post("/predict", files={"file": ("bad.parquet", b"bad")}).status_code, 422)

    def test_replay(self):
        self.assertEqual(len(self.report["by_expiry"]), self.report["test_expiries"])
        slots = pd.read_csv(MODELS / "replay.csv", parse_dates=["timestamp"])
        self.assertLessEqual(slots.groupby(slots.timestamp.dt.date).size().max(), 8)
        self.assertTrue(slots.timestamp.diff().dropna().ge(pd.Timedelta(minutes=40)).all())
        for fold in self.report["folds"]:
            self.assertLess(fold["train_through"], fold["calibration_through"])
            self.assertLess(fold["calibration_through"], fold["test_through"])
            if fold["threshold"] is None:
                self.assertEqual(fold["metrics"]["pnl"]["trades"], 0)


    def test_playback(self):
        picks = self.client.get("/playback").json()
        for name in ("opening", "midday", "strongest"):
            url = "/playback/" + str(picks[name])
            row = self.client.get(url).json()
            self.assertNotIn("exit", row)
            self.assertEqual(len(row["drivers"]), 4)
            future = self.client.get(url + "?reveal=true").json()
            self.assertEqual(len(future["candles"]), 31)
            self.assertEqual(future["exit"], future["candles"][-1][3])
            self.assertEqual(future["price"], future["candles"][15][3])
        costs = self.client.get("/costs").json()["Unfiltered"]
        self.assertAlmostEqual(costs["gross"]["net_per_unit"], costs["net"]["gross_per_unit"])
        self.assertAlmostEqual(costs["net"]["net_per_unit"], self.report["test"]["ungated"]["net_per_unit"])
