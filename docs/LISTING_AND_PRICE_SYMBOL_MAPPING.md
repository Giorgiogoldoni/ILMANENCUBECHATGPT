# Mappatura linee di quotazione e simboli prezzi

## Regola di identificazione
La chiave primaria dello strumento è l'ISIN. Il ticker identifica una specifica linea di quotazione e non è sufficiente da solo. La presenza di una linea su Borsa Italiana non prova che lo strumento sia negoziabile sul conto Fineco.

## Stato al 31/12/2026
Sono state verificate sulle schede Borsa Italiana le linee seguenti:
- IE00B4L5Y983 — SWDA
- IE00BKM4GZ66 — EIMI
- IE00BP3QZ825 — IWMO
- IE00BG47KH54 — VAGF
- LU0290358497 — XEON

Le schede Borsa Italiana indicano il mercato ETFplus e il relativo codice alfanumerico. La verifica non certifica la disponibilità Fineco.

## Simboli del fornitore dati
I simboli Yahoo Finance sono lasciati intenzionalmente vuoti finché non vengono verificati con un riscontro diretto e una prova di copertura storica. Non trasformare automaticamente un ticker in un suffisso come `.MI`: il simbolo del fornitore può differire dalla sigla di Borsa.

## File operativo
`data/price_symbol_map.csv` è il registro controllato:
- ISIN e linea di quotazione;
- URL della fonte di verifica;
- fornitore dati previsto;
- simbolo del fornitore;
- stato della verifica.

Non avviare l'importazione prezzi per righe con `provider_symbol_status=NOT VERIFIED`. Nessun prezzo o simbolo viene inventato o riempito artificialmente.

## Prossimo passaggio
Verificare il simbolo del provider e scaricare un campione di prezzi rettificati per ciascuna linea, controllando date, valuta, buchi, duplicati e continuità prima di abilitare l'intero universo.
