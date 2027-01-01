# ILMANENCUBECHATGPT

Progetto autonomo per ricerca, classificazione e costruzione di un portafoglio quantitativo di ETF UCITS, ispirato al framework di diversificazione dei rendimenti discusso da Antti Ilmanen.

## Principi
- Separare selezione strategica e gestione tattica.
- Diversificare per fonti di rendimento e rischi economici, non soltanto per area geografica o numero di ETF.
- Preferire UCITS e classi ad accumulazione; la priorità operativa è ottenere serie storiche affidabili.
- Escludere la leva dal portafoglio strategico.
- Usare dati gratuiti documentando fonte, data e limiti.
- Nessun ordine reale: pesi e segnali saranno simulati e validati.
- KAMA Cloud, se integrato, resterà un livello tattico separato.

[Dashboard ETF](docs/index.html) · [Cubo di Ilmanen](docs/cube.html) · [Universo ETF](data/etf_universe_candidates.csv)

## Stato del progetto
- Framework teorico e universo iniziale di 25 ETF candidati documentati.
- Cubo a tre dimensioni implementato: asset class, strategy styles e risk/return drivers; classificazioni multi-esposizione e diagnostica quantitativa con gate qualità dati.
- Prima versione del motore quantitativo aggiunta: rendimento annualizzato, volatilità, massimo drawdown, momentum 12-1 e matrice di correlazione.
- Test automatici e workflow GitHub Actions aggiunti.
- 8 linee Borsa Italiana verificate; mappatura automatica di 25 simboli Yahoo e scarico storico per tutti i 25 candidati.
- Pipeline storica attiva su 25 ETF. Due serie (CSJP e IUSN) presentano buchi e sono marcate CHECK; la valuta delle quotazioni non è ancora uniformata in EUR. Nessun ETF approvato, nessuna allocazione o segnalazione operativa attiva.

## Prossime fasi
1. Migliorare le due serie con copertura insufficiente (CSJP e IUSN).
2. Uniformare in EUR le serie quotate in valute diverse.
3. Validare prezzi rettificati, copertura e finestre storiche comparabili.
4. Integrare dati prospettici per Value e Carry; mantenere Momentum 12-1 come proxy storico e Trend multi-asset distinto.
5. Validare la scorecard e aggiungere analisi di correlazione e contributo al rischio per cella.
5. Solo dopo i test, costruire allocazione e simulazione.

## Documentazione
- [Framework Ilmanen](docs/ILMANEN_CUBE_FRAMEWORK.md)
- [Revisione universo ETF](docs/ETF_UNIVERSE_REVIEW.md)
- [Motore quantitativo v1](docs/QUANT_ENGINE_V1.md)
- [Mappatura linee e simboli prezzi](docs/LISTING_AND_PRICE_SYMBOL_MAPPING.md)
- [Pipeline prezzi rettificati](docs/PRICE_INGESTION.md)
- [Registro ISIN → linea → simbolo provider](data/price_symbol_map.csv)
- [Universo ETF CSV](data/etf_universe_candidates.csv)

## Avvertenza
Strumento di ricerca e simulazione, non consulenza finanziaria personalizzata né sistema di esecuzione ordini. Dati e classificazioni possono essere incompleti o ritardati.
