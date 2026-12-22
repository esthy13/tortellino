"""Common interface of the ethical frameworks.

Raw values of different frameworks (hours, Gini, minutes, counts) are NOT
comparable. What IS comparable is the ordering each framework induces on the
scenarios. So every Score carries a `key`: a tuple where HIGHER = BETTER,
compared lexicographically (this also covers leximin and "violations, then shortfall").
`details` keeps the human-readable raw numbers for tables and plots.

For the weighted combination of the three domains a single number is needed,
so every Score also has `value` (higher = better; for Rawls the worst-case
value, for sufficientarianism minus the violations...). Values are min-max
normalised ACROSS the scenarios being compared before weighting, so the
weights act on comparable 0..1 scales, not on raw units.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Sequence

from tortellino.scenario import Scenario


@dataclass(frozen=True)
class Score:
    value: float                              # headline scalar, higher = better
    key: tuple[float, ...] = ()               # full lexicographic key; () -> (value,)
    details: dict[str, float] = field(default_factory=dict)

    @property
    def sort_key(self) -> tuple[float, ...]:
        return self.key or (self.value,)


@dataclass(frozen=True)
class Weights:
    """Relative importance of the three domains. Placeholders, NOT final."""
    traffic: float = 2.0
    bus_service: float = 1.0
    travel: float = 1.0


@dataclass(frozen=True)
class Evaluation:
    framework: str
    scenario_id: str
    traffic: Score
    bus_service: Score
    travel: Score


DEFAULT_WEIGHTS = Weights()


class EthicalFramework(ABC):
    name: str

    def __init__(self, weights: Weights = DEFAULT_WEIGHTS) -> None:
        self.weights = weights

    @abstractmethod
    def traffic_eval(self, scenario: Scenario) -> Score: ...

    @abstractmethod
    def bus_service_eval(self, scenario: Scenario) -> Score: ...

    @abstractmethod
    def travel_eval(self, scenario: Scenario) -> Score: ...

    def evaluate(self, scenario: Scenario) -> Evaluation:
        return Evaluation(
            framework=self.name,
            scenario_id=scenario.id,
            traffic=self.traffic_eval(scenario),
            bus_service=self.bus_service_eval(scenario),
            travel=self.travel_eval(scenario),
        )

    def combined_scores(self, scenarios: Sequence[Scenario]) -> dict[str, float]:
        """Weighted 0..1 score per scenario id (relative to this set of scenarios)."""
        evals = [self.evaluate(sc) for sc in scenarios]
        w = self.weights
        total_w = w.traffic + w.bus_service + w.travel
        out = {e.scenario_id: 0.0 for e in evals}
        for domain, weight in (("traffic", w.traffic),
                               ("bus_service", w.bus_service),
                               ("travel", w.travel)):
            vals = [getattr(e, domain).value for e in evals]
            lo, hi = min(vals), max(vals)
            for e, v in zip(evals, vals):
                norm = (v - lo) / (hi - lo) if hi > lo else 0.5
                out[e.scenario_id] += weight * norm / total_w
        return out
