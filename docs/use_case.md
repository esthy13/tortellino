```mermaid
---
title: Tortellino — Use Case Diagram
config:
  theme: base
  themeVariables:
    fontFamily: "Helvetica, Arial, sans-serif"
    fontSize: 14px
    primaryTextColor: "#1F2933"
    lineColor: "#3E4C59"
    edgeLabelBackground: "#FFFFFF"
    usecaseActorBkg: "#FFFFFF"
    usecaseActorBorder: "#1F2933"
    usecaseBoundaryBkg: "#FBFCFD"
    usecaseBoundaryBorder: "#3E4C59"
    usecaseIncludeLine: "#1F4E79"
    usecaseExtendLine: "#9A5B00"
---
usecase-beta
direction LR

%% Primary actor
actor Analyst

%% Secondary actors (external systems)
actor DataProvider("Open Data Provider (GTFS, tram plan)")@{ type: hollow, business:true } <<system>>
actor Simulator("Traffic Simulator")@{ type: hollow, business:true } <<system>>

systemBoundary Tortellino("Tortellino")
  Identify("Identify bus routes overlapping tram lines")
  Configure("Configure overlap criteria (threshold, top-N routes)")
  Define("Define redesign scenario (truncation / deviation / segment removal)")
  Simulate("Simulate scenario (incl. baseline)")
  Sensitivity("Run sensitivity analysis (tram frequency) [optional]")
  Evaluate("Evaluate scenario under ethical framework")
  Utilitarian("Utilitarian evaluation")
  Egalitarian("Egalitarian evaluation")
  Rawlsian("Rawlsian evaluation")
  Sufficientarian("Sufficientarian evaluation")
  Compare("Compare scenarios")
  Visualize("Visualize results (maps, tables, charts)")
  Export("Export results")
end

%% Associations: primary actor
Analyst -- Identify
Analyst -- Define
Analyst -- Simulate
Analyst -- Evaluate
Analyst -- Compare

%% Associations: secondary actors
Identify -- DataProvider
Simulate -- Simulator

%% Extend: arrow goes from the optional behaviour to the base use case
Configure ext1@..>:extend Identify
Sensitivity ext2@..>:extend Simulate
Export ext3@..>:extend Visualize

%% Include: arrow goes from the base use case to the always-performed one
Compare inc1@..>:include Visualize

%% Generalization: the ethical frameworks specialise the evaluation
Utilitarian --|> Evaluate
Egalitarian --|> Evaluate
Rawlsian --|> Evaluate
Sufficientarian --|> Evaluate

%% ---------- Styling ----------
%% Animation only on «include»/«extend»: they are already dashed in UML,
%% so the moving dashes show the dependency direction without changing notation.
ext1@{ animation: slow }
ext2@{ animation: slow }
ext3@{ animation: slow }
inc1@{ animation: slow }

%% Muted, print-friendly palette; each group also differs by border style
classDef core     fill:#EAF1FB,stroke:#1F4E79,stroke-width:1.5px,color:#0F2740
classDef ethics   fill:#F3EEF8,stroke:#5B3A8C,stroke-width:1.5px,color:#2E1D47
classDef support  fill:#F4F6F8,stroke:#52606D,stroke-width:1px,color:#1F2933
classDef optional fill:#FFFFFF,stroke:#7B8794,stroke-width:1px,stroke-dasharray:5 3,color:#3E4C59
classDef external fill:#FFFFFF,stroke:#616E7C,stroke-width:1px,color:#3E4C59

class Identify,Define,Simulate,Compare core
class Evaluate,Utilitarian,Egalitarian,Rawlsian,Sufficientarian ethics
class Visualize support
class Configure,Sensitivity,Export optional
class DataProvider,Simulator external
```
## Notes
- the 4 ethical frameworks where defined by our professor
- the redesign frameworks for bus routes where taken from ?
- the Open Data Providers are:
  ?
