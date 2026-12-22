from __future__ import annotations

from tortellino.scenario import Scenario

from .base import EthicalFramework, Score


class Rawlsian(EthicalFramework):
    name = "rawlsian"

    def traffic_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # leximin: worst cells first

    def bus_service_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # worst street / lowest-quartile baseline

    def travel_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # worst O/D pair
