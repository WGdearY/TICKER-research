"""Regression tests for the Project 2 calculation engine.

Run from this directory with: python3 -m unittest -v test_engine.py
"""

import unittest
from pathlib import Path

import engine


PROJECT_DIR = Path(__file__).parent
DATA_DIR = PROJECT_DIR / "data"


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets = engine.load_assets(str(DATA_DIR / "asset_statistics.csv"))
        cls.names = [row["asset"] for row in cls.assets]
        cls.corr = engine.load_correlation(str(DATA_DIR / "correlation.csv"), cls.names)
        cls.signal = engine.load_signal_csv(str(DATA_DIR / "signal_data.csv"))

    def test_covariance_known_cells(self):
        vols = [row["volatility"] / 100 for row in self.assets]
        cov = engine.build_covariance(vols, self.corr)
        self.assertAlmostEqual(cov[0][0], 0.0036, places=8)
        self.assertAlmostEqual(cov[2][3], 0.027, places=8)

    def test_mechanics_probe_is_40_60_and_fully_invested(self):
        vols = [row["volatility"] for row in self.assets]
        weights = engine.constrained_iv(vols, 0.40, 0.60, [0, 1], [2, 3])
        self.assertAlmostEqual(sum(weights), 1.0, places=10)
        self.assertAlmostEqual(sum(weights[:2]), 0.40, places=10)
        self.assertAlmostEqual(sum(weights[2:]), 0.60, places=10)
        self.assertEqual([round(weight * 100, 2) for weight in weights], [24.0, 16.0, 31.58, 28.42])

    def test_frozen_holdout_rejects_rule(self):
        dev_start, dev_end, hold_start, hold_end = engine.split_dev_holdout(self.signal, 12)
        dev = engine.run_backtest(self.signal, dev_start, dev_end, 1, 0.10, 0.30, "bills")
        hold = engine.run_backtest(self.signal, hold_start, hold_end, 1, 0.10, 0.30, dev["final_position"])
        placebo = engine.run_backtest(self.signal, hold_start, hold_end, 1, 0.10, 0.30, "bills", True)
        self.assertEqual((dev_start, dev_end, hold_start, hold_end), ("2024-10", "2025-09", "2025-10", "2026-09"))
        self.assertAlmostEqual(hold["net_pct"], -1.86, places=2)
        self.assertAlmostEqual(hold["bh_pct"], 8.21, places=2)
        self.assertGreater(placebo["net_pct"], hold["net_pct"])


if __name__ == "__main__":
    unittest.main()
