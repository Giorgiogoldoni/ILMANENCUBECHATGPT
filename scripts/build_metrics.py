"""Build EUR-normalized metrics and explicit price-quality diagnostics."""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.metrics import calculate_metrics, correlation_matrix, remove_isolated_price_spikes

EUR_INPUT = ROOT / "data" / "prices" / "adjusted_close_eur.csv"
CLEAN_OUTPUT = ROOT / "data" / "prices" / "adjusted_close_eur_clean.csv"
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)
if not EUR_INPUT.exists():
    raise SystemExit("Missing EUR price matrix. Run scripts/convert_prices_eur.py first.")
prices = pd.read_csv(EUR_INPUT, index_col=0, parse_dates=True)
clean, anomalies = remove_isolated_price_spikes(prices)
clean.to_csv(CLEAN_OUTPUT, float_format="%.8f")
metrics = calculate_metrics(clean)
metrics.to_csv(OUT / "etf_metrics.csv")
corr = correlation_matrix(clean)
corr.to_csv(OUT / "correlation_matrix.csv")

today = pd.Timestamp.utcnow().date()
quality_rows = []
for isin in clean.columns:
    series = clean[isin]
    valid = series.dropna()
    last_date = valid.index[-1].date() if not valid.empty else None
    age_days = (today - last_date).days if last_date else None
    missing_ratio = float(series.loc[valid.index[0]:valid.index[-1]].isna().mean()) if not valid.empty else 1.0
    spike_count = int(anomalies.loc[isin, "isolated_spike_count"])
    coverage_status = "CHECK" if missing_ratio > 0.15 or spike_count else "OK"
    quality_rows.append({
        "isin": isin, "observations": int(valid.size),
        "first_date": str(valid.index[0].date()) if not valid.empty else "",
        "last_date": str(last_date) if last_date else "",
        "missing_ratio": missing_ratio, "isolated_spike_count": spike_count,
        "isolated_spike_dates": anomalies.loc[isin, "isolated_spike_dates"],
        "coverage_status": coverage_status, "latest_age_calendar_days": age_days,
        "freshness": "OK" if age_days is not None and age_days <= 7 and coverage_status == "OK" else "CHECK",
        "price_currency": "EUR",
    })
quality = pd.DataFrame(quality_rows).set_index("isin")
quality.to_csv(OUT / "data_quality.csv")
print(f"Created EUR metrics for {len(metrics)} ETFs using cleaned observations.")
print(f"Masked {int(anomalies.isolated_spike_count.sum())} isolated one-day price spikes; raw EUR matrix preserved.")
print(quality.loc[quality.isolated_spike_count.gt(0)].to_string())
