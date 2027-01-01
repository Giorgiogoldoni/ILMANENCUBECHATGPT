"""Conservatively discover Yahoo ETF symbols and prefer liquid daily history."""
from pathlib import Path
import re
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "data" / "price_symbol_map.csv"
UNIVERSE = ROOT / "data" / "etf_universe_candidates.csv"
MIN_RECENT_OBSERVATIONS = 55
QUALITY = ROOT / "reports" / "data_quality.csv"


def tokens(value):
    ignored = {"ucits", "etf", "acc", "accumulating", "usd", "eur"}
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
    if not query:
        return []
    try:
        result = yf.Search(query, max_results=15, news_count=0)
        return getattr(result, "quotes", []) or []
    except Exception as exc:
        print(f"SEARCH FAILED {query}: {exc}")
        return []


def recent_observations(symbol):
    try:
        frame = yf.download(
            symbol, period="3mo", auto_adjust=True, progress=False,
            actions=False, threads=False
        )
        if frame.empty or "Close" not in frame:
            return 0
        close = frame["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        close = pd.to_numeric(close, errors="coerce").dropna()
        return int((close > 0).sum())
    except Exception:
        return 0


def discover(mapping_path=MAP, universe_path=UNIVERSE):
    mapping = pd.read_csv(mapping_path, dtype=str).fillna("")
    universe = pd.read_csv(universe_path, dtype=str).fillna("")
    names = dict(zip(universe["isin"], universe["name"]))
    tickers = dict(zip(universe["isin"], universe["ticker"]))
    quality = pd.read_csv(QUALITY, dtype={"isin": str}).set_index("isin") if QUALITY.exists() else pd.DataFrame()

    changed = []
    for i, row in mapping.iterrows():
        isin = row["isin"]
        expected = names.get(isin) or row["name"]
        current = row["provider_symbol"]
        current_count = recent_observations(current) if current else 0
        historical_gap = float(quality.loc[isin, "missing_ratio"]) if not quality.empty and isin in quality.index else 0.0

        # Keep a healthy daily series; retry symbols with poor full-history coverage.
        if current and current_count >= MIN_RECENT_OBSERVATIONS and historical_gap <= 0.15:
            continue

        candidates = {}
        if current:
            candidates[current] = (1.0, current, "existing symbol")
        queries = (isin, expected, row.get("listing_ticker", ""), tickers.get(isin, ""))
        for query in queries:
            for quote in search_quotes(query):
                symbol = quote.get("symbol", "")
                if not symbol or symbol in candidates:
                    continue
                qtype = str(quote.get("quoteType", "")).upper()
                if qtype and qtype != "ETF":
                    continue
                actual = quote.get("longname") or quote.get("shortname") or ""
                score = name_similarity(expected, actual)
                if score >= 0.55:
                    candidates[symbol] = (score, symbol, actual)

        ranked = []
        for score, symbol, label in candidates.values():
            count = recent_observations(symbol)
            if count:
                ranked.append((count, score, symbol, label))
        ranked.sort(reverse=True)

        if ranked and ranked[0][0] >= MIN_RECENT_OBSERVATIONS:
            count, score, symbol, label = ranked[0]
            if symbol != current:
                mapping.at[i, "provider_symbol"] = symbol
                changed.append(isin)
            mapping.at[i, "provider_symbol_status"] = (
                f"VERIFIED — Yahoo ETF name match {score:.2f}; "
                f"{count} observations in last 3 months"
            )
            print(f"VERIFIED {isin} <- {symbol}: {count} recent observations; {label}")
        elif current:
            mapping.at[i, "provider_symbol_status"] = (
                f"VERIFIED — sparse history CHECK ({current_count} observations/3mo; "
                f"{historical_gap:.1%} missing)"
            )
            print(f"CHECK {isin} <- {current}: sparse recent history ({current_count})")
        else:
            mapping.at[i, "provider_symbol_status"] = "PENDING — no reliable symbol with daily history"
            print(f"PENDING {isin}: no sufficiently reliable Yahoo match")

    mapping.to_csv(mapping_path, index=False)
    return changed


if __name__ == "__main__":
    result = discover()
    print(f"New or improved symbol mappings: {len(result)}")
