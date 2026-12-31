# Motore quantitativo — versione 1

## Scopo
Questa prima versione calcola statistiche descrittive da una matrice di prezzi rettificati. Non produce ancora segnali, pesi di portafoglio o ordini.

## Input
Creare `data/prices/adjusted_close.csv`:
- prima colonna: data in formato ISO;
- una colonna per strumento, identificata preferibilmente dall'ISIN;
- valori: prezzi adjusted close nella valuta della linea scelta;
- frequenza giornaliera, senza riempire artificialmente le sedute mancanti.

Non usare il ticker da solo come chiave: lo stesso ETF può avere ticker diversi su borse diverse.

## Metriche
- rendimento annualizzato: crescita composta sul periodo osservato;
- volatilità annualizzata: deviazione standard dei rendimenti giornalieri × radice di 252;
- massimo drawdown: minimo della serie prezzo / massimo storico progressivo − 1;
- momentum 12-1: rendimento tra circa 12 mesi e un mese fa, usando 252 e 21 sedute;
- correlazione: correlazione dei rendimenti giornalieri, con almeno 60 osservazioni comuni.

## Limiti
Le statistiche dipendono dalla qualità dei prezzi, dalla valuta della linea, dai dividendi rettificati e dalla lunghezza dello storico. Non confrontare linee in valute diverse senza rendere esplicito il rischio cambio. La prima versione non corregge per rischio, non effettua ottimizzazione e non è validata fuori campione.

## Esecuzione
Installare `requirements.txt`, aggiungere il CSV dei prezzi e lanciare:

```bash
python scripts/build_metrics.py
```

Gli output vengono scritti in `reports/etf_metrics.csv` e `reports/correlation_matrix.csv`.

## Stato
Motore analitico iniziale e test automatici. Il collegamento a una fonte prezzi gratuita e la mappatura verificata ISIN → linea di quotazione → simbolo dati sono fasi successive. Nessun segnale operativo è attivo.
