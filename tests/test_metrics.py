import unittest
import numpy as np
import pandas as pd
from src.metrics import calculate_metrics, correlation_matrix


class MetricsTests(unittest.TestCase):
    def setUp(self):
        idx = pd.bdate_range("2024-01-01", periods=300)
        self.prices = pd.DataFrame({
            "ETF_A": 100 * (1.001 ** np.arange(300)),
            "ETF_B": 100 * (1.0005 ** np.arange(300)),
        }, index=idx)

    def test_metrics_columns_and_positive_trend(self):
        result = calculate_metrics(self.prices)
        self.assertIn("annualized_return", result.columns)
        self.assertGreater(result.loc["ETF_A", "annualized_return"], 0)
        self.assertGreater(result.loc["ETF_A", "momentum_12_1"], 0)

    def test_correlation(self):
        result = correlation_matrix(self.prices, min_periods=60)
        self.assertAlmostEqual(result.loc["ETF_A", "ETF_B"], 1.0, places=6)

    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            calculate_metrics(pd.DataFrame())


if __name__ == "__main__":
    unittest.main()
