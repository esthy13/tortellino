"""A redesign scenario: WHAT we change, plus (once simulated) WHAT happened."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from .outcome import Outcome


class ChangeKind(Enum):
    TRUNCATION = "truncation"
    DEVIATION = "deviation"
    SEGMENT_REMOVAL = "segment_removal"


@dataclass(frozen=True)
class RouteChange:
    """One modification applied to one bus route."""
    route_id: str
    kind: ChangeKind
    params: dict = field(default_factory=dict)  # e.g. {"keep_trips_share": 0.5}


@dataclass(frozen=True)
class Scenario:
    id: str
    name: str
    changes: tuple[RouteChange, ...] = ()   # empty tuple = baseline
    outcome: Outcome | None = None          # filled in after simulation

    @property
    def is_baseline(self) -> bool:
        return not self.changes
