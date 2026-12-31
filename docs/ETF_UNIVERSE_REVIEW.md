# Prima selezione dell'universo ETF — 31 dicembre 2026

## Esito

È stato creato un archivio iniziale di **25 candidati UCITS** in `data/etf_universe_candidates.csv`. Si tratta di una lista di ricerca, non di un portafoglio approvato e non di una lista di ordini.

L'archivio registra ISIN, ticker di riferimento, valuta, classe di attivo, esposizioni stilistiche, driver di rischio, accumulazione, TER, benchmark, fonte e data di controllo.

## Composizione del campione

| Area | Numero | Ruolo nel modello |
|---|---:|---|
| Azionario globale, regionale e small cap | 7 | Beta azionario e diversificazione geografica/dimensionale |
| Azionario fattoriale | 7 | Value, Momentum, Quality, Low Volatility |
| Obbligazionario | 9 | Duration, carry, rischio tasso, credito, inflazione |
| Materie prime | 1 | Diversificazione e sensibilità agli shock inflazionistici |
| Liquidità / tasso overnight | 1 | Benchmark operativo e parcheggio di liquidità |
| **Totale** | **25** | |

## Interpretazione corretta delle esposizioni

- **Value:** IWVL e VCEU.
- **Momentum:** IWMO e MJMT. Sono strategie azionarie long-only basate su momentum; non sono managed futures né trend-following multi-asset.
- **Quality:** IWQU e QDVB.
- **Low volatility:** MVOL. È un indice azionario ottimizzato per la volatilità, non una strategia che vende volatilità o incassa un volatility risk premium.
- **Carry:** i fondi obbligazionari espongono a rendimento iniziale/carry, ma il carry non è un rendimento certo e può essere annullato da variazioni dei tassi, spread e default.
- **Trend:** non è stato inserito un ETF UCITS trend-following multi-asset sufficientemente verificato in questa prima lista. Il trend può essere misurato sui prezzi come fattore trasversale e, in una fase successiva, gestito con un overlay tattico separato. KAMA Cloud non sostituisce la classificazione strategica.
- **Volatility:** nessun prodotto della lista è un'esposizione pura al volatility risk premium.
- **Illiquidity:** nessun ETF liquido e quotato in questa lista rappresenta in modo pulito un premio illiquidità. Lo tratteremo come rischio/driver e non inventeremo un proxy.

## Duplicazioni e sovrapposizioni da controllare

1. **VAGF e GAGH:** entrambi global aggregate investment grade coperti in EUR; confronto alternativo, non doppia allocazione automatica.
2. **IWQU e QDVB:** Quality globale contro Quality USA; la seconda aumenta la concentrazione negli Stati Uniti.
3. **IWMO e MJMT:** momentum globale contro europeo; rischio di sovrapposizione nelle stesse fasi di mercato.
4. **HIGH e HYEM:** entrambi high yield, ma aree e rischi valutari/creditizi diversi.
5. **IUSN e VSML:** esposizione small cap, con universo geografico e benchmark differenti.
6. **MVOL e Quality:** possibile sovrapposizione strutturale; misurare holdings e correlazioni.

## Verifiche ancora aperte

La presenza nel file non significa che l'ETF sia già acquistabile su Fineco o negoziabile su Borsa Italiana. Prima di promuovere un candidato allo stato `APPROVED` occorre:

- confermare la specifica linea di quotazione, MIC, ticker locale e valuta di negoziazione;
- verificare disponibilità e negoziabilità su Fineco tramite ISIN;
- aggiornare TER, patrimonio, spread denaro/lettera e documentazione KID/factsheet;
- verificare domicilio, struttura, replica e politica dei proventi;
- valutare anzianità del fondo e liquidità, soprattutto per prodotti recenti o piccoli.

Il ticker riportato è un identificativo di riferimento della share class e può differire tra borse. L'ISIN è la chiave primaria da usare per la verifica.

## Prossimo passaggio quantitativo

Per ogni candidato verranno calcolati, con dati storici coerenti e prezzi total-return ove disponibili:

- rendimento annualizzato su più finestre;
- volatilità e downside volatility;
- massimo drawdown e tempo di recupero;
- correlazione e contributo marginale al rischio;
- esposizione a crescita, inflazione, tassi, credito, USD e shock di mercato;
- trend/momentum su più orizzonti;
- turnover simulato e impatto dei costi.

Le stime saranno accompagnate da copertura, fonte, data e qualità dei dati. Non si produrranno pesi dinamici finché i test non saranno validati fuori campione.

## Fonti principali consultate

Le fonti sono collegate direttamente nel CSV, riga per riga. Esempi di schede/factsheet consultate:

- [iShares World Momentum (IWMO)](https://www.justetf.com/en-it/etf-profile.html?isin=IE00BP3QZ825)
- [iShares World Value (IWVL)](https://www.ishares.com/uk/individual/en/products/270048/ishares-msci-world-value-factor-ucits-etf)
- [iShares World Quality (IWQU)](https://www.justetf.com/en-it/etf-profile.html?isin=IE00BP3QZ601)
- [Vanguard Global Aggregate EUR Hedged (VAGF)](https://www.justetf.com/en-it/etf-profile.html?isin=IE00BG47KH54)
- [iShares Euro Inflation Linked Government Bond (IBCI)](https://www.blackrock.com/uk/individual/en/products/251739/ishares-euro-inflation-linked-government-bond-ucits-etf)
- [WisdomTree Broad Commodities (PCOM)](https://www.wisdomtree.com/it/products/commodities/wisdomtree-broad-commodities-ucits-etf---usd-acc)
- [Xtrackers Overnight Rate (XEON)](https://www.justetf.com/en-it/etf-profile.html?isin=LU0290358497)

## Stato

**Candidati inseriti: 25. Approvati per portafoglio: 0. Segnali operativi: disattivati.**
