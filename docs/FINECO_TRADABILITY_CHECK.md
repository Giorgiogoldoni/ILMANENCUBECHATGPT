# Verifica negoziabilità su Fineco — 31 dicembre 2026

## Esito della verifica

**Nessuno dei 25 candidati è ancora certificato come negoziabile su Fineco.**

Il controllo pubblico ha confermato che Fineco mette a disposizione un ETF Center nell'area riservata, dove cercare e analizzare gli strumenti. La documentazione pubblica descrive la ricerca per strumento e la selezione degli ETF; non pubblica però un elenco completo, interrogabile dall'esterno, che consenta di certificare la presenza di ciascuno dei 25 ISIN.

Di conseguenza, nel CSV tutti i candidati hanno:
- `fineco_status = DA VERIFICARE IN AREA RISERVATA FINECO`
- `fineco_checked_date` vuoto, perché non è stata eseguita una verifica autenticata.
- `fineco_evidence` con la motivazione del mancato riscontro.

Questa scelta è intenzionale: non trasformiamo una quotazione su Borsa Italiana o su un'altra sede europea in una falsa conferma di negoziabilità su Fineco.

## Procedura per la verifica definitiva

Per ogni ETF, usare l'ISIN (non il solo ticker):

1. Accedere a Fineco.
2. Aprire **Mercati e Trading → ETF e ETC → ETF, ETC ed ETN Center** (la denominazione può variare leggermente nell'interfaccia).
3. Cercare l'ISIN completo.
4. Selezionare la specifica linea di quotazione e controllare che sia possibile aprire la scheda operativa / book e inserire un ordine.
5. Registrare mercato, ticker della linea, valuta e data del controllo.
6. Se lo strumento compare solo in ricerca informativa ma non consente l'ordine, non marcarlo come negoziabile.

## Significato degli stati

| Stato | Significato |
|---|---|
| `VERIFICATO NEGOZIABILE` | Ricerca per ISIN e accesso alla schermata ordine/book confermati in Fineco alla data indicata. |
| `PRESENTE, ORDINE NON CONFERMATO` | Lo strumento compare, ma non è stata verificata la possibilità di inserire un ordine. |
| `NON TROVATO` | ISIN non trovato nella ricerca Fineco alla data indicata. |
| `DA VERIFICARE IN AREA RISERVATA FINECO` | Nessun controllo autenticato disponibile. È lo stato iniziale di tutti i 25 candidati. |

## Cosa serve per completare il controllo

La verifica definitiva richiede una fonte autenticata Fineco. È possibile completarla usando un'esportazione o un elenco ottenuto dall'ETF Center, oppure controllando gli ISIN nell'area riservata e fornendo l'esito. Non servono credenziali, password, codici OTP o dati del conto: non condividerli.

## Fonte e limiti

- [Fineco ETF Center / promozione ETF](https://landing.finecobank.com/focus-etf/): descrive l'offerta ETF e l'accesso agli strumenti disponibili sulla piattaforma.
- [Guida Fineco agli ETF e al Piano Replay](https://images.fineco.it/cms/mail/immagini/guide/ETF-Fineco.pdf): illustra la ricerca e selezione degli ETF nell'area Fineco.
- [Fogli informativi Fineco](https://finecobank.com/it/public/fogli-informativi/): condizioni e mercati di negoziazione; non sostituisce la verifica del singolo ISIN nell'area riservata.

## Stato

- Candidati esaminati: **25**
- Verificati negoziabili su Fineco: **0**
- Da verificare nell'area riservata: **25**
- Non trovati: **0** (nessuno è stato testato in area riservata)

La colonna relativa alla quotazione locale è separata da quella Fineco. Le informazioni di quotazione già presenti nel file sono conservate, ma non vengono considerate prova di accessibilità tramite Fineco.
