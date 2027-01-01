import unittest
from unittest.mock import patch
import pandas as pd

from scripts.fetch_prices import load_verified_symbols, download_prices


class PriceIngestionTests(unittest.TestCase):
    def test_only_verified_symbols_are_loaded(self):
        symbols = load_verified_symbols()
        self.assertEqual(symbols["IE00B4L5Y983"], "SWDA.MI")
        self.assertEqual(symbols["IE00BKM4GZ66"], "EIMI.MI")
        self.assertEqual(symbols["IE00BP3QZ825"], "IWMO.MI")
        self.assertEqual(symbols["IE00BG47KH54"], "VAGF.MI")
        self.assertEqual(symbols["IE00B52MJY50"], "CSPXJ.MI")
        self.assertEqual(symbols["IE00BP3QZB59"], "IWVL.MI")
        self.assertEqual(len(symbols), 25)
        self.assertEqual(symbols["LU0290358497"], "XEON.MI")
        self.assertIn("IE00BF4RFH31", symbols)

    @patch("scripts.fetch_prices.yf.download")
    def test_download_returns_isin_column(self, mocked_download):
        idx = pd.to_datetime(["2026-01-02", "2026-01-05"])
        mocked_download.return_value = pd.DataFrame(
            {"Close": [100.0, 101.0]}, index=idx
        )
        prices, failures = download_prices({"IE00B4L5Y983": "SWDA.MI"})
        self.assertEqual(list(prices.columns), ["IE00B4L5Y983"])
        self.assertEqual(len(prices), 2)
        self.assertEqual(failures, [])
        self.assertTrue(mocked_download.call_args.kwargs["auto_adjust"])


if __name__ == "__main__":
    unittest.main()
