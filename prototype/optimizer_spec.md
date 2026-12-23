# Specifica di implementazione: strategia ibrida centro + corridoio del tram

Stato: **progetto, non ancora implementato**. Si basa sul notebook `prototype/07_Central_Bologna_Citywide_Optimization.ipynb`. Dove un dettaglio va verificato prima di scrivere codice, è marcato **[verificare]**.

Il flusso completo è disegnato in [workflow_diagram.md](workflow_diagram.md): leggilo insieme a questo documento. Ogni stato del diagramma ha una riga nella tabella «dove modificare» di quel file.

**Cosa è cambiato rispetto alla versione precedente.** L'ambito non è più solo il centro: la strategia è **ibrida**. In centro si massimizza la copertura; lungo tutta la linea del tram si eliminano i tratti di bus collineari, trasformando le linee lunghe in *feeder* del tram (il tram è il *trunk*). Il criterio per scegliere cosa tagliare è la regola di **Cui 2020**; i punti di troncamento candidati vengono da **Song 2024**.

---

## 1. In una frase

Non c'è un ottimizzatore nel senso di un algoritmo di ricerca. Il metodo è:

> **screening delle linee** (Cui) → **enumerazione** di un insieme discreto di candidati (periferia × centro) → **valutazione** di ciascuno con il modello esistente → **filtro di Pareto** → **quattro regole di scelta**, una per framework etico, applicate alla stessa tabella di risultati.

L'unico algoritmo di ottimizzazione vero e proprio è Dijkstra (cammino minimo, funzione `shortest` del notebook), usato per *generare* le deviazioni in centro, non per scegliere.

**Perché non un algoritmo genetico o NSGA-II (Wei, Zhang, Song):** servono quando le combinazioni sono troppe per provarle tutte. Qui sono circa 200 al massimo, quindi l'enumerazione dà l'ottimo esatto ed è riproducibile. Quei paper usano inoltre domanda O/D o smart card, che non abbiamo.

## 2. Le due zone

Tutto ciò che si misura è assegnato a una di due zone. La distinzione è anche l'asse etico principale: **chi paga il taglio in periferia, e chi ne beneficia in centro**.

| Zona | Definizione | Obiettivo |
|---|---|---|
| **CENTRO** | il poligono `boundary` del notebook | **massima copertura**: soglie di servizio rigide (§6.4) |
| **CORRIDOIO** | fascia di 400 m (`CATCHMENT_M`) attorno al tracciato ufficiale del tram, **fuori** dal centro | si accettano tagli dove il tram sostituisce il bus, con soglie più larghe |

Il traffico è valutato su tutta la città in ogni caso (3443 tratti stradali, già nel notebook).

## 3. Selezione delle linee e candidati

### 3.1 Selezione delle linee (periferia)

Per ogni percorso bus del GTFS (forma + sequenza di fermate):

1. **Collinearità** su **tutta** la linea del tram: chilometri entro 40 m dal binario con direzione entro 45° (`shared_mask`, `OVERLAP_M`, `MAX_ALIGNMENT_ANGLE`). Rossa e verde si uniscono in un solo tracciato; la tratta comune si conta una volta.
2. **Filtro «linea lunga»**: si tengono i percorsi con più di 6 km collineari (regola empirica citata da Cui) **e** lunghezza totale sopra una soglia. La soglia va giustificata: proposta data-driven, il quartile superiore delle lunghezze nel feed. Song definisce un «indice di linea lunghissima» che non ho letto nel dettaglio **[verificare]**.
3. **Screening di Cui** sulla tratta collineare, con i tempi sotto. La tratta è da eliminare se per chi passa al tram il tempo è minore **e** il risparmio relativo supera il **10 %**.
4. **Classifica**: tra le tratte che superano lo screening, si tengono le **2 linee** con più bus-km risparmiabili (`MAX_LINES = 2`).

**Tempi della regola di Cui** (minuti, sulla tratta da fermata bus *i* a fermata bus *j*):

```
T_B   = mediana sulle corse del mattino di (arrivo in j − partenza da i), dal GTFS
T_R(h)= t_acc + h/2 + t_corsa + t_dis + n_tr · TRANSFER_BUFFER
         t_acc, t_dis = distanza a piedi da/verso la fermata del tram / velocità a piedi (4,5 km/h)
         t_corsa      = distanza lungo il tracciato / TRAM_SPEED_KMH (la velocità include già le soste)
         n_tr         = 1 se la linea finisce all'interscambio, 2 se prosegue dopo j (caso point-line-point di Cui)
k(h)  = (T_B − T_R(h)) / T_B        → si elimina se T_R < T_B e k > 0,10
```

**Frequenza di pareggio.** Si risolve `k(h) = 0,10` per *h*:

```
h* = 2 · ( 0,9 · T_B − t_acc − t_corsa − t_dis − n_tr · TRANSFER_BUFFER )
```

`h* ≤ 0`: il taglio non passa per nessuna frequenza. `h* ≥ 15`: passa su tutto l'intervallo 5–15 min. Il risultato è per tratta e dice fino a quale frequenza del tram il taglio regge. È la risposta analitica all'idea di «ottimizzare» la frequenza (§3.4).

**Differenze rispetto a Cui, da dichiarare:** i tempi del bus sono **programmati**, non osservati con GPS in ora di punta, quindi il bus risulta più veloce del reale e il risparmio del tram sottostimato (errore conservativo per il taglio); la **tariffa è ignorata** (si assume tariffa integrata bus/tram **[verificare con TPER]**); il 10 % è una soglia di letteratura, non derivata dai dati.

### 3.2 Operatori e candidati

**Periferia.** Per ogni linea selezionata, l'operatore `truncate` rimuove la tratta collineare a partire da una fermata di **interscambio**, scelta tra le fermate bus entro `CUT_ENDPOINT_M` = 300 m da una fermata del tram (idea dei punti di troncamento candidati di Song). Opzioni per linea: **nessun intervento**, oppure troncamento in una delle **3** fermate di interscambio più vicine al bordo esterno della tratta. Il tratto dopo la tratta rimossa prosegue come frammento separato (come fa già il `central cut` del notebook), senza inventare corse attraverso il tratto soppresso.

Con 2 linee: 4 × 4 = **16 configurazioni periferiche**.

**Centro.** Le operazioni già nel notebook: modo `cut` / `efficient` / `balanced` × quota di corse mantenute {0, .25, .5, .75}, più «nessun intervento centrale» (quota 1): **13 configurazioni centrali**.

**Ponte Matteotti.** Resta come politica di contesto con il valore predefinito del notebook (70 %, `short_turn`) e **non fa parte della griglia**. Variare l'azione (`detour`) è una sensitivity opzionale. Questa è una scelta mia per contenere il numero di candidati; si può rimettere nella griglia a costo di raddoppiarla.

### 3.3 Ricerca: due modalità

| Modalità | Candidati | Quando |
|---|---|---|
| **Esaustiva** | 16 × 13 = **208** | se una valutazione dura meno di ~1 minuto |
| **A due stadi** | stadio 1: 16 configurazioni periferiche con centro invariato. Stadio 2: le 13 configurazioni centrali sui non dominati dello stadio 1 (ipotesi ≤ 6). Circa **90** valutazioni | se la valutazione è lenta |

Nella modalità a due stadi si assume che la scelta periferica non dipenda molto dalla scelta centrale. Il Pareto finale è esatto solo sull'insieme esplorato. Si dichiara nel report.

### 3.4 Scenari di contesto e frequenza del tram

- **S0**: traffico di oggi, senza tram.
- **Riferimento**: tram attivo e bus invariati (con la stessa politica sul ponte). **Cambia con la frequenza**, quindi un riferimento per valore di *h*.

La frequenza del tram **non è una variabile da ottimizzare**: senza il costo di esercizio del tram il valore migliore sarebbe sempre il minimo dell'intervallo, e la decisione non spetta a questo studio (il tram è il *trunk*, fissato dal gestore). Inoltre il motore di traffico usa la frequenza anche per la perdita di capacità delle auto ai semafori con priorità tranviaria. Si usa invece come **asse di scenario**:

- *h* ∈ **{5, 10, 15} min** (rossa e verde con valori propri; il notebook oggi ha 8 e 10 come ipotesi);
- griglia completa solo a *h* = 10; agli altri due valori si rivalutano **solo i non dominati** e i quattro candidati scelti;
- si riporta in quanti dei tre valori ciascuna etica sceglie lo stesso candidato.

Gli orari del tram sono **sintetici**: partenze a intervallo costante in 07:00–09:00, tempo di corsa pari a distanza / velocità. Non risulta un orario ufficiale **[verificare se il progetto indica frequenze]**.

## 4. Indicatori da raccogliere

### 4.1 Aggregati (una riga per candidato)

Già prodotti da `evaluate()`:

| Famiglia | Colonna | Verso del miglioramento |
|---|---|---|
| Traffico | `traffic_delay_delta_hours` (ritardo auto su tutta la città, rispetto al riferimento) | più basso |
| Operatore | `shared_bus_km`, `central_bus_km` | più basso |
| Servizio | `priority_gain_departures_h` | più alto |
| Servizio | `baseline_frequent_lost_pp`, `worst_street_coverage_loss_pp`, `road_length_with_large_frequency_loss_pct` | più basso |
| Viaggi | `lost_od`, `max_delay_min`, `max_extra_transfers`, `mean_journey_min_served` | più basso |
| Validità | `service_feasible`, `city_feasible`, `feasible` | vero |

I valori di servizio e viaggi vanno calcolati **per zona** (centro e corridoio), non solo sul centro come oggi.

### 4.2 Per unità (parte nuova)

Le regole E, R e S lavorano sulle **distribuzioni**, che `evaluate()` oggi non restituisce. Per ogni candidato vanno salvati i vettori di variazioni rispetto al riferimento:

| Famiglia | Unità | Variazione Δ | Origine |
|---|---|---|---|
| **Traffico** | cella esterna × ora (7, 8) | Δ ore di ritardo auto | dettaglio che `city_guards` già calcola. **[verificare]** la dimensione delle celle: il testo del notebook parla di celle da 1 km, il parametro `ZONE_SIZE_M` vale 100 |
| **Servizio** | punto-strada campionato, con zona (centro / corridoio) | Δ corse/ora vicine (`c.trips_per_h − b_cov.trips_per_h`) | `coverage()`, con campionamento esteso al corridoio |
| **Viaggi** | coppia O/D × orario, con zona (centro / periferia) | Δ minuti e Δ trasbordi | `journeys()` |

**Danno** (non negativo, così le regole non maneggiano segni): celle `max(0, Δ ritardo)`; strade `max(0, −Δ corse/h)`; O/D `max(0, Δ minuti)`, con valore sentinella dichiarato per un viaggio perso (es. 90 min = `MAX_TRAVEL`).

**Avvertenza sulle unità.** Mancano dati sulla popolazione: le unità sono **luoghi e viaggi di test, non persone**. Va scritto nel report.

### 4.3 O/D di prova

Le 16 O/D attuali sono tutte in centro e restano. Si aggiungono, per ogni linea selezionata:
- **dal capolinea esterno** verso 3–4 nodi del centro (es. Stazione Centrale, Rizzoli, Strada Maggiore);
- **dalla fermata di interscambio** del troncamento verso gli stessi nodi.

Stessi orari di partenza (07:30, 08:15). Sono i viaggi dei passeggeri colpiti dal taglio. Vincoli da controllare nel codice:
- `anchor(name)` scarta le fermate oltre **3500 m** dall'origine locale: per i capolinea esterni si indica l'ID della fermata, non il nome **[verificare]**;
- `journeys()` usa solo le corse che passano per una fermata del centro nella fascia oraria: il filtro va esteso alle corse che toccano il corridoio, e va dichiarato.

## 5. Filtro di Pareto

Scarta i candidati *dominati*: quelli per cui ne esiste un altro non peggiore su tutti gli indicatori e migliore su almeno uno.

**Quattro assi, da minimizzare** (uno per famiglia; con più assi quasi tutto diventa non dominato):
1. `traffic_delay_delta_hours` (traffico);
2. `shared_bus_km` (operatore);
3. massimo danno O/D, centro e periferia insieme (viaggi);
4. `road_length_with_large_frequency_loss_pct` (servizio).

**Tolleranza di parità ε**: due valori che differiscono meno di ε contano come uguali. Gli effetti attesi sono piccoli (il ritardo in centro varia di circa lo 0,1 %): senza ε il rumore numerico decide chi domina. Proposta: ε = 1 % dell'intervallo osservato tra i candidati, per indicatore, riportata nel report.

**Insieme di partenza**: candidati con vincoli di *validità del modello* soddisfatti. Le soglie etiche **non** si applicano qui: sono la regola S e non devono filtrare in anticipo le altre tre. **[verificare]** quali dei vincoli di `service_feasible` e `city_feasible` sono di validità e quali etici, e separarli.

L'output è l'insieme **P**.

## 6. Le quattro regole di scelta

Tutte leggono la stessa tabella; ciascuna restituisce un candidato (o un insieme di pari merito entro ε). Il diagramma delle regole è in [workflow_diagram.md](workflow_diagram.md).

### 6.1 Utilitarista: somma pesata

```
U(c) = w_T · Δritardo_città(c)
     + shared_bus_km(c) + 0.1 · central_bus_km(c)
     − w_P · guadagno_priorità(c)
     + w_M · Σ_O/D Δminuti(c)
```

`w_T = TRAFFIC_WEIGHT = 5,0` e `w_P = PRIORITY_WEIGHT = 1,0` esistono già. `w_M` è `PASSENGER_MINUTE_COST`, oggi **0,0**: va impostato (proposta: un minuto di viaggio vale ~1 bus-km), altrimenti i passeggeri non pesano. Scelta: `argmin U` su P. I pesi sono giudizi di valore e vanno in sensitivity.

### 6.2 Egualitaria: minima dispersione

```
E(c) = media sulle famiglie f ∈ {celle, strade, O/D} di disp_norm_f(c)
```

`disp_f` è la deviazione standard di Δ **con segno** tra le unità (strade pesate per lunghezza); `disp_norm_f` è riportata a [0,1] con min–max sui candidati di P. Si usa la deviazione standard e non il Gini perché Δ può essere negativo; il Gini si può calcolare in aggiunta sui soli danni. Si applica **solo a P**: il candidato «non fare nulla» ha dispersione zero e vincerebbe sempre se non fosse dominato.

**Indicatore aggiuntivo, da riportare ma non nella regola:** il divario medio di danno tra **corridoio e centro**, che dice a chi va il costo.

### 6.3 Rawlsiana: maximin / leximin

```
R(c) = max sulle famiglie e zone di worst_norm(c),   worst(c) = max sulle unità di danno
```

Scelta: `argmin R` su P. Spareggio **leximin**: in parità entro ε si confronta il secondo danno peggiore, poi il terzo. **Seconda lettura, da riportare come variante:** invece di «chi perde di più», «chi partiva peggio»: si guarda solo il quartile di strade già a bassa frequenza (`priority_mask`) e si minimizza il danno massimo su quel sottoinsieme.

### 6.4 Sufficientarista: soglie

| Famiglia | Zona | Soglia | Parametro |
|---|---|---|---|
| Servizio | centro | perdita di copertura ≤ 1 pp; perdita di strade frequenti ≤ 3 pp; peggior strada ≤ 10 pp | `MAX_COVERAGE_LOSS_PP`, `MAX_FREQUENT_LOSS_PP`, `MAX_STREET_LOSS_PP` |
| Viaggi | centro | ritardo O/D ≤ 5 min; al più 1 trasbordo in più; nessuna O/D persa | `MAX_JOURNEY_DELAY_MIN`, `MAX_EXTRA_TRANSFERS` |
| Servizio | corridoio | perdita di copertura ≤ 5 pp (**proposta**) | nuovo |
| Viaggi | periferia | nessuna O/D persa; al più 2 trasbordi in più (il caso bus → tram → bus di Cui) (**proposta**) | nuovo |
| Traffico | città | nessuna cella esterna oltre la tolleranza | `city_guards` |

Le soglie del corridoio sono **scelte di valore proposte da me**: vanno giustificate nel report e variate in sensitivity.

Procedura: `V(c)` = unità sotto soglia, `D(c)` = deficit `Σ max(0, danno − θ)/θ`. Se esistono candidati con `V = 0`, tra questi si sceglie il minimo di **U** (scelta di progetto: sopra la soglia le differenze non contano, quindi vince il meno costoso). Altrimenti il minimo di **D**, segnalando che **nessun candidato è sufficiente**.

## 7. Output e sensitivity

**Tabelle:** matrice di scelta (candidati di P × U, E, R, S); accordo tra le regole; valori dei quattro candidati scelti nelle tre famiglie e nelle due zone; **frequenza di pareggio h\*** per tratta (§3.1).

**Figure:** fronte di Pareto su coppie di assi con i quattro scelti evidenziati; mappe di Δ per cella e per strada per i quattro scelti.

**Sensitivity:**

| Parametro | Variazione |
|---|---|
| Frequenza del tram *h* | 5, 10, 15 min (§3.4) |
| `TRAM_SPEED_KMH` | ±20 % |
| Soglia di Cui | 5 %, 10 %, 15 % |
| `w_T`, `w_M` | ×0,5, ×1, ×2 |
| Soglie θ | ±20 % |
| ε di parità | 3 valori |
| Azione sul ponte | `short_turn` / `detour` (opzionale) |

Per ogni regola si riporta **in quanti scenari sceglie ciascun candidato**. Se i quattro framework scelgono sempre lo stesso candidato è un risultato; se cambiano per il rumore, la divergenza non è affidabile.

## 8. Modifiche necessarie al notebook

1. **Tram su tutta la linea**: `tram_config`, `anchors` e `tram_services()` oggi coprono solo Saffi–Unità e Mille–Unità. Servono le fermate dell'intera rossa (18,2 km) e verde (7,6 km), agganciate al tracciato ufficiale con la stessa verifica `anchor_to_track_m`; fonti: `network.json` e l'elenco ufficiale delle 50 fermate **[verificare che coprano tutto]**.
2. **Generalizzare l'ambito**: `boundary`, `inside_stops`, il filtro «la linea serve Stazione Centrale» e la regola per cui tutti i punti della tratta tagliata devono stare nel centro (`cut`) vanno resi parametri di una configurazione; per la periferia il filtro sulla stazione non vale.
3. **Zone e campionamento**: `points` (campioni stradali) estesi al corridoio; `coverage()` e `cov_metrics()` restituiscono i valori per zona.
4. **Filtro delle corse rilevanti** (`tt`, oggi: corse che toccano una fermata del centro) esteso alle corse che toccano il corridoio.
5. **Nuove funzioni:** `cui_screen`, `break_even_headway`, `truncate_operator`, `run_search`, `pareto_front`, `rule_utilitarian`, `rule_egalitarian`, `rule_rawlsian`, `rule_sufficientarian`, `sensitivity`.
6. **Esporre i dettagli per unità** da `evaluate()` e `city_guards()` (§4.2).
7. **Chiavi di cache**: `service_cache` e `service_edits` includono configurazione periferica, centrale e *h*, altrimenti candidati diversi si sovrascrivono.
8. **Un riferimento per ogni *h*** (`future_reference` con la frequenza corrispondente).
9. **O/D generate per regola** (§4.3).
10. **Salvataggio** su CSV in `OUT/`: tabella aggregata, dettagli per unità, insieme P, matrice di scelta, frequenze di pareggio.

## 9. Costo e piano a fasi

Il tempo di una singola chiamata a `evaluate()` **non è noto**: va misurato prima di scegliere tra ricerca esaustiva (208) e a due stadi (~90). Nota di stima: le ore sono **mie, non misurate**, e il totale non lascia margine.

| Fase | Contenuto | Ore |
|---|---|---:|
| 1 | Refactor del notebook: ambito parametrico, cache, dettagli per unità, misura del tempo (§8 punti 2, 6, 7, 8) | 12 |
| 2 | Tram su tutta la linea: fermate, aggancio al tracciato, orari sintetici (§8 punto 1) | 10 |
| 3 | Collinearità su tutta la rete, filtro linea lunga, screening di Cui, frequenza di pareggio (§3.1) | 12 |
| 4 | Operatore di troncamento, zone e campionamento del corridoio, O/D periferiche (§3.2, §4.3, §8 punti 3–4, 9) | 12 |
| 5 | Esecuzione della griglia (§3.3) | 6 |
| 6 | Pareto e quattro regole (§5–6) | 12 |
| 7 | Sensitivity (§7) | 6 |
| 8 | Architettura a strati minima: configurazione unica e schema dei dati (§12) | 6 |
| 9 | Figure e tabelle | 5 |
| 10 | Collegamento ai paper e discussione etica | 5 |
| 11 | Report | 14 |
| | **Totale** | **100** |

**Ordine di rinuncia se si sfora:** prima il test del secondo ambito (§12.5), poi la sensitivity sui pesi, poi le figure. Il report a 14 ore è già stretto.

## 10. Limiti da dichiarare nel report

- Le «unità» sono luoghi e viaggi di test, **non persone**: non c'è domanda passeggeri (`DEMAND_CSV = None`). L'utilitarismo è «per km di strada e per O/D campione».
- I tempi del bus sono programmati e non osservati; il tram ha orari **sintetici** e velocità assunta; la tariffa è ignorata.
- La soglia del 10 %, quella di «linea lunga», quelle del corridoio e i pesi dell'utilitarismo sono **scelte di valore**, non risultati.
- Gli effetti sul traffico nel centro sono piccoli (circa 0,1 % del ritardo): servono ε e sensitivity per distinguere i candidati.
- Deviazioni, troncamenti e tempi di giro sono valutati con ipotesi del modello: non sono fattibilità operativa (il notebook lo dichiara già).
- Con la ricerca a due stadi il fronte di Pareto è esatto solo sull'insieme esplorato.
- Il risultato «in centro il taglio non passa Cui, in periferia sì» è un'**ipotesi da verificare**, non un risultato.

## 11. Collegamento ai paper

| Elemento | Riferimento |
|---|---|
| Regola di screening tratta per tratta, soglia del 10 %, caso point-line-point | **Cui 2020** (criterio centrale) |
| Punti di troncamento candidati vicino alla linea principale; fronte di Pareto con somma pesata (qui è la regola U) | **Song 2024** |
| Linee lunghe trasformate in linee di adduzione | Zhang 2018 |
| Deviazione e soppressione | Wei 2020 |
| Costo che passa agli utenti, perché le medie non bastano | Song 2024 (biglietto +39,2 %), Zhang 2018, Gao 2022 |

Non usati come metodo: i modelli di Wei, Zhang e Song richiedono O/D, flussi o smart card; Gao è uno studio ex post con regressione su dati di tessere.

## 12. Estendibilità all'intera città

Obiettivo: lo stesso codice deve girare su un altro ambito cambiando la **configurazione** e non il codice di valutazione e di scelta. La strategia ibrida lo richiede già in parte: centro e corridoio sono due ambiti.

### 12.1 Cinque strati con interfacce fisse

| Strato | Cosa fa | Specifico del centro oggi? | Cosa va reso generico |
|---|---|---|---|
| **1. Ambito (`Scope`)** | dove si interviene e dove si misura | Sì: `boundary`, `inside_stops`, filtro stazione, `MAX_LINES`, poligono del ponte | oggetto di configurazione: regioni, regola di selezione delle linee, siti speciali |
| **2. Operatori** | `cut`, `detour`, `short_turn`, `truncate` | in parte: la tratta tagliabile richiede punti dentro il poligono | interfaccia `operator(pattern, scope) -> modifiche`; un operatore nuovo non tocca gli altri strati |
| **3. Valutatore** | `evaluate()`: traffico, copertura, viaggi | metà: il traffico è già su tutta la città; copertura e O/D no | regione di misura come parametro; O/D generate per regola |
| **4. Indicatori per unità** | Δ per cella, strada, O/D | no, con uno schema fisso | tabella in formato lungo (12.3) |
| **5. Selezione** | Pareto e le quattro regole | **no**: funzioni pure sulla tabella | nulla |

Lo strato 5 è quello che conta di più per l'etica, ed è già indipendente dall'ambito.

### 12.2 L'enumerazione non scala

Il numero di candidati è il **prodotto** delle opzioni di ogni linea. Con 4 opzioni periferiche per linea: 2 linee → 16, 4 → 256, 10 → ~10⁶. Con 13 opzioni per linea (se anche il centro variasse per linea): 4 linee → 28 561, 10 linee → ~10¹¹. La ricerca va quindi dietro un'interfaccia sostituibile:

```python
search(space, evaluate) -> insieme di candidati valutati
```

| Modalità | Quando | Garanzia |
|---|---|---|
| `Exhaustive` | fino a qualche migliaio di candidati (**da implementare ora**) | ottimo esatto |
| `TwoStage` (§3.3) | valutazione lenta | approssimata |
| `PerLineThenCombine` | decine di linee | approssimata: si valuta ogni intervento da solo e si combinano i migliori; **assume effetti additivi**, che sul traffico non è garantito (la ridistribuzione dello spill dipende dalle altre modifiche) e va testato |
| `Greedy` / `NSGA-II` | molte linee e interazioni forti | approssimata, serve un seme fisso |

Su un insieme non esaustivo il «migliore» è il migliore *tra quelli trovati*: va scritto nel report.

### 12.3 Schema dei dati per unità

| Colonna | Significato |
|---|---|
| `candidate_id` | candidato (configurazione completa in una tabella a parte) |
| `scope_id` | ambito usato |
| `family` | `cell`, `street`, `od` |
| `zone` | `centre`, `corridor`, `periphery` |
| `unit_id` | cella, punto-strada o O/D |
| `weight` | peso dell'unità (es. lunghezza) |
| `baseline`, `value`, `delta`, `harm` | come in §4.2 |

Le regole E, R e S leggono solo questa tabella: passare alla città aggiunge righe, non colonne.

### 12.4 Configurazione unica

Un solo file (YAML o dizionario), non le celle:

```
scope:       regioni, regola linee, siti speciali (ponte)
grid:        opzioni periferiche e centrali, oppure modalità di ricerca
tram:        frequenze (asse h), velocità
cui:         soglia di risparmio, soglia di linea lunga
od:          regola di generazione
weights:     w_T, w_P, w_M
thresholds:  θ per famiglia e zona
epsilon:     tolleranze di parità
```

Le chiavi di cache includono l'hash di questa configurazione.

### 12.5 Costo e rischio

L'astrazione costa le 6 ore della fase 8. Il rischio è non provarla mai: il test economico è **far girare lo stesso codice con una seconda configurazione** (es. una sola linea, solo `truncate`, ricerca esaustiva). Se gira senza toccare il codice, l'estendibilità è dimostrata. Non è inclusa nelle 100 ore: è la prima cosa da sacrificare.
