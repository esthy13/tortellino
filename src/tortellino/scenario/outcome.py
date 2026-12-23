"""Simulation results of a scenario, compared with the baseline.

Every ethical framework reads from here and nothing else: this is the
single interface between the simulator and the ethics layer.

Both states (baseline and scenario) are stored, not only the deltas:
sufficientarian thresholds ("no road at level of service E/F") need absolute
levels, and Rawls needs to know who started worst off.

Sign convention of the deltas (scenario minus baseline):
positive = WORSE for traffic delay, exhaust, noise and travel time;
positive = BETTER for bus frequency.

Units follow the Fiameni simulator (gfiameni/bologna-tram-traffic), one
simulated hour. Exhaust and noise are relative indices, not grams or dB(A):
they are only meaningful when two scenarios are compared.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Mapping

# Fiameni's `decibels()` floors the energy at 0.05 so a road going silent gives a finite dB change.
_NOISE_FLOOR = 0.05


@dataclass(frozen=True)
class SegmentState:
    """One road segment in one scenario, during the simulated hour."""
    length_m: float
    cars: float                 # vehicles/h
    load: float                 # volume / capacity; > 1 means over capacity
    delay_s: float              # seconds lost per car vs. free flow (30 km/h), whole segment
    los: str = "A"              # level of service A..F, as the simulator computes it
    buses: float = 0.0          # buses/h
    trams: float = 0.0          # trams/h
    # Car-equivalent km in the hour: a bus weighs 5 cars, slow traffic weighs more (speed factor).
    exhaust: float = 0.0
    # Sound energy as car-equivalent passages/h: bus = 8 cars, tram = 5. Compare in dB, see noise_delta_db.
    noise: float = 0.0

    @property
    def delay_hours(self) -> float:
        """Vehicle-hours lost on this segment in the hour."""
        return self.cars * self.delay_s / 3600.0

    @property
    def congested(self) -> bool:
        return self.los in ("E", "F")


@dataclass(frozen=True)
class Outcome:
    # Traffic, exhaust, noise: state per road segment (same keys in both).
    traffic_baseline: Mapping[str, SegmentState] = field(default_factory=dict)
    traffic_scenario: Mapping[str, SegmentState] = field(default_factory=dict)
    # Bus service: trips/hour per street or stop (computed from GTFS, not simulated). Missing key = 0.
    bus_freq_baseline: Mapping[str, float] = field(default_factory=dict)
    bus_freq_scenario: Mapping[str, float] = field(default_factory=dict)
    # Travel: Δ minutes per origin/destination pair (None = trip lost). Optional: may stay empty.
    od_time_delta: Mapping[tuple[str, str], float | None] = field(default_factory=dict)
    # Operator (information only, not an ethical criterion)
    bus_km_saved: float = 0.0

    def __post_init__(self) -> None:
        if set(self.traffic_baseline) != set(self.traffic_scenario):
            raise ValueError("traffic_baseline and traffic_scenario must cover the same segments")

    # --- deltas, per key -------------------------------------------------

    def _segment_delta(self, attr: str) -> dict[str, float]:
        return {k: getattr(self.traffic_scenario[k], attr) - getattr(b, attr)
                for k, b in self.traffic_baseline.items()}

    @property
    def traffic_delay_delta(self) -> dict[str, float]:
        """Δ vehicle-hours lost per segment (positive = worse)."""
        return self._segment_delta("delay_hours")

    @property
    def exhaust_delta(self) -> dict[str, float]:
        """Δ exhaust index per segment (positive = worse)."""
        return self._segment_delta("exhaust")

    @property
    def noise_delta_db(self) -> dict[str, float]:
        """Δ noise in dB per segment, 10·log10(after/before) (positive = worse)."""
        return {k: 10 * math.log10(max(self.traffic_scenario[k].noise, _NOISE_FLOOR)
                                   / max(b.noise, _NOISE_FLOOR))
                for k, b in self.traffic_baseline.items()}

    @property
    def bus_freq_delta(self) -> dict[str, float]:
        """Δ trips/hour per street or stop (positive = better)."""
        keys = set(self.bus_freq_baseline) | set(self.bus_freq_scenario)
        return {k: self.bus_freq_scenario.get(k, 0.0) - self.bus_freq_baseline.get(k, 0.0)
                for k in keys}
