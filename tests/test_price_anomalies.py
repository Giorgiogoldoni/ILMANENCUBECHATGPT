import unittest
import pandas as pd
from src.metrics import remove_isolated_price_spikes, calculate_metrics

class IsolatedSpikeTests(unittest.TestCase):
    def test_masks_one_day_spike_that_reverses(self):
        idx = pd.date_range("2026-01-01", periods=5, freq="D")
        prices = pd.DataFrame({"ETF": [100, 101, 2100, 102, 103]}, index=idx)
        clean, report = remove_isolated_price_spikes(prices)
        self.assertTrue(pd.isna(clean.iloc[2, 0]))
        self.assertEqual(int(report.loc["ETF", "isolated_spike_count"]), 1)
        self.assertEqual(float(prices.iloc[2, 0]), 2100.0)

    def test_keeps_real_persistent_price_move(self):
        idx = pd.date_range("2026-01-01", periods=4, freq="D")
        prices = pd.DataFrame({"ETF": [100, 101, 200, 202]}, index=idx)
        clean, report = remove_isolated_price_spikes(prices)
        self.assertEqual(float(clean.iloc[2, 0]), 200.0)
        self.assertEqual(int(report.loc["ETF", "isolated_spike_count"]), 0)

    def test_metrics_ignore_masked_spike(self):
        idx = pd.date_range("2026-01-01", periods=5, freq="D")
        prices = pd.DataFrame({"ETF": [100, 101, 2100, 102, 103]}, index=idx)
        clean, _ = remove_isolated_price_spikes(prices)
        result = calculate_metrics(clean)
        self.assertLess(float(result.loc["ETF", "annualized_volatility"]), 1.0)

if __name__ == "__main__":
    unittest.main()
