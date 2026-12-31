# ILMANENCUBECHATGPT

Progetto autonomo per ricerca, classificazione e costruzione di un portafoglio quantitativo di ETF UCITS, ispirato al framework di diversificazione dei rendimenti discusso da Antti Ilmanen.

## Principi di progetto

- Separare la **selezione strategica** degli strumenti dalla **gestione tattica** delle esposizioni.
- Diversificare per fonti di rendimento e rischi economici, non soltanto per area geografica o numero di ETF.
- Preferire ETF UCITS, quotati su mercati europei e accessibili tramite Fineco; privilegiare classi ad accumulazione quando disponibili.
- Escludere la leva dal portafoglio strategico.
- Usare dati gratuiti e documentare fonte, data di aggiornamento e limiti di copertura.
- Non generare ordini reali: segnali e pesi sono simulati e soggetti a verifica.
- Integrare KAMA Cloud soltanto come livello tattico separato, senza dipendenze dal repository KAMACLOUDELASTIC.

## Fasi

1. Definizione e verifica del framework teorico: dimensioni, fattori e fonti di rendimento.
2. Costruzione dell'universo ETF con ISIN, ticker, borsa, valuta, TER, replica, distribuzione/accumulazione e benchmark.
3. Classificazione multi-etichetta degli ETF: asset class, esposizione geografica, fattore/stile e rischio macro.
4. Calcolo di rendimento, volatilità, drawdown, correlazioni e contributi al rischio.
5. Costruzione di un'allocazione strategica e di una componente dinamica con limiti di turnover e concentrazione.
6. Report quotidiano e storico delle decisioni.

## Regole metodologiche

- Nessun ETF viene selezionato sulla sola base della performance recente.
- Distinguere esposizione dichiarata dal gestore, esposizione stimata dai dati e classificazione del modello.
- Evitare doppio conteggio di fattori e correlazioni spurie dovute a finestre brevi.
- Confrontare gli strumenti con benchmark coerenti e includere i costi quando si valuta la performance netta.
- Ogni segnale deve indicare data del dato, orizzonte, motivazione e livello di confidenza.
- Prima di attivare pesi dinamici, validare il modello fuori campione e con costi/turnover realistici.

## Struttura prevista

- `config/`: parametri e limiti del portafoglio.
- `data/`: universo strumenti e metadati.
- `docs/`: metodologia, fonti e decisioni progettuali.
- `src/`: acquisizione dati, fattori, rischio e allocazione.
- `reports/`: output generati.
- `.github/workflows/`: aggiornamenti e controlli automatici.

## Stato

Repository inizializzato. Archivio di 25 ETF UCITS candidati creato in `data/etf_universe_candidates.csv`; classificazione e limiti documentati in `docs/ETF_UNIVERSE_REVIEW.md`. La negoziabilità su Fineco è ancora da verificare per tutti i 25 ISIN: stato e procedura sono in `docs/FINECO_TRADABILITY_CHECK.md`. Nessun ETF è ancora approvato per il portafoglio e nessuna allocazione o segnalazione operativa è attiva.

## Avvertenza

Strumento di ricerca e simulazione, non consulenza finanziaria personalizzata né sistema di esecuzione ordini. I dati possono essere incompleti o ritardati.