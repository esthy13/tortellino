from __future__ import annotations

from tortellino.scenario import Scenario

from .base import EthicalFramework, Score


class Utilitarian(EthicalFramework):
    name = "utilitarian"

    def traffic_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -sum(traffic_delay_delta)

    def bus_service_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # sum/mean of bus_freq_delta

    def travel_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -mean(od_time_delta)
