"""Build summary metrics and correlations from data/prices/adjusted_close.csv."""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.metrics import calculate_metrics, correlation_matrix
INPUT = ROOT / "data" / "prices" / "adjusted_close.csv"
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)

if not INPUT.exists():
    raise SystemExit(
        "Missing data/prices/adjusted_close.csv. Add a date-indexed adjusted-close "
        "CSV; columns should use ETF ISINs to avoid ticker ambiguity."
    )

prices = pd.read_csv(INPUT, index_col=0, parse_dates=True)
metrics = calculate_metrics(prices)
corr = correlation_matrix(prices)
metrics.to_csv(OUT / "etf_metrics.csv")
corr.to_csv(OUT / "correlation_matrix.csv")
print(f"Created metrics for {len(metrics)} instruments from {len(prices)} price rows.")
