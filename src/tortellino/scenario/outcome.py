"""Simulation results of a scenario, expressed as deltas vs. the baseline.

Every ethical framework reads from here and nothing else: this is the
single interface between the simulator and the ethics layer.
Sign convention: positive delta = WORSE for traffic delay / travel time,
positive delta = BETTER for bus frequency.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


@dataclass(frozen=True)
class Outcome:
    # Traffic: Δ delay hours per grid cell
    traffic_delay_delta: Mapping[str, float] = field(default_factory=dict)
    # Bus service: Δ trips/hour per street, and baseline value (for "who started worst off")
    bus_freq_delta: Mapping[str, float] = field(default_factory=dict)
    bus_freq_baseline: Mapping[str, float] = field(default_factory=dict)
    # Travel: Δ minutes per origin/destination pair (None = trip lost)
    od_time_delta: Mapping[tuple[str, str], float | None] = field(default_factory=dict)
    # Operator (information only, not an ethical criterion)
    bus_km_saved: float = 0.0
