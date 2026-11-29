from __future__ import annotations

from pathlib import Path

from zen_creator import Dataset, DatasetCollection

from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.mission_300 import NationalEnergyCompact
from zen_namibia.datasets.datasets.carrier.un_wpp import UNWorldPopulationProspects

# Assumption item of the 2040 access rate in each access scenario;
# "100" is the compact's universal access target, "const" keeps today's rate.
TARGET_ITEMS = {"80": "access_target_2040_low", "90": "access_target_2040_mid"}


class ElectricityAccess(DatasetCollection):
    """Electricity access scenarios and the demand they add.

    The baseline demand (NamPower actuals, then NIRP 2.7%/yr) is read as
    growth at a constant access rate: the NIRP load forecast covers the
    customers NamPower supplies, so it already contains population growth.
    The access scenarios raise the share of people with electricity linearly
    from the 2023 rate to a 2040 target. Following Jan's method, each newly
    connected person uses as much as the average connected person (national
    demand / (population x access rate)), which grows with the baseline, so
    demand scales with access(year) / access(2023).

    This counts mines and industry in the average, so it is an upper bound
    for the demand of newly connected (mostly rural) households.
    """

    name = "electricity_access"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "national_energy_compact": NationalEnergyCompact(self.source_path),
            "un_world_population_prospects": UNWorldPopulationProspects(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
        }

    @property
    def _compact(self) -> NationalEnergyCompact:
        return self.data["national_energy_compact"]

    def base_year(self) -> int:
        return 2023

    def target(self, access: str) -> float | None:
        """Access rate in the target year, None for constant access."""
        if access == "const":
            return None
        if access == "100":
            return 1.0
        return self.data["assumptions"].value(TARGET_ITEMS[access])

    def access_rate(self, year: int, access: str) -> float:
        """Share of the population with access: linear from 2023 to the
        target in the compact's universal-access year, constant after."""
        start = self._compact.access_rate()
        target = self.target(access)
        if target is None or year <= self.base_year():
            return start
        end_year = self._compact.universal_access_year()
        progress = min(1.0, (year - self.base_year()) / (end_year - self.base_year()))
        return start + (target - start) * progress

    def demand_factor(self, year: int, access: str) -> float:
        """Demand relative to the constant-access baseline in the same year."""
        return self.access_rate(year, access) / self.access_rate(year, "const")

    def people_with_access(self, year: int, access: str) -> float:
        population = self.data["un_world_population_prospects"].population(year)
        return population * self.access_rate(year, access)

    def describe(self, access: str) -> str:
        start = self._compact.access_rate()
        if access == "const":
            return f"access rate constant at {start:.1%} (2023)"
        end_year = self._compact.universal_access_year()
        return (f"access rate linear from {start:.1%} (2023) to {self.target(access):.0%} in "
                f"{end_year}; demand scaled by access / {start:.1%}")
