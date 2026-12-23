# Diagramma delle classi (bozza)

Quattro blocchi (scenario, simulazione, etica, studio), una sola direzione di dipendenza: `Study` orchestra, il resto non si conosce.
Il simulatore di Fiameni sta dietro un'interfaccia (`Simulator`): è l'unico punto che dipende dal suo codice.

```mermaid
classDiagram
    direction LR

    class Scenario {
        +id: str
        +name: str
        +changes: RouteChange[]
        +outcome: Outcome
        +is_baseline() bool
    }
    class RouteChange {
        +route_id: str
        +kind: ChangeKind
        +params: dict
    }
    class Outcome {
        +traffic_delay_delta
        +bus_freq_delta
        +bus_freq_baseline
        +od_time_delta
        +bus_km_saved
    }
    Scenario "1" *-- "0..*" RouteChange
    Scenario "1" o-- "0..1" Outcome

    class Simulator {
        <<interface>>
        +run(scenario, baseline) Outcome
    }
    class FiameniSimulator {
        -model: str
        +run(scenario, baseline) Outcome
    }
    class NetworkData {
        +gtfs
        +tram_gis
        +roads
    }
    Simulator <|.. FiameniSimulator
    FiameniSimulator ..> NetworkData : legge
    Simulator ..> Scenario : riceve
    Simulator ..> Outcome : produce

    class EthicalFramework {
        <<abstract>>
        +weights: Weights
        +traffic_eval(s) Score
        +bus_service_eval(s) Score
        +travel_eval(s) Score
        +evaluate(s) Evaluation
        +combined_scores(ss) dict
    }
    class Utilitarian
    class Egalitarian
    class Rawlsian
    class Sufficientarian
    class Score {
        +value: float
        +key: tuple
        +details: dict
    }
    class Evaluation
    class Weights
    EthicalFramework <|-- Utilitarian
    EthicalFramework <|-- Egalitarian
    EthicalFramework <|-- Rawlsian
    EthicalFramework <|-- Sufficientarian
    EthicalFramework ..> Scenario : legge outcome
    EthicalFramework --> Evaluation : produce
    Evaluation *-- Score
    EthicalFramework o-- Weights

    class OverlapAnalyzer {
        +find_overlaps(network) OverlapReport
    }
    class ScenarioGenerator {
        +generate(overlaps) Scenario[]
    }
    class Study {
        +run() ComparisonReport
    }
    class ComparisonReport {
        +ranks
        +to_table()
        +plot()
    }
    Study o-- OverlapAnalyzer
    Study o-- ScenarioGenerator
    Study o-- Simulator
    Study o-- EthicalFramework
    Study --> ComparisonReport : produce
```

## Perché è fatto così
- **`Simulator` è un'interfaccia**: se il simulatore di Fiameni cambia, o per i test vuoi un finto simulatore con numeri inventati, cambia una sola classe. Anche i framework etici si possono sviluppare e testare senza simulare nulla, costruendo `Outcome` a mano.
- **`Outcome` è l'unico contratto** tra simulazione ed etica.
- **`Study` è l'unica classe che conosce tutto**: corrisponde ai casi d'uso (identifica, definisci, simula, valuta, confronta).
- Si tiene fuori di proposito: stato globale, classi per mappe/grafici (stanno in `ComparisonReport`), e ogni dettaglio interno del simulatore.
