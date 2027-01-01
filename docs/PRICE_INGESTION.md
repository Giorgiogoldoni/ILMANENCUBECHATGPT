# Download e controllo prezzi rettificati

## Pipeline
Prima del download, `scripts/discover_symbols.py` interroga Yahoo Finance usando ISIN e denominazione dello strumento. Abilita un simbolo soltanto se Yahoo lo classifica come ETF, il nome restituito supera una soglia di corrispondenza e un controllo sullo storico recente restituisce prezzi validi. I casi dubbi restano `PENDING`.

`scripts/fetch_prices.py` scarica quindi tutte le righe con stato `VERIFIED`. Usa Yahoo Finance con `auto_adjust=True`; il campo Close restituito viene quindi trattato come prezzo rettificato per split e distribuzioni.

Le colonne del file `data/prices/adjusted_close.csv` sono sempre ISIN, non ticker. Le nuove osservazioni vengono unite allo storico esistente senza sostituire i prezzi precedenti quando la nuova fonte non restituisce una data.

## Simboli attualmente abilitati
- SWDA.MI — IE00B4L5Y983
- EIMI.MI — IE00BKM4GZ66
- IWMO.MI — IE00BP3QZ825
- VAGF.MI — IE00BG47KH54
- CSPXJ.MI — IE00B52MJY50
- IWVL.MI — IE00BP3QZB59

Gli altri candidati vengono ricercati automaticamente a ogni aggiornamento. Non viene applicato automaticamente un suffisso di borsa a un ticker: le corrispondenze ambigue restano escluse.

## Esecuzione
Il workflow `Refresh verified ETF prices` può essere avviato manualmente e ha una pianificazione nei giorni feriali alle 17:30 UTC. Cerca nuovi simboli, scarica i prezzi, calcola metriche e correlazioni, genera `reports/data_quality.csv` con copertura, ultimo dato e anzianità del dato, e committa gli aggiornamenti.

## Controlli e limiti
- I test unitari verificano il filtro delle sole righe verificate e il formato ISIN dell'output.
- Una pagina Yahoo attiva conferma l'esistenza del simbolo, ma non garantisce copertura storica continua né assenza di revisioni del provider.
- I dati possono avere ritardi, buchi o correzioni; `reports/data_quality.csv` rende visibili copertura, missing ratio e freschezza (OK fino a 7 giorni di calendario, altrimenti CHECK).
- Il motore resta descrittivo: nessun segnale, peso o ordine viene generato.
- La ricerca automatica non garantisce una corrispondenza perfetta dell'ISIN: le associazioni ottenute sono validate sul nome e sullo storico, ma vanno controllate se la denominazione è ambigua.
