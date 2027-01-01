# Download e controllo prezzi rettificati

## Pipeline
Prima del download, `scripts/discover_symbols.py` interroga Yahoo Finance usando ISIN e denominazione dello strumento. Abilita un simbolo soltanto se Yahoo lo classifica come ETF, il nome restituito supera una soglia di corrispondenza e un controllo sullo storico recente restituisce prezzi validi. I casi dubbi restano `PENDING`.

`scripts/fetch_prices.py` scarica quindi tutte le righe con stato `VERIFIED`. Usa Yahoo Finance con `auto_adjust=True`; il campo Close restituito viene quindi trattato come prezzo rettificato per split e distribuzioni.

Le colonne del file `data/prices/adjusted_close.csv` sono sempre ISIN, non ticker. Le nuove osservazioni vengono unite allo storico esistente senza sostituire i prezzi precedenti quando la nuova fonte non restituisce una data.

## Copertura attuale
La pipeline ha mappato e scaricato **25 serie su 25 candidati**. Il registro completo ISIN → simbolo è `data/price_symbol_map.csv`. La ricerca automatica prova ISIN, denominazione e ticker; preferisce i simboli con almeno 45 osservazioni negli ultimi tre mesi. Le corrispondenze dubbie restano escluse.

## Esecuzione
Il workflow `Refresh verified ETF prices` può essere avviato manualmente e ha una pianificazione nei giorni feriali alle 17:30 UTC. Cerca nuovi simboli, scarica i prezzi, calcola metriche e correlazioni, genera `reports/data_quality.csv` con copertura, ultimo dato e anzianità del dato, e committa gli aggiornamenti.

## Controlli e limiti
- I test unitari verificano il filtro delle sole righe verificate e il formato ISIN dell'output.
- Una pagina Yahoo attiva conferma l'esistenza del simbolo, ma non garantisce copertura storica continua né assenza di revisioni del provider.
- I dati possono avere ritardi, buchi o correzioni; `reports/data_quality.csv` rende visibili copertura, missing ratio e freschezza (OK fino a 7 giorni di calendario, altrimenti CHECK).
- Il motore resta descrittivo: nessun segnale, peso o ordine viene generato.
- La qualità viene controllata anche sulla copertura: oltre il 15% di date mancanti nella storia disponibile produce `CHECK`. Al primo aggiornamento completo, CSJP e IUSN hanno mostrato copertura insufficiente e sono da migliorare.\n- Le serie conservano la valuta della linea Yahoo utilizzata: i rendimenti non sono ancora convertiti in EUR e non vanno confrontati come rendimenti base-EUR finché non sarà aggiunta la conversione valutaria.\n- La ricerca automatica non certifica l'ISIN in modo nativo: le associazioni sono validate per denominazione e storico, ma i casi ambigui richiedono controllo.
