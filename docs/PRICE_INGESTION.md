# Download e controllo prezzi rettificati

## Pipeline
`scripts/fetch_prices.py` legge `data/price_symbol_map.csv` e scarica esclusivamente righe con stato `VERIFIED`. Usa Yahoo Finance con `auto_adjust=True`; il campo Close restituito viene quindi trattato come prezzo rettificato per split e distribuzioni.

Le colonne del file `data/prices/adjusted_close.csv` sono sempre ISIN, non ticker. Le nuove osservazioni vengono unite allo storico esistente senza sostituire i prezzi precedenti quando la nuova fonte non restituisce una data.

## Simboli attualmente abilitati
- SWDA.MI — IE00B4L5Y983
- EIMI.MI — IE00BKM4GZ66
- IWMO.MI — IE00BP3QZ825
- VAGF.MI — IE00BG47KH54
- CSPXJ.MI — IE00B52MJY50
- IWVL.MI — IE00BP3QZB59

Gli altri 19 candidati restano esclusi finché il simbolo del provider non è verificato. Non viene applicato automaticamente il suffisso `.MI` a un ticker.

## Esecuzione
Il workflow `Refresh verified ETF prices` può essere avviato manualmente e ha una pianificazione nei giorni feriali alle 17:30 UTC. Scarica i prezzi, calcola metriche e correlazioni, genera `reports/data_quality.csv` con copertura, ultimo dato e anzianità del dato, e committa gli aggiornamenti.

## Controlli e limiti
- I test unitari verificano il filtro delle sole righe verificate e il formato ISIN dell'output.
- Una pagina Yahoo attiva conferma l'esistenza del simbolo, ma non garantisce copertura storica continua né assenza di revisioni del provider.
- I dati possono avere ritardi, buchi o correzioni; `reports/data_quality.csv` rende visibili copertura, missing ratio e freschezza (OK fino a 7 giorni di calendario, altrimenti CHECK).
- Il motore resta descrittivo: nessun segnale, peso o ordine viene generato.
- La disponibilità su Fineco è un controllo separato e resta da confermare nel conto dell'utente.
