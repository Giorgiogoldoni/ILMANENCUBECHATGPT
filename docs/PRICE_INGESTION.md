# Download, conversione EUR e controllo prezzi

## Pipeline
La pipeline individua i simboli Yahoo verificati, scarica i prezzi rettificati in valuta della linea di quotazione e conserva la matrice originale in `data/prices/adjusted_close.csv`. Il passaggio `scripts/convert_prices_eur.py` rileva la valuta effettiva della quotazione tramite i metadati Yahoo e converte ogni serie in EUR usando il cambio giornaliero. La matrice convertita è salvata separatamente in `data/prices/adjusted_close_eur.csv`.

Per le linee EUR il prezzo resta invariato. Per le altre valute il cambio è espresso in EUR per unità di valuta estera; se Yahoo restituisce la coppia inversa, viene invertita. Il cambio è allineato alle sedute ETF con forward-fill soltanto dell'ultimo cambio già noto: non viene fatto back-fill e non vengono usati dati futuri. Le coppie FX effettivamente utilizzate sono registrate in `reports/fx_conversion_map.csv`.

## Metriche
Rendimenti, volatilità, drawdown, momentum e correlazioni sono calcolati esclusivamente sulla matrice EUR. Le serie raw restano intatte per audit. La valuta del prezzo convertito è indicata come EUR nel report qualità.

## Limiti e controlli
- La valuta rilevata è quella della linea Yahoo utilizzata, non la valuta base del fondo né l'esposizione valutaria sottostante.
- La conversione del prezzo in EUR non elimina il rischio valutario economico del fondo: misura il rendimento dell'investitore in EUR sulla specifica linea quotata.
- Una serie FX assente o una valuta non identificabile causa un errore esplicito, non un prezzo convertito inventato.
- Le date e la copertura storica degli ETF restano differenti; la conversione valutaria non crea osservazioni ETF mancanti.
- I prezzi Yahoo sono rettificati tramite `auto_adjust=True`; fonte gratuita soggetta a ritardi, buchi e revisioni.
- Il motore resta descrittivo: nessun segnale, peso o ordine viene generato.

## Esecuzione
Il workflow feriale scarica i prezzi raw, converte in EUR, ricalcola metriche e correlazioni, aggiorna dashboard e report, esegue i test e committa i file generati.


## Controllo anomalie isolate
La matrice EUR originale non viene modificata. Prima del calcolo dei rendimenti, il processo crea `data/prices/adjusted_close_eur_clean.csv`: un punto viene escluso dalle metriche soltanto se presenta un salto di almeno il 50% rispetto alla seduta precedente e la seduta successiva torna entro il 20% dal livello precedente. È un filtro mirato ai picchi isolati e reversibili, non una correzione automatica di ogni movimento estremo.

Il report `reports/data_quality.csv` espone numero e date dei punti esclusi. Le serie con anomalie restano marcate `CHECK` anche se il calcolo delle altre metriche prosegue; i prezzi originali restano consultabili per audit. Le soglie sono diagnostiche e vanno riviste se si individuano split, fusioni o eventi societari reali.
