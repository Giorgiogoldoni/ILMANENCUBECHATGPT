"""Build a mobile-friendly static ETF universe dashboard in docs/index.html."""
from pathlib import Path
import csv
import html
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UNIVERSE = ROOT / "data" / "etf_universe_candidates.csv"
METRICS = ROOT / "reports" / "etf_metrics.csv"
QUALITY = ROOT / "reports" / "data_quality.csv"
SYMBOL_MAP = ROOT / "data" / "price_symbol_map.csv"
OUT = ROOT / "docs" / "index.html"


def pct(value):
    try:
        return f"{float(value) * 100:.1f}%"
    except (TypeError, ValueError):
        return "—"


def esc(value):
    return html.escape(str(value or ""), quote=True)


def main():
    with UNIVERSE.open(encoding="utf-8-sig", newline="") as handle:
        funds = list(csv.DictReader(handle))
    metrics = pd.read_csv(METRICS, dtype={"instrument": str}).set_index("instrument") if METRICS.exists() else pd.DataFrame()
    quality = pd.read_csv(QUALITY, dtype={"isin": str}).set_index("isin") if QUALITY.exists() else pd.DataFrame()
    symbol_map = pd.read_csv(SYMBOL_MAP, dtype={"isin": str}).fillna("").set_index("isin") if SYMBOL_MAP.exists() else pd.DataFrame()

    rows = []
    for fund in funds:
        isin = fund["isin"]
        metric = metrics.loc[isin] if not metrics.empty and isin in metrics.index else None
        q = quality.loc[isin] if not quality.empty and isin in quality.index else None
        ticker = fund.get("ticker", "")
        mapping = symbol_map.loc[isin] if not symbol_map.empty and isin in symbol_map.index else None
        symbol = str(mapping["provider_symbol"]) if mapping is not None else fund.get("price_provider_symbol", "")
        source = fund.get("listing_source", "") or fund.get("source", "")
        ticker_link = f'<a href="{esc(source)}" target="_blank" rel="noopener">{esc(ticker)}</a>' if source else esc(ticker)
        quote_link = f'<a href="https://finance.yahoo.com/quote/{esc(symbol)}/" target="_blank" rel="noopener">Yahoo</a>' if symbol else "—"
        acc = "Sì" if fund.get("accumulating", "").upper() == "YES" else ("No" if fund.get("accumulating", "").upper() == "NO" else "Da verificare")
        listing = "Verificata" if fund.get("borsa_italiana_listing_verified", "").upper() == "YES" else "Da verificare"
        provider = "Storico disponibile" if metric is not None else ("Simbolo verificato" if mapping is not None and str(mapping["provider_symbol_status"]).startswith("VERIFIED") else "In attesa")
        get = lambda key: pct(metric[key]) if metric is not None and key in metric.index else "—"
        freshness = str(q["freshness"]) if q is not None and "freshness" in q.index else "—"
        last_date = str(q["last_date"]) if q is not None and "last_date" in q.index else (str(metric["last_date"]) if metric is not None and "last_date" in metric.index else "—")
        rows.append(
            f'<tr data-search="{esc((ticker+" "+fund["name"]+" "+fund.get("asset_class","")+" "+fund.get("style_exposure","")).lower())}">'
            f'<td><strong>{ticker_link}</strong><small>{esc(isin)}</small></td>'
            f'<td>{esc(fund["name"])}</td><td>{esc(fund.get("asset_class",""))}</td>'
            f'<td>{esc(fund.get("style_exposure",""))}</td><td>{acc}</td><td>{esc(fund.get("ter","—"))}</td>'
            f'<td>{listing}</td><td>{provider} {quote_link}</td>'
            f'<td>{get("annualized_return")}</td><td>{get("annualized_volatility")}</td>'
            f'<td>{get("max_drawdown")}</td><td>{get("momentum_12_1")}</td>'
            f'<td>{esc(last_date)} <small>{esc(freshness)}</small></td></tr>'
        )

    n_listing = sum(f.get("borsa_italiana_listing_verified", "").upper() == "YES" for f in funds)
    n_provider = sum(str(row.get("provider_symbol_status", "")).startswith("VERIFIED") for _, row in symbol_map.iterrows()) if not symbol_map.empty else 0
    n_series = len(metrics.index) if not metrics.empty else 0
    updated = pd.Timestamp.utcnow().strftime("%d/%m/%Y %H:%M UTC")
    html_doc = f"""<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ilmanen Cube — ETF Universe</title>
<style>
:root{{font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;color:#17212b;background:#f5f7fa}}
*{{box-sizing:border-box}}body{{margin:0}}header{{background:#fff;border-bottom:1px solid #dfe5ec;padding:24px clamp(16px,4vw,48px)}}
h1{{font-size:clamp(23px,4vw,34px);margin:0 0 6px}}.sub{{color:#5d6b7a;font-size:14px}}
main{{padding:22px clamp(12px,3vw,36px);max-width:1800px;margin:auto}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:18px}}
.card{{background:#fff;border:1px solid #e1e7ee;border-radius:12px;padding:14px}}.card b{{display:block;font-size:26px}}.card span{{color:#637181;font-size:12px}}
.toolbar{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}}input{{font:inherit;padding:12px 14px;border:1px solid #cbd5df;border-radius:9px;min-width:min(100%,340px);background:#fff}}
.note{{background:#fff;border:1px solid #e1e7ee;border-radius:10px;padding:12px 14px;color:#526170;font-size:13px;margin:12px 0}}
.table-wrap{{overflow:auto;background:#fff;border:1px solid #e1e7ee;border-radius:12px}}table{{border-collapse:collapse;width:100%;min-width:1450px;font-size:13px}}
th,td{{padding:11px 12px;border-bottom:1px solid #edf0f3;text-align:left;vertical-align:top}}th{{background:#f0f3f7;position:sticky;top:0;white-space:nowrap;color:#334155}}
td small{{display:block;color:#718096;font-size:11px;margin-top:3px}}a{{color:#1557a5;text-decoration:none}}a:hover{{text-decoration:underline}}
footer{{color:#728091;font-size:12px;padding:18px 2px}}
@media(max-width:600px){{header{{padding:18px 14px}}main{{padding:14px 10px}}.card{{padding:11px}}}}
</style></head><body>
<header><h1>Ilmanen Cube — ETF Universe</h1><div class="sub"><a href="cube.html">Apri il Cubo di Ilmanen →</a> · Universo UCITS, esposizioni fattoriali e driver di rischio · aggiornato {updated}</div></header>
<main><section class="cards">
<div class="card"><b>{len(funds)}</b><span>ETF candidati</span></div>
<div class="card"><b>{n_listing}</b><span>Linee Borsa Italiana verificate</span></div>
<div class="card"><b>{n_provider}</b><span>Simboli Yahoo verificati</span></div>
<div class="card"><b>{n_series}</b><span>Serie storiche scaricate</span></div>
</section>
<div class="note"><strong>Nota:</strong> Le quotazioni Yahoo sono associate all’ISIN tramite una ricerca automatica prudente; i casi dubbi restano esclusi. I dati quantitativi sono descrittivi e non costituiscono segnali o raccomandazioni. Le metriche sono calcolate sui prezzi rettificati convertiti in EUR; la conversione usa la valuta della linea di quotazione Yahoo e il cambio giornaliero.</div>
<div class="toolbar"><input id="filter" type="search" placeholder="Filtra per ticker, ETF, asset class o fattore…" aria-label="Filtra ETF"></div>
<div class="table-wrap"><table><thead><tr><th>Ticker / ISIN</th><th>ETF</th><th>Classe</th><th>Stile / fattore</th><th>Acc.</th><th>TER</th><th>Borsa Italiana</th><th>Prezzi Yahoo</th><th>Rendimento ann.</th><th>Volatilità ann.</th><th>Max drawdown</th><th>Momentum 12-1</th><th>Ultimo dato</th></tr></thead>
<tbody id="funds">{''.join(rows)}</tbody></table></div>
<footer>Fonte prezzi: Yahoo Finance, esclusivamente per simboli marcati come verificati nel registro. Metriche calcolate sui prezzi rettificati convertiti in EUR tramite cambi giornalieri; periodi e copertura possono differire tra ETF. Non è un portafoglio approvato né un sistema di segnali operativi.</footer>
</main><script>
document.getElementById('filter').addEventListener('input',function(){{const q=this.value.toLowerCase();document.querySelectorAll('#funds tr').forEach(r=>{{r.hidden=!r.dataset.search.includes(q)}})}});
</script></body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html_doc, encoding="utf-8")
    print(f"Built {OUT} with {len(funds)} ETFs.")


if __name__ == "__main__":
    main()
