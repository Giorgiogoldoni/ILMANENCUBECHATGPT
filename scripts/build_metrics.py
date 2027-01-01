"""Build metrics from EUR-converted prices; raw prices remain preserved."""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.metrics import calculate_metrics, correlation_matrix
EUR_INPUT = ROOT / "data" / "prices" / "adjusted_close_eur.csv"
INPUT = ROOT / "data" / "prices" / "adjusted_close.csv"
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)

# Never mix currencies: use EUR matrix when available, otherwise fail explicitly.
if not EUR_INPUT.exists():
    raise SystemExit("Missing data/prices/adjusted_close_eur.csv. Run scripts/convert_prices_eur.py first.")
prices = pd.read_csv(EUR_INPUT, index_col=0, parse_dates=True)
metrics = calculate_metrics(prices)
corr = correlation_matrix(prices)
metrics.to_csv(OUT / "etf_metrics.csv")
corr.to_csv(OUT / "correlation_matrix.csv")

today = pd.Timestamp.utcnow().date()
quality_rows = []
for isin in prices.columns:
    series = pd.to_numeric(prices[isin], errors="coerce")
    valid = series.dropna()
    last_date = valid.index[-1].date() if not valid.empty else None
    age_days = (today - last_date).days if last_date else None
    missing_ratio = float(series.loc[valid.index[0]:valid.index[-1]].isna().mean()) if not valid.empty else 1.0
    coverage_status = "OK" if missing_ratio <= 0.15 else "CHECK"
    quality_rows.append({
        "isin": isin,
        "observations": int(valid.size),
        "first_date": str(valid.index[0].date()) if not valid.empty else "",
        "last_date": str(last_date) if last_date else "",
        "missing_ratio": missing_ratio,
        "coverage_status": coverage_status,
        "latest_age_calendar_days": age_days,
        "freshness": "OK" if age_days is not None and age_days <= 7 and coverage_status == "OK" else "CHECK",
        "price_currency": "EUR",
    })
quality = pd.DataFrame(quality_rows).set_index("isin")
quality.to_csv(OUT / "data_quality.csv")
print(f"Created EUR metrics for {len(metrics)} instruments from {len(prices)} price rows.")
print(f"Data quality report: {len(quality)} ISINs; all metrics expressed in EUR.")
