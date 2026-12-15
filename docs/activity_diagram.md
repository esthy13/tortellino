# Diagramma di flusso del sistema (stato / attività)

Tre diagrammi in sintassi `stateDiagram-v2` di Mermaid, che mostrano come lavora il sistema descritto in [optimizer_spec.md](optimizer_spec.md). Si leggono dall'alto verso il basso (o da sinistra a destra nei blocchi annidati).

**Come leggerli**
- **Rettangolo arrotondato**: un'attività. Il testo sotto il titolo dice cosa produce.
- **Rombo** (`choice`): una decisione, con la condizione scritta sulla freccia.
- **Barra** (`fork` / `join`): attività eseguite in parallelo, che si ricongiungono.
- **Riquadro che ne contiene altri**: un passo con più sotto-passi.
- **Colori**: grigio = dati e preparazione, blu = nucleo del calcolo, viola = parte etica (selezione).

I diagrammi sono stati controllati solo per la **correttezza della sintassi**; il rendering va guardato nell'anteprima Markdown di VS Code.

---

## 1. Panoramica

```mermaid
---
title: Tortellino - flusso del sistema
config:
  theme: base
  themeVariables:
    fontFamily: "Helvetica, Arial, sans-serif"
    primaryColor: "#FFFFFF"
    primaryBorderColor: "#3E4C59"
    primaryTextColor: "#1F2933"
    lineColor: "#3E4C59"
---
stateDiagram-v2
    direction TB

    [*] --> Config
    Config: Configurazione<br/>ambito, griglia, pesi, soglie, frequenza del tram
    Config --> Dati
    Dati: Carica i dati<br/>GTFS TPER, GIS del tram, strade, motore di traffico
    Dati --> Tram
    Tram: Costruisci il tram<br/>fermate agganciate al tracciato, orari sintetici a frequenza h
    Tram --> Selezione

    state Selezione {
        direction LR
        [*] --> Collineari
        Collineari: Tratti collineari al tram<br/>su tutta la linea
        Collineari --> LineeLunghe
        LineeLunghe: Filtro linea lunga
        LineeLunghe --> Cui
        Cui: Screening di Cui<br/>risparmio di tempo oltre il 10 per cento
        Cui --> Classifica
        Classifica: Prime 2 linee per bus-km risparmiabili
        Classifica --> [*]
    }

    state HaLinee <<choice>>
    Selezione --> HaLinee
    HaLinee --> Candidati: almeno una linea supera Cui
    HaLinee --> Rapporto: nessuna linea supera Cui

    state Candidati {
        direction LR
        [*] --> ForkC
        state ForkC <<fork>>
        ForkC --> Periferia
        ForkC --> Centro
        Periferia: Operatori in periferia<br/>troncamento a 3 interscambi per linea, oppure nessuno
        Centro: Operatori in centro<br/>taglio, deviazione efficiente o bilanciata, quota di corse mantenute
        state JoinC <<join>>
        Periferia --> JoinC
        Centro --> JoinC
        JoinC --> [*]
    }

    state Ricerca <<choice>>
    Candidati --> Ricerca
    Ricerca --> Esaustiva: valutazione veloce
    Ricerca --> ADueStadi: valutazione lenta
    Esaustiva: Griglia completa<br/>periferia per centro
    ADueStadi: Due stadi<br/>prima periferia, poi centro sui non dominati
    Esaustiva --> Valutazione
    ADueStadi --> Valutazione

    state Valutazione {
        direction LR
        [*] --> Servizi
        Servizi: Costruisci i servizi bus<br/>tagli, deviazioni, frammenti di corsa
        state ForkV <<fork>>
        Servizi --> ForkV
        ForkV --> Traffico
        ForkV --> Copertura
        ForkV --> Viaggi
        Traffico: Traffico in citta<br/>ore di ritardo per cella
        Copertura: Copertura e frequenza<br/>zone centro e corridoio
        Viaggi: Tempi di viaggio<br/>O/D centro e periferia
        state JoinV <<join>>
        Traffico --> JoinV
        Copertura --> JoinV
        Viaggi --> JoinV
        JoinV --> Unita
        Unita: Indicatori per unita<br/>delta e danno per cella, strada, O/D
        Unita --> [*]
    }

    state Altri <<choice>>
    Valutazione --> Altri
    Altri --> Valutazione: altro candidato
    Altri --> Pareto: tutti valutati

    Pareto: Filtro di Pareto<br/>quattro assi, tolleranza di parita
    Pareto --> Regole

    state Regole {
        direction LR
        [*] --> ForkR
        state ForkR <<fork>>
        ForkR --> Utilitarista
        ForkR --> Egualitaria
        ForkR --> Rawlsiana
        ForkR --> Sufficientarista
        Utilitarista: Somma pesata
        Egualitaria: Minima dispersione
        Rawlsiana: Maximin e leximin
        Sufficientarista: Soglie
        state JoinR <<join>>
        Utilitarista --> JoinR
        Egualitaria --> JoinR
        Rawlsiana --> JoinR
        Sufficientarista --> JoinR
        JoinR --> [*]
    }

    Regole --> Matrice
    Matrice: Matrice delle scelte<br/>quale regola sceglie quale candidato

    state AltraH <<choice>>
    Matrice --> AltraH
    AltraH --> Tram: altro valore di h, rivaluta i non dominati
    AltraH --> Rapporto: tutti i valori di h fatti

    Rapporto: Rapporto<br/>tabelle, figure, limiti
    Rapporto --> [*]

    classDef dati fill:#F4F6F8,stroke:#52606D,color:#1F2933
    classDef nucleo fill:#EAF1FB,stroke:#1F4E79,color:#0F2740
    classDef etica fill:#F3EEF8,stroke:#5B3A8C,color:#2E1D47
    class Config,Dati,Tram dati
    class Collineari,LineeLunghe,Cui,Classifica,Periferia,Centro,Esaustiva,ADueStadi,Servizi,Traffico,Copertura,Viaggi,Unita nucleo
    class Pareto,Utilitarista,Egualitaria,Rawlsiana,Sufficientarista,Matrice,Rapporto etica
```

**Due anelli da notare.** `Altri` ripete la valutazione per ogni candidato. `AltraH` ripete tutto per ogni valore della frequenza del tram (5, 10, 15 min), ma rivaluta solo i candidati non dominati, per limitare il costo.

**Uscita anticipata.** Se nessuna linea supera lo screening di Cui, il sistema va direttamente al rapporto con il risultato «nessun taglio giustificato». È un risultato valido, non un errore.

---

## 2. Dettaglio: screening di una tratta (Cui e Song)

Eseguito per ogni percorso bus del GTFS. Corrisponde allo stato `Selezione` della panoramica, ed è dove si decide **quali linee e dove tagliare**.

```mermaid
---
title: Screening di una tratta
config:
  theme: base
  themeVariables:
    fontFamily: "Helvetica, Arial, sans-serif"
    primaryColor: "#FFFFFF"
    primaryBorderColor: "#3E4C59"
    primaryTextColor: "#1F2933"
    lineColor: "#3E4C59"
---
stateDiagram-v2
    direction TB

    [*] --> Percorso
    Percorso: Percorso bus dal GTFS<br/>una riga per forma e sequenza di fermate
    Percorso --> Collinearita
    Collinearita: Chilometri collineari al tram<br/>entro 40 m dal binario, direzione entro 45 gradi
    state Collineare <<choice>>
    Collinearita --> Collineare
    Collineare --> Lunga: oltre 6 km collineari
    Collineare --> Mantenuta: altrimenti

    state Lunga <<choice>>
    Lunga --> Tempi: percorso sopra la soglia di lunghezza
    Lunga --> Mantenuta: percorso corto

    Tempi: Tempi sulla tratta<br/>T bus dagli orari GTFS<br/>T tram = accesso + attesa h/2 + corsa + discesa + trasbordo
    Tempi --> Risparmio
    Risparmio: Risparmio relativo<br/>k = (T bus - T tram) / T bus
    state Soglia <<choice>>
    Risparmio --> Soglia
    Soglia --> Pareggio: k oltre il 10 per cento
    Soglia --> Mantenuta: k fino al 10 per cento

    Pareggio: Frequenza di pareggio h*<br/>valore di h per cui k scende al 10 per cento
    Pareggio --> Troncamenti
    Troncamenti: Punti di troncamento candidati<br/>fermate bus entro 300 m da una fermata del tram
    Troncamenti --> Classifica
    Classifica: Punteggio della linea<br/>bus-km risparmiabili sulle tratte che superano Cui
    Classifica --> [*]
    Mantenuta --> [*]

    Mantenuta: Tratta mantenuta<br/>nessun intervento

    classDef nucleo fill:#EAF1FB,stroke:#1F4E79,color:#0F2740
    classDef neutro fill:#F4F6F8,stroke:#52606D,color:#1F2933
    class Percorso,Collinearita,Tempi,Risparmio,Pareggio,Troncamenti,Classifica nucleo
    class Mantenuta neutro
```

---

## 3. Dettaglio: le quattro regole etiche

Corrisponde allo stato `Regole` della panoramica. Le quattro regole leggono la stessa tabella e lavorano in parallelo.

```mermaid
---
title: Le quattro regole di scelta
config:
  theme: base
  themeVariables:
    fontFamily: "Helvetica, Arial, sans-serif"
    primaryColor: "#FFFFFF"
    primaryBorderColor: "#3E4C59"
    primaryTextColor: "#1F2933"
    lineColor: "#3E4C59"
---
stateDiagram-v2
    direction LR

    [*] --> Tabella
    Tabella: Candidati non dominati<br/>indicatori aggregati e per unita
    state ForkR <<fork>>
    Tabella --> ForkR

    state Utilitarista {
        direction LR
        [*] --> SommaU
        SommaU: Calcola U<br/>ritardo, bus-km, priorita, minuti O/D
        SommaU --> MinU
        MinU: Scegli il minimo di U
        MinU --> [*]
    }

    state Egualitaria {
        direction LR
        [*] --> Dispersione
        Dispersione: Deviazione standard del delta<br/>per celle, strade e O/D
        Dispersione --> Normalizza
        Normalizza: Riporta a 0-1 e media sulle famiglie
        Normalizza --> MinE
        MinE: Scegli il minimo di E
        MinE --> [*]
    }

    state Rawlsiana {
        direction LR
        [*] --> Peggiore
        Peggiore: Danno massimo<br/>per famiglia di unita
        Peggiore --> Leximin
        Leximin: Minimo del peggiore<br/>spareggio sul secondo peggiore
        Leximin --> [*]
    }

    state Sufficientarista {
        direction LR
        [*] --> Violazioni
        Violazioni: Conta unita sotto soglia V<br/>e deficit totale D
        state Nessuna <<choice>>
        Violazioni --> Nessuna
        Nessuna --> Spareggio: esistono candidati con V uguale a 0
        Nessuna --> MinD: nessun candidato con V uguale a 0
        Spareggio: Tra questi il minimo di U
        MinD: Minimo di D<br/>segnala che nessuno e sufficiente
        Spareggio --> [*]
        MinD --> [*]
    }

    ForkR --> Utilitarista
    ForkR --> Egualitaria
    ForkR --> Rawlsiana
    ForkR --> Sufficientarista
    state JoinR <<join>>
    Utilitarista --> JoinR
    Egualitaria --> JoinR
    Rawlsiana --> JoinR
    Sufficientarista --> JoinR
    JoinR --> Matrice
    Matrice: Matrice delle scelte<br/>quale regola sceglie quale candidato
    Matrice --> [*]

    classDef etica fill:#F3EEF8,stroke:#5B3A8C,color:#2E1D47
    class Tabella,SommaU,MinU,Dispersione,Normalizza,MinE,Peggiore,Leximin,Violazioni,Spareggio,MinD,Matrice etica
```

---

## 4. Dove modificare: stato del diagramma → codice o parametro

I nomi delle funzioni e dei parametri sono quelli del notebook; **[nuovo]** indica ciò che va ancora scritto (vedi §8 della specifica).

| Stato | Dove si modifica |
|---|---|
| `Config` | file di configurazione unico **[nuovo]** (spec §12.4) |
| `Dati` | caricamento di GTFS, GIS del tram e catalogo strade (celle iniziali del notebook) |
| `Tram` | `tram_config`, `anchors`, `tram_services()`: da estendere a tutta la linea; frequenza `TRAM_HEADWAY`, `GREEN_HEADWAY`; velocità `TRAM_SPEED_KMH` |
| `Collineari` | `shared_mask`, `OVERLAP_M`, `MAX_ALIGNMENT_ANGLE` |
| `LineeLunghe` | soglia di lunghezza **[nuovo]**; soglia collineare di 6 km **[nuovo]** |
| `Cui` | `cui_screen` **[nuovo]**; soglia del 10 %; `TRANSFER_BUFFER`; velocità a piedi `WALK_M_MIN` |
| `Pareggio` | `break_even_headway` **[nuovo]** |
| `Troncamenti` | `truncate_operator` **[nuovo]**; `CUT_ENDPOINT_M` |
| `Classifica` | `MAX_LINES` |
| `Periferia` | opzioni per linea: nessuno o 3 interscambi (spec §3.2) |
| `Centro` | `bus_services(fraction, mode)`; `CENTRAL_RETENTION_GRID`; modi `cut`, `efficient`, `balanced` |
| `Ricerca` | `run_search` **[nuovo]**; modalità esaustiva o a due stadi (spec §3.3, §12.2) |
| `Servizi` | `bus_services`, `bridge_plan`, `BRIDGE_REDUCTION_PCT`, `BRIDGE_ACTION` |
| `Traffico` | `run_traffic`, `city_guards`, `TRAFFIC_WEIGHT` |
| `Copertura` | `coverage`, `cov_metrics`, `CATCHMENT_M`; zone centro e corridoio **[nuovo]** |
| `Viaggi` | `journeys`, `ods`; O/D periferiche **[nuovo]** |
| `Unita` | tabella per unità **[nuovo]** (spec §4.2, §12.3) |
| `Pareto` | `pareto_front` **[nuovo]**; ε di parità |
| `Utilitarista`, `Egualitaria`, `Rawlsiana`, `Sufficientarista` | `rule_*` **[nuovo]**; pesi e soglie nella configurazione |
| `Matrice` | output della matrice di scelta **[nuovo]** |
| `AltraH` | asse delle frequenze, valori {5, 10, 15} |

**Per aggiungere un'attività al diagramma** (ad esempio un nuovo operatore): aggiungi lo stato dentro `Periferia` o `Centro`, collegalo con `-->`, aggiungi una riga alla tabella qui sopra e il parametro corrispondente in §12.4 della specifica. Per un nuovo indicatore, aggiungilo in `Unita` e in §4.2.
