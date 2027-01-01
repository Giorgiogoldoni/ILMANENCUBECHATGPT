"""Build the Ilmanen Cube: transparent exposures and evidence-gated factor diagnostics."""
from pathlib import Path
import csv
import html
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UNIVERSE = ROOT / "data/etf_universe_candidates.csv"
METRICS = ROOT / "reports/etf_metrics.csv"
QUALITY = ROOT / "reports/data_quality.csv"
EXPOSURES_OUT = ROOT / "reports/cube_exposures.csv"
SCORES_OUT = ROOT / "reports/cube_factor_scores.csv"
HTML_OUT = ROOT / "docs/cube.html"

ASSET_RULES = [
    ("Stocks", r"equity|stock"),
    ("Government bonds", r"sovereign|government bond"),
    ("Credit", r"credit|high yield|corporate bond"),
    ("Alternatives", r"alternative|commodit"),
    ("Cash", r"cash|money market"),
]
STYLE_RULES = [
    ("Value", r"\bvalue\b"),
    ("Carry", r"\bcarry\b|short.rate|roll yield"),
    ("Trend / momentum", r"momentum|trend"),
    ("Volatility", r"volatility|low.vol"),
]
RISK_RULES = [
    ("Growth", r"growth|recession|economic cycle"),
    ("Inflation", r"inflation|real rates|supply shock"),
    ("Illiquidity", r"liquidity|illiquidity|financing conditions"),
    ("Tail risks", r"tail risk|geopolitical|policy risk|default|spread risk"),
]

def tags(text, rules):
    value = str(text or "").lower()
    return [label for label, pattern in rules if re.search(pattern, value)]

def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)

def pct(value):
    try:
        return f"{float(value) * 100:.1f}%"
    except (TypeError, ValueError):
        return "—"

def main():
    funds = pd.read_csv(UNIVERSE, dtype=str).fillna("")
    metrics = pd.read_csv(METRICS, dtype={"instrument": str}).set_index("instrument")
    quality = pd.read_csv(QUALITY, dtype={"isin": str}).set_index("isin")

    exposure_rows, score_rows, display_rows = [], [], []
    for _, fund in funds.iterrows():
        isin, ticker = fund["isin"], fund["ticker"]
        asset_text = fund.get("asset_class", "")
        style_text = fund.get("style_exposure", "")
        risk_text = fund.get("risk_drivers", "") + " " + fund.get("notes", "")
        asset_tags = tags(asset_text, ASSET_RULES)
        style_tags = tags(style_text, STYLE_RULES)
        risk_tags = tags(risk_text, RISK_RULES)
        if not asset_tags:
            asset_tags = ["Unclassified"]
        if not style_tags:
            style_tags = ["No explicit style"]
        if not risk_tags:
            risk_tags = ["Not mapped"]

        for dimension, labels in [
            ("Asset class", asset_tags), ("Strategy style", style_tags),
            ("Risk / return driver", risk_tags)
        ]:
            for label in labels:
                exposure_rows.append({
                    "isin": isin, "ticker": ticker, "name": fund["name"],
                    "dimension": dimension, "cube_axis": label,
                    "classification_basis": "ETF/index description and documented risk drivers",
                    "confidence": fund.get("classification_confidence", ""),
                    "notes": fund.get("notes", ""),
                })

        m = metrics.loc[isin] if isin in metrics.index else None
        q = quality.loc[isin] if isin in quality.index else None
        obs = int(float(q["observations"])) if q is not None else 0
        q_status = str(q["coverage_status"]) if q is not None else "MISSING"
        spikes = int(float(q["isolated_spike_count"])) if q is not None else 0
        # Require at least one year of observations and clean coverage before numeric diagnostics.
        eligible = m is not None and q is not None and obs >= 252 and q_status == "OK" and spikes == 0
        momentum = float(m["momentum_12_1"]) if eligible and pd.notna(m["momentum_12_1"]) else None
        volatility = float(m["annualized_volatility"]) if eligible and pd.notna(m["annualized_volatility"]) else None

        score_rows.append({
            "isin": isin, "ticker": ticker, "name": fund["name"],
            "momentum_12_1": momentum if momentum is not None else "",
            "annualized_volatility": volatility if volatility is not None else "",
            "history_observations": obs, "data_quality": q_status,
            "isolated_spikes": spikes,
            "momentum_status": "Quantified — historical 12-1 proxy" if momentum is not None else "Not scored — insufficient/flagged data",
            "volatility_status": "Quantified — realized volatility" if volatility is not None else "Not scored — insufficient/flagged data",
            "value_status": "Structural exposure only; valuation data absent" if "Value" in style_tags else "Not a stated value exposure",
            "carry_status": "Exposure label only; yield/roll data absent" if "Carry" in style_tags else "Not a stated carry exposure",
            "trend_status": "Not quantified — ETF momentum is not managed-futures trend",
            "volatility_premium_status": "Not quantified — low-volatility equity is not volatility risk premium",
            "last_date": str(q["last_date"]) if q is not None else "",
        })
        display_rows.append({
            "ticker": ticker, "isin": isin, "name": fund["name"],
            "asset": ", ".join(asset_tags), "style": ", ".join(style_tags),
            "risk": ", ".join(risk_tags), "acc": fund.get("accumulating", ""),
            "confidence": fund.get("classification_confidence", ""),
            "quality": q_status, "observations": obs,
            "momentum": momentum, "volatility": volatility,
            "last_date": str(q["last_date"]) if q is not None else "",
        })

    pd.DataFrame(exposure_rows).to_csv(EXPOSURES_OUT, index=False)
    score_df = pd.DataFrame(score_rows)
    # Cross-sectional ranks only where observations pass the quality gate.
    valid = score_df.loc[score_df["momentum_12_1"] != "", ["isin", "momentum_12_1"]].copy()
    valid["momentum_12_1"] = valid["momentum_12_1"].astype(float)
    valid["momentum_percentile"] = valid["momentum_12_1"].rank(pct=True) * 100
    percentile_map = dict(zip(valid["isin"], valid["momentum_percentile"].round(1)))
    score_df["momentum_percentile"] = score_df["isin"].map(percentile_map).fillna("")
    score_df.to_csv(SCORES_OUT, index=False)

    rows = []
    for r in display_rows:
        mom = pct(r["momentum"]) if r["momentum"] is not None else "Non calcolato"
        vol = pct(r["volatility"]) if r["volatility"] is not None else "Non calcolata"
        status = "OK" if r["quality"] == "OK" and r["observations"] >= 252 else "CHECK"
        rows.append(
            f'<tr data-search="{esc((r["ticker"]+" "+r["name"]+" "+r["asset"]+" "+r["style"]+" "+r["risk"]).lower())}">'
            f'<td><b>{esc(r["ticker"])}</b><small>{esc(r["isin"])}</small></td>'
            f'<td>{esc(r["name"])}</td><td>{esc(r["asset"])}</td><td>{esc(r["style"])}</td>'
            f'<td>{esc(r["risk"])}</td><td>{esc("Sì" if r["acc"] == "YES" else "No / da verificare")}</td>'
            f'<td>{mom}</td><td>{vol}</td><td><span class="{"ok" if status=="OK" else "check"}">{status}</span>'
            f'<small>{r["observations"]} osservazioni · {esc(r["last_date"])}</small></td></tr>'
        )

    counts = {
        "funds": len(display_rows),
        "asset": len({r["ticker"] for r in display_rows if r["asset"] != "Unclassified"}),
        "momentum": sum(r["momentum"] is not None for r in display_rows),
        "quality": sum(r["quality"] == "OK" and r["observations"] >= 252 for r in display_rows),
    }
    doc = f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ilmanen Cube</title><style>
:root{{font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;color:#17212b;background:#f4f6f9}}
*{{box-sizing:border-box}}body{{margin:0}}header{{background:#fff;padding:22px clamp(14px,4vw,44px);border-bottom:1px solid #dfe5ec}}
h1{{font-size:clamp(24px,4vw,34px);margin:0 0 6px}}.muted{{color:#637181;font-size:13px}}main{{max-width:1700px;margin:auto;padding:20px clamp(10px,3vw,34px)}}
nav a{{margin-right:16px;color:#1557a5;text-decoration:none;font-size:13px}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:16px 0}}
.card,.panel{{background:white;border:1px solid #e0e6ed;border-radius:12px;padding:14px}}.card b{{display:block;font-size:25px}}.card span{{font-size:12px;color:#667585}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0}}h2{{font-size:18px;margin:4px 0 10px}}h3{{font-size:15px;margin:0 0 8px}}
ul{{padding-left:18px;margin:6px 0;color:#465564;font-size:13px}}.note{{background:#fff;border:1px solid #e0e6ed;padding:13px;border-radius:10px;margin:12px 0;font-size:13px;color:#4d5b69}}
.toolbar{{margin:14px 0}}input{{font:inherit;padding:12px;border:1px solid #cbd5df;border-radius:9px;width:min(100%,420px)}}
.tablewrap{{overflow:auto;background:white;border:1px solid #e0e6ed;border-radius:12px}}table{{border-collapse:collapse;width:100%;min-width:1250px;font-size:12px}}
th,td{{padding:10px;border-bottom:1px solid #edf0f3;text-align:left;vertical-align:top}}th{{background:#eff3f7;position:sticky;top:0;white-space:nowrap}}
small{{display:block;color:#718096;margin-top:3px;font-size:11px}}.ok{{color:#137547;font-weight:700}}.check{{color:#9a5a00;font-weight:700}}footer{{font-size:12px;color:#718096;padding:16px 2px}}
</style></head><body><header><h1>Ilmanen Cube</h1><div class="muted">Tre dimensioni: asset class · strategy styles · risk / return drivers</div><nav><a href="index.html">← Universo ETF</a><a href="../reports/cube_exposures.csv">Esposizioni CSV</a><a href="../reports/cube_factor_scores.csv">Diagnostica fattori CSV</a></nav></header>
<main><section class="cards"><div class="card"><b>{counts["funds"]}</b><span>ETF nell'universo</span></div><div class="card"><b>{counts["quality"]}</b><span>Serie idonee ai test numerici</span></div><div class="card"><b>{counts["momentum"]}</b><span>Momentum 12-1 quantificabile</span></div><div class="card"><b>3</b><span>Assi del cubo</span></div></section>
<div class="note"><b>Come leggere il cubo.</b> Ogni ETF può appartenere a più celle. La classificazione descrive l'esposizione del prodotto, non prova un premio al rischio puro. I punteggi Value e Carry restano sospesi finché non sono disponibili valutazioni e rendimenti iniziali/roll yield. Il momentum 12-1 è un indicatore storico di prezzo, non trend-following multi-asset.</div>
<div class="grid"><section class="panel"><h3>1 · Asset class</h3><ul><li>Stocks — beta azionaria e segmenti equity</li><li>Government bonds — duration e rischio sovrano</li><li>Credit — spread, default e liquidità</li><li>Alternatives — commodity beta e curva futures</li><li>Cash — rendimento monetario a breve</li></ul></section>
<section class="panel"><h3>2 · Strategy styles</h3><ul><li>Value — esposizione dichiarata a titoli value</li><li>Carry — carry obbligazionario / roll yield dichiarato</li><li>Trend / momentum — fattore momentum equity distinto dal trend multi-asset</li><li>Volatility — low-vol equity distinta dalla vendita di volatilità</li></ul></section>
<section class="panel"><h3>3 · Risk / return drivers</h3><ul><li>Growth — ciclo economico e utili</li><li>Inflation — inflazione, tassi reali e shock di offerta</li><li>Illiquidity — liquidità e condizioni di finanziamento</li><li>Tail risks — eventi estremi, spread e rischi geopolitici</li></ul></section></div>
<div class="toolbar"><input id="filter" type="search" placeholder="Filtra ticker, nome, classe, stile o rischio…"></div>
<div class="tablewrap"><table><thead><tr><th>Ticker / ISIN</th><th>ETF</th><th>Asset class</th><th>Stile</th><th>Driver di rischio</th><th>Acc.</th><th>Momentum 12-1</th><th>Volatilità ann.</th><th>Qualità dati</th></tr></thead><tbody id="rows">{''.join(rows)}</tbody></table></div>
<div class="note"><b>Gate quantitativo:</b> almeno 252 osservazioni, copertura OK e nessun outlier isolato segnalato. Le serie CHECK o brevi restano visibili nel cubo ma non entrano nei ranking. La conversione dei prezzi in EUR non elimina il rischio valutario economico sottostante.</div>
<footer>Ultima data storica disponibile nel dataset: 30/12/2026. Nessun segnale, peso di portafoglio o ordine reale viene generato.</footer></main>
<script>document.getElementById('filter').addEventListener('input',function(){{const q=this.value.toLowerCase();document.querySelectorAll('#rows tr').forEach(r=>r.hidden=!r.dataset.search.includes(q))}});</script></body></html>"""
    HTML_OUT.parent.mkdir(parents=True, exist_ok=True)
    HTML_OUT.write_text(doc, encoding="utf-8")
    print(f"Built Ilmanen Cube for {len(display_rows)} ETFs; {counts['quality']} passed the quantitative data gate.")

if __name__ == "__main__":
    main()
