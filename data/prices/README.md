# Prezzi storici

Il motore quantitativo legge `adjusted_close.csv` da questa cartella.

Formato atteso:
- colonna iniziale `Date` (date ISO);
- una colonna per ETF, intestata con ISIN;
- prezzi adjusted close nella valuta della linea di quotazione scelta.

Non inserire ticker non verificati o serie di linee diverse come se fossero omogenee. La mappatura del simbolo e la fonte devono essere documentate prima di popolare il file. Non sono presenti prezzi dimostrativi o sintetici in questo archivio.
