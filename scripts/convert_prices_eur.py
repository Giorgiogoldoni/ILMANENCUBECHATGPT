"""Convert Yahoo adjusted closes to EUR using each quote line's trading currency."""
from pathlib import Path
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "data" / "price_symbol_map.csv"
RAW = ROOT / "data" / "prices" / "adjusted_close.csv"
OUT = ROOT / "data" / "prices" / "adjusted_close_eur.csv"
FX_REPORT = ROOT / "reports" / "fx_conversion_map.csv"


def quote_currency(symbol):
    ticker = yf.Ticker(symbol)
    try:
        value = ticker.fast_info.get("currency")
        if value:
            return str(value).upper()
    except Exception:
        pass
    try:
        value = ticker.info.get("currency")
        if value:
            return str(value).upper()
    except Exception:
        pass
    raise ValueError(f"Unable to determine Yahoo quote currency for {symbol}")


def _close_series(frame):
    if frame is None or frame.empty or "Close" not in frame:
        return pd.Series(dtype=float)
    close = frame["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    return pd.to_numeric(close, errors="coerce").dropna()


def fx_to_eur(currency, start):
    currency = currency.upper()
    if currency == "EUR":
        return None, "IDENTITY"
    direct = f"{currency}EUR=X"  # EUR received for one unit of quote currency
    inverse = f"EUR{currency}=X"
    for pair, invert in ((direct, False), (inverse, True)):
        try:
            frame = yf.download(pair, start=start, auto_adjust=True, progress=False,
                                actions=False, threads=False)
            rates = _close_series(frame)
            if not rates.empty and (rates > 0).all():
                if invert:
                    rates = 1.0 / rates
                rates.name = currency
                return rates, pair + (" (inverted)" if invert else "")
        except Exception:
            continue
    raise ValueError(f"No usable Yahoo FX series for {currency}/EUR ({direct}, {inverse})")


def convert_matrix_to_eur(prices, symbol_map, currency_lookup=quote_currency, fx_lookup=fx_to_eur):
    prices = prices.copy()
    prices.index = pd.to_datetime(prices.index)
    prices = prices.sort_index()
    out = pd.DataFrame(index=prices.index)
    records = []
    for row in symbol_map.itertuples(index=False):
        isin = row.isin
        symbol = row.provider_symbol
        if isin not in prices.columns:
            records.append({"isin": isin, "symbol": symbol, "quote_currency": "",
                            "fx_pair": "", "status": "NO_PRICE_SERIES"})
            continue
        if not symbol:
            records.append({"isin": isin, "symbol": "", "quote_currency": "",
                            "fx_pair": "", "status": "NO_PROVIDER_SYMBOL"})
            continue
        currency = currency_lookup(symbol)
        if currency == "EUR":
            out[isin] = prices[isin]
            fx_pair, status = "IDENTITY", "OK"
        else:
            rates, fx_pair = fx_lookup(currency, prices.index.min().strftime("%Y-%m-%d"))
            # Reindex to ETF sessions and carry forward only the last known FX close.
            aligned = rates.reindex(prices.index).ffill()
            if aligned.notna().sum() == 0:
                raise ValueError(f"No aligned FX observations for {currency}")
            out[isin] = prices[isin] * aligned
            status = "OK"
        records.append({"isin": isin, "symbol": symbol, "quote_currency": currency,
                        "fx_pair": fx_pair, "status": status})
    out.index.name = "Date"
    return out, pd.DataFrame(records)


def main():
    if not RAW.exists():
        raise SystemExit("Missing raw adjusted-close matrix.")
    raw = pd.read_csv(RAW, index_col=0, parse_dates=True)
    mapping = pd.read_csv(MAP, dtype=str).fillna("")
    verified = mapping[mapping["provider_symbol_status"].str.startswith("VERIFIED")]
    eur, report = convert_matrix_to_eur(raw, verified)
    if eur.empty:
        raise SystemExit("EUR conversion produced an empty matrix.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    FX_REPORT.parent.mkdir(parents=True, exist_ok=True)
    eur.to_csv(OUT, float_format="%.8f")
    report.to_csv(FX_REPORT, index=False)
    bad = report[~report.status.isin(["OK", "NO_PRICE_SERIES", "NO_PROVIDER_SYMBOL"])]
    if not bad.empty:
        raise SystemExit("FX conversion has unresolved rows.")
    print(f"Saved EUR-converted matrix: {len(eur.columns)} ISINs, {len(eur)} dates.")
    print(report.to_string(index=False))


if __name__ == "__main__":
    main()
