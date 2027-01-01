import unittest

from scripts.discover_symbols import name_similarity, tokens


class SymbolDiscoveryTests(unittest.TestCase):
    def test_tokens_ignore_generic_fund_words(self):
        self.assertIn("world", tokens("iShares MSCI World UCITS ETF Acc"))

    def test_exact_or_close_name_scores_high(self):
        score = name_similarity(
            "iShares Core MSCI World UCITS ETF",
            "iShares Core MSCI World ETF"
        )
        self.assertGreaterEqual(score, 0.75)

    def test_unrelated_name_scores_low(self):
        score = name_similarity(
            "iShares Core MSCI World UCITS ETF",
            "Vanguard EUR Corporate Bond Fund"
        )
        self.assertLess(score, 0.55)


if __name__ == "__main__":
    unittest.main()
