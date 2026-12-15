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
- the redesign frameworks for bus routes where taken from ?
- the Open Data Providers are:
  ?
### The ethical frameworks

1. Utilitarianism — "The greatest total good"

• Idea: Only the sum of benefits minus costs matters. If 100 people gain 2 minutes and 10 lose 5, the net balance is +150 minutes: do it.
• Question: Which candidate produces the largest overall gain?
• Rule: Minimize a weighted sum.
• Indicators from the notebook:
	• Δ car delay hours citywide;
	• overlapping bus-km saved;
	• average travel time change across O/D pairs.
(This is effectively the objective function the notebook already computes.)
• Main critique: Some people's losses are "offset" (or compensated for) by others' gains, even if the same groups are consistently harmed. Weights—such as TRAFFIC_WEIGHT = 5—are value judgments hidden inside a number. Song, Zhang, and Wei reason this way, and that is precisely where the cost shifts onto passengers without the total showing it.

2. Egalitarianism — "Benefits and costs distributed equally"

• Idea: How the outcome is distributed matters. An intervention that greatly improves the city center while worsening the suburbs is suspect, even if the net total is positive.
• Question: Which candidate distributes gains and losses most uniformly?
• Rule: Minimize the inequality of changes across units, measured using the Gini index or the standard deviation of Δ across cells, streets, and O/D pairs.
• Watch out for the "leveling down" objection: The "do nothing" candidate achieves perfect equality because every Δ is zero. For this reason, the rule applies only to candidates on the Pareto frontier—those for which no alternative exists that performs better across all indicators.

3. Rawlsian Justice — "Looking at the worst-off"

• Idea (Rawls, Difference Principle): Inequalities are acceptable only if they improve the position of the most disadvantaged. An intervention is judged by its worst-case outcome, not its average.
• Question: Under which candidate is the worst-off unit best off?
• Rule: Maximin. Choose the candidate whose worst outcome is the least severe. In case of a tie, compare the second-worst, and so on (leximin).
• Two readings, both to be presented:
	• Who loses the most: the cell with the largest delay increase, the street with the greatest frequency loss, the O/D pair with the longest added delay;
	• Who started out worst off: the streets already in the lowest frequency quartile today (priority_mask in the notebook). We check whether they improve or worsen.

4. Sufficientarianism — "At least enough for everyone"

• Idea: Neither equality nor maximization is required. What matters is that no one falls below a minimum threshold. Above the threshold, differences hold no moral weight.
• Question: Which candidate keeps everyone above the minimum thresholds?
• Rule:
	• discard candidates that violate any threshold;
	• if none meet all thresholds, the winner is the one with the smallest shortfall—meaning fewer units below threshold or a smaller distance from it.
• Thresholds already present in the notebook:
	• at least 6 trips/hour within 400 m (FREQUENT_PER_H);
	• maximum O/D delay ≤ 5 min;
	• at most 1 additional transfer;
	• no outer cell exceeding the delay tolerance;
	• coverage loss ≤ 1 percentage point.
(The notebook's hard constraints are already sufficientarian, even if they aren't labeled as such.)
• Critique: Thresholds are arbitrary, and someone sitting just barely above the threshold counts the same as someone far above it.
Se ti serve aiuto per adattare il testo a un registro più formale/accademico o per tradurre altre sezioni del report o del notebook, condividile pure.

![alt text](image.png)
