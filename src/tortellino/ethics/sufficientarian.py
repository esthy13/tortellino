from __future__ import annotations

from tortellino.scenario import Scenario

from .base import EthicalFramework, Score


class Sufficientarian(EthicalFramework):
    name = "sufficientarian"

    def traffic_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -(cells over tolerance)

    def bus_service_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -(streets below 6 trips/h)

    def travel_eval(self, scenario: Scenario) -> Score:
        raise NotImplementedError  # -(O/D over +5 min or lost)
