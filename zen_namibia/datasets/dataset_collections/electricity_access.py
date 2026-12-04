from __future__ import annotations

from pathlib import Path

from zen_creator import Dataset, DatasetCollection

from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.mission_300 import NationalEnergyCompact

# Assumption item of each scenario's 2040 access rate ("100": universal, "const": 2023 rate).
TARGET_ITEMS = {"80": "access_target_2040_low"}


class ElectricityAccess(DatasetCollection):
    """Electricity access scenarios and the demand they add.

    The baseline demand (NamPower, then NIRP growth) is taken as constant
    access. Access rises linearly from the 2023 rate to the compact's 70% in
    2030, then to the scenario's 2040 target. A newly connected person uses as
    much as the average connected person, so demand scales with
    access(year) / access(2023). The average includes mines and industry, so
    this is an upper bound for new (mostly rural) households.
    """

    name = "electricity_access"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "national_energy_compact": NationalEnergyCompact(self.source_path),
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

    def milestones(self, access: str) -> list[tuple[int, float]]:
        """(year, access rate) points: 2023, the compact's 2030 target and the
        scenario's target in the universal-access year (only 2023 if constant)."""
        start = (self.base_year(), self._compact.access_rate())
        target = self.target(access)
        if target is None:
            return [start]
        compact_2030 = self._compact.access_target_2030()
        end = (self._compact.universal_access_year(), target)
        if not start[1] <= compact_2030 <= target:
            raise ValueError(f"2030 access target {compact_2030:.0%} must lie between the "
                             f"2023 rate and the {access} target")
        return [start, (2030, compact_2030), end]

    def access_rate(self, year: int, access: str) -> float:
        """Access rate, linear between the milestones and constant outside them."""
        points = self.milestones(access)
        if year <= points[0][0]:
            return points[0][1]
        for (y0, a0), (y1, a1) in zip(points, points[1:]):
            if year <= y1:
                return a0 + (a1 - a0) * (year - y0) / (y1 - y0)
        return points[-1][1]

    def demand_factor(self, year: int, access: str) -> float:
        """Demand relative to the constant-access baseline in the same year."""
        return self.access_rate(year, access) / self.access_rate(year, "const")

    def describe(self, access: str) -> str:
        start = self._compact.access_rate()
        if access == "const":
            return f"access rate constant at {start:.1%} (2023)"
        path = ", ".join(f"{rate:.0%} in {year}" for year, rate in self.milestones(access)[1:])
        return (f"access rate linear from {start:.1%} (2023) to {path}; demand scaled by "
                f"access / {start:.1%}")
