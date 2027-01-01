import unittest
import pandas as pd

from scripts.convert_prices_eur import convert_matrix_to_eur, fx_to_eur


class EurConversionTests(unittest.TestCase):
    def test_eur_series_is_unchanged(self):
        idx = pd.to_datetime(["2026-01-02", "2026-01-05"])
        prices = pd.DataFrame({"A": [100.0, 101.0]}, index=idx)
        mapping = pd.DataFrame([{"isin": "A", "provider_symbol": "AAA.DE"}])
        converted, report = convert_matrix_to_eur(
            prices, mapping, currency_lookup=lambda _: "EUR",
            fx_lookup=lambda *_: self.fail("FX should not be requested")
        )
        pd.testing.assert_series_equal(converted["A"], prices["A"], check_names=False)
        self.assertEqual(report.iloc[0]["status"], "OK")

    def test_foreign_currency_uses_daily_fx_and_forward_fill(self):
        idx = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"])
        prices = pd.DataFrame({"A": [100.0, 100.0, 100.0]}, index=idx)
        fx = pd.Series([0.9, 0.91], index=pd.to_datetime(["2026-01-02", "2026-01-06"]))
        mapping = pd.DataFrame([{"isin": "A", "provider_symbol": "AAA.L"}])
        converted, report = convert_matrix_to_eur(
            prices, mapping, currency_lookup=lambda _: "USD",
            fx_lookup=lambda currency, start: (fx, "USDEUR=X")
        )
        self.assertAlmostEqual(converted.iloc[0, 0], 90.0)
        self.assertAlmostEqual(converted.iloc[1, 0], 90.0)
        self.assertAlmostEqual(converted.iloc[2, 0], 91.0)
        self.assertEqual(report.iloc[0]["quote_currency"], "USD")

    def test_missing_fx_fails_loudly(self):
        idx = pd.to_datetime(["2026-01-02"])
        prices = pd.DataFrame({"A": [100.0]}, index=idx)
        mapping = pd.DataFrame([{"isin": "A", "provider_symbol": "AAA.L"}])
        with self.assertRaises(ValueError):
            convert_matrix_to_eur(
                prices, mapping, currency_lookup=lambda _: "GBP",
                fx_lookup=lambda *_: (_ for _ in ()).throw(ValueError("missing FX"))
            )


if __name__ == "__main__":
    unittest.main()
