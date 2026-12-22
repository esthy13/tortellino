from __future__ import annotations

from tortellino.scenario import Scenario

from .base import EthicalFramework, Score


class Egalitarian(EthicalFramework):
    name = "egalitarian"

    def traffic_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -Gini(traffic_delay_delta)

    def bus_service_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -Gini(bus_freq_delta)

    def travel_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -dispersion(od_time_delta)
