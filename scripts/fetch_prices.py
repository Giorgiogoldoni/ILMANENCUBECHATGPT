"""Download adjusted daily closes for provider symbols explicitly verified in the map.

Only rows marked VERIFIED are downloaded. The output columns are ISINs, never tickers.
Yahoo's auto_adjust=True Close is used as the split/dividend-adjusted close.
"""
from pathlib import Path
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "data" / "price_symbol_map.csv"
OUT = ROOT / "data" / "prices" / "adjusted_close.csv"


def load_verified_symbols(path=MAP):
    mapping = pd.read_csv(path, dtype=str).fillna("")
    verified = mapping[
        mapping["provider_symbol_status"].str.startswith("VERIFIED")
        & mapping["provider_symbol"].ne("")
    ]
    return dict(zip(verified["isin"], verified["provider_symbol"]))


def download_prices(symbols, start="2010-01-01"):
    series = {}
    failures = []
    for isin, symbol in symbols.items():
        try:
            frame = yf.download(
                symbol, start=start, auto_adjust=True, progress=False,
                actions=False, threads=False
            )
            if frame.empty or "Close" not in frame:
                failures.append((isin, symbol, "empty response/no Close"))
                continue
            close = frame["Close"]
            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]
            close = pd.to_numeric(close, errors="coerce").dropna()
            if close.empty:
                failures.append((isin, symbol, "no numeric close values"))
                continue
            close.name = isin
            series[isin] = close
        except Exception as exc:  # provider failures must be visible, not hidden
            failures.append((isin, symbol, str(exc)))
    result = pd.concat(series.values(), axis=1).sort_index() if series else pd.DataFrame()
    result.index.name = "Date"
    return result, failures


def main():
    symbols = load_verified_symbols()
    if not symbols:
        raise SystemExit("No verified Yahoo symbols. Nothing downloaded.")
    fresh, failures = download_prices(symbols)
    if fresh.empty:
        raise SystemExit(f"No prices downloaded. Failures: {failures}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        old = pd.read_csv(OUT, index_col=0, parse_dates=True)
        combined = old.join(fresh, how="outer", rsuffix="_new")
        for isin in fresh.columns:
            new_col = f"{isin}_new"
            if new_col in combined:
                if isin in combined.columns:
                    combined[isin] = combined[new_col].combine_first(combined[isin])
                else:
                    combined[isin] = combined[new_col]
                combined.drop(columns=[new_col], inplace=True)
    else:
        combined = fresh
    combined = combined.sort_index()
    combined.index.name = "Date"
    combined.to_csv(OUT, float_format="%.8f")
    print(f"Saved {len(combined.columns)} ISIN series and {len(combined)} dates to {OUT}")
    for isin, symbol in symbols.items():
        status = "OK" if isin in fresh.columns else "FAILED"
        print(f"{status}: {isin} <- {symbol}")
    for failure in failures:
        print("DOWNLOAD FAILURE:", *failure)


if __name__ == "__main__":
    main()
