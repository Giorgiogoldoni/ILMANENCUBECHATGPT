# ILMANENCUBECHATGPT

Progetto autonomo per ricerca, classificazione e costruzione di un portafoglio quantitativo di ETF UCITS, ispirato al framework di diversificazione dei rendimenti discusso da Antti Ilmanen.

## Principi
- Separare selezione strategica e gestione tattica.
- Diversificare per fonti di rendimento e rischi economici, non soltanto per area geografica o numero di ETF.
- Preferire UCITS, quotazioni europee e accessibilità Fineco da verificare; privilegiare classi ad accumulazione.
- Escludere la leva dal portafoglio strategico.
- Usare dati gratuiti documentando fonte, data e limiti.
- Nessun ordine reale: pesi e segnali saranno simulati e validati.
- KAMA Cloud, se integrato, resterà un livello tattico separato.

[Dashboard ETF](docs/index.html) · [Universo ETF](data/etf_universe_candidates.csv)

## Stato del progetto
- Framework teorico e universo iniziale di 25 ETF candidati documentati.
- Negoziabilità Fineco non ancora verificata: nessuno dei 25 è certificato come acquistabile su Fineco.
- Prima versione del motore quantitativo aggiunta: rendimento annualizzato, volatilità, massimo drawdown, momentum 12-1 e matrice di correlazione.
- Test automatici e workflow GitHub Actions aggiunti.
- Prime 5 linee Borsa Italiana verificate per ISIN; simboli del provider prezzi ancora da verificare.
- Pipeline prezzi attiva per 6 simboli Yahoo verificati; 19 candidati restano in attesa di mappatura. Nessun ETF approvato, nessuna allocazione o segnalazione operativa attiva.

## Prossime fasi
1. Verificare ISIN e linee negoziabili su Fineco.
2. Mappare in modo documentato ISIN → borsa → ticker del fornitore dati.
3. Collegare una fonte prezzi gratuita e controllare rettifiche, valuta e copertura.
4. Validare le metriche e sviluppare punteggi Value, Carry, Momentum e Trend.
5. Solo dopo i test, costruire allocazione, report e dashboard.

## Documentazione
- [Framework Ilmanen](docs/ILMANEN_CUBE_FRAMEWORK.md)
- [Revisione universo ETF](docs/ETF_UNIVERSE_REVIEW.md)
- [Verifica Fineco](docs/FINECO_TRADABILITY_CHECK.md)
- [Motore quantitativo v1](docs/QUANT_ENGINE_V1.md)
- [Mappatura linee e simboli prezzi](docs/LISTING_AND_PRICE_SYMBOL_MAPPING.md)
- [Pipeline prezzi rettificati](docs/PRICE_INGESTION.md)
- [Registro ISIN → linea → simbolo provider](data/price_symbol_map.csv)
- [Universo ETF CSV](data/etf_universe_candidates.csv)

## Avvertenza
Strumento di ricerca e simulazione, non consulenza finanziaria personalizzata né sistema di esecuzione ordini. Dati e classificazioni possono essere incompleti o ritardati.
