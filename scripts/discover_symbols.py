"""Discover Yahoo Finance ETF symbols by ISIN/name, then verify a short price history.

A candidate is enabled only when Yahoo identifies it as an ETF, its name has
sufficient token overlap with the repository's instrument name, and a recent
price download succeeds. Unmatched instruments remain pending for review.
"""
from pathlib import Path
import re
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "data" / "price_symbol_map.csv"
UNIVERSE = ROOT / "data" / "etf_universe_candidates.csv"


def tokens(value):
    ignored = {"ucits", "etf", "acc", "accumulating", "usd", "eur", "ucits"}
    return {
        t for t in re.findall(r"[a-z0-9]+", str(value).lower())
        if len(t) > 1 and t not in ignored
    }


def name_similarity(expected, actual):
    a, b = tokens(expected), tokens(actual)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a)


def search_quotes(query):
    try:
        result = yf.Search(query, max_results=10, news_count=0)
        return getattr(result, "quotes", []) or []
    except Exception as exc:
        print(f"SEARCH FAILED {query}: {exc}")
        return []


def verify_history(symbol):
    try:
        frame = yf.download(
            symbol, period="3mo", auto_adjust=True, progress=False,
            actions=False, threads=False
        )
        if frame.empty or "Close" not in frame:
            return False
        close = frame["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        close = pd.to_numeric(close, errors="coerce").dropna()
        return len(close) >= 10 and (close > 0).all()
    except Exception:
        return False


def discover(mapping_path=MAP, universe_path=UNIVERSE):
    mapping = pd.read_csv(mapping_path, dtype=str).fillna("")
    universe = pd.read_csv(universe_path, dtype=str).fillna("")
    names = dict(zip(universe["isin"], universe["name"]))
    changed = []
    for i, row in mapping.iterrows():
        if row["provider_symbol"] and row["provider_symbol_status"].startswith("VERIFIED"):
            continue
        isin = row["isin"]
        expected = names.get(isin) or row["name"]
        quotes = []
        seen = set()
        for query in (isin, expected):
            for quote in search_quotes(query):
                symbol = quote.get("symbol", "")
                if symbol and symbol not in seen:
                    seen.add(symbol)
                    quotes.append(quote)
        ranked = []
        for quote in quotes:
            qtype = str(quote.get("quoteType", "")).upper()
            if qtype and qtype != "ETF":
                continue
            actual = quote.get("longname") or quote.get("shortname") or ""
            score = name_similarity(expected, actual)
            if score >= 0.55:
                ranked.append((score, quote.get("symbol", ""), actual))
        ranked.sort(reverse=True)
        accepted = ""
        for score, symbol, actual in ranked:
            if verify_history(symbol):
                accepted = symbol
                mapping.at[i, "provider_symbol"] = symbol
                mapping.at[i, "provider_symbol_status"] = (
                    f"VERIFIED — Yahoo ETF name match {score:.2f}; recent history tested"
                )
                print(f"VERIFIED {isin} <- {symbol} ({score:.2f}) {actual}")
                changed.append(isin)
                break
        if not accepted:
            mapping.at[i, "provider_symbol_status"] = "PENDING — automatic match/history not conclusive"
            print(f"PENDING {isin}: no sufficiently reliable Yahoo match")
    mapping.to_csv(mapping_path, index=False)
    return changed


if __name__ == "__main__":
    result = discover()
    print(f"New verified symbols: {len(result)}")
