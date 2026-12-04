from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.energy_system.manual_plant_locations import (
    ManualPlantLocations,
)
from zen_namibia.datasets.datasets.technology.manual_renewable_plants import (
    ManualRenewablePlants,
)
from zen_namibia.datasets.datasets.technology.nampower import NamPowerCapacities
from zen_namibia.datasets.datasets.technology.nampower_projects import (
    NamPowerCommittedProjects,
    PlannedHydrogenProjects,
)
from zen_namibia.datasets.datasets.technology.renewables_ninja import (
    STEPS_PER_YEAR,
    RenewablesNinja,
)
from zen_namibia.scenarios import scenarios
from zen_namibia.utils import (
    DATA_YEAR,
    capacity_existing_df,
    capacity_limit_df,
    capacity_lower_limit_df,
)

# Technology in renewable_plants.csv of each element.
TECHNOLOGY = {"photovoltaics": "solar", "onshore_wind_turbine": "wind"}


class RenewableFleet(DatasetCollection):
    """Wind and solar per node: existing plants (renewable_plants.csv plus
    NamPower's Omburu PV unit) with capacity-weighted Renewables.ninja profiles,
    committed and planned projects, and unlimited new capacity after 2023 at
    nodes with a profile. Nodes without plants (Hyphen's site) borrow the
    profile of the node in nodes.csv (profiles_from)."""

    name = "renewable_fleet"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)
        ninja = self.data["renewables_ninja"]
        missing = [f for f in self.data["manual_renewable_plants"].data["profile_file"]
                   if f not in ninja.data]
        if missing:
            raise FileNotFoundError("Missing Renewables.ninja profiles: " + ", ".join(missing))

    def _get_data(self) -> dict[str, Dataset[Any] | DatasetCollection]:
        return {
            "manual_renewable_plants": ManualRenewablePlants(self.source_path),
            "renewables_ninja": RenewablesNinja(self.source_path),
            "nampower_capacities": NamPowerCapacities(self.source_path),
            "nampower_committed_projects": NamPowerCommittedProjects(self.source_path),
            "planned_hydrogen_projects": PlannedHydrogenProjects(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_plant_locations": ManualPlantLocations(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
        }

    def _plants(self, technology: str, year: int) -> pd.DataFrame:
        """Plants with node, capacity and profile file (solar: plus Omburu PV)."""
        plants = self.data["manual_renewable_plants"].plants(technology)[
            ["plant", "node", "capacity_mw", "profile_file"]].copy()
        if technology == "solar":
            omburu = self.data["nampower_capacities"].capacities_in(year)
            if float(omburu["omburu_pv_mw"]) > 0:
                plants = pd.concat([plants, pd.DataFrame([{
                    "plant": "Omburu PV (NamPower)",
                    "node": self.data["manual_plant_locations"].node("omburu_pv"),
                    "capacity_mw": float(omburu["omburu_pv_mw"]),
                    "profile_file": omburu["omburu_pv_profile_file"]}])], ignore_index=True)
        plants["capacity_mw"] = plants["capacity_mw"].astype(float)
        return plants

    def existing_by_node(self, technology: str, year: int) -> dict[str, float]:
        """Existing capacity per node in a year."""
        plants = self._plants(technology, year)
        return plants.groupby("node", sort=False)["capacity_mw"].sum().to_dict()

    def _existing(self, element: Element) -> tuple[str, dict[str, float]]:
        technology = TECHNOLOGY[element.name]
        return technology, self.existing_by_node(technology, DATA_YEAR)

    def profiles(self, element: Element) -> pd.DataFrame:
        """Hourly capacity factor per node: capacity-weighted mean of its plants.
        Wind at Rosh Pinah's node is scaled to NamPower's P50 yield (capped at
        1); the Renewables.ninja Ombepo profile gives about 51%."""
        technology = TECHNOLOGY[element.name]
        ninja = self.data["renewables_ninja"]
        plants = self._plants(technology, DATA_YEAR)
        if plants.empty or (plants["capacity_mw"] <= 0).any():
            raise ValueError(f"{technology} plants need positive capacities")
        columns = {}
        for node, rows in plants.groupby("node", sort=False):
            weighted = sum(row.capacity_mw * ninja.capacity_factor(row.profile_file)
                           for row in rows.itertuples()) / rows["capacity_mw"].sum()
            columns[node] = weighted
        if technology == "wind":
            node = self.data["manual_plant_locations"].node("rosh_pinah_wind")
            target = self.data["nampower_capacities"].performance("wind_capacity_factor")
            columns[node] = (columns[node] * target / float(columns[node].mean())).clip(upper=1.0)
        for node, source in self.data["manual_nodes"].profile_nodes().items():
            columns[node] = columns[source]
        profiles = pd.DataFrame({n: p.to_numpy() for n, p in columns.items()},
                                index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))
        if len(profiles) != STEPS_PER_YEAR:
            raise ValueError(f"{technology} profiles need 8,760 hourly values")
        return profiles

    def expandable_nodes(self, element: Element) -> list[str]:
        """Nodes with an existing plant (so a profile) or a borrowed profile."""
        return list(self._existing(element)[1]) + list(self.data["manual_nodes"].profile_nodes())

    def get_capacity_existing(self, element: Element) -> Attribute:
        """Listed plants as existing capacity in the data year."""
        technology, existing = self._existing(element)
        year = DATA_YEAR
        return element.capacity_existing.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_existing_df(existing, year),
            source=cite(self, f"Existing {year} {technology} fleet per node: plants in "
                              "renewable_plants.csv at their node"
                              + (", plus NamPower's Omburu PV unit (capacities.csv)."
                                 if technology == "solar" else "."),
                        "manual_renewable_plants", "nampower_capacities", "manual_plant_locations"),
        )

    def get_capacity_limit(self, element: Element) -> Attribute:
        """Existing fleet in the data year; unlimited later at nodes with a profile."""
        technology, existing = self._existing(element)
        nodes = self.expandable_nodes(element)
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_limit_df(element, existing, expandable_nodes=nodes),
            source=cite(self, f"Existing {technology} fleet per node in 2023; unlimited in "
                              "later years (assumption) at the nodes with a profile: "
                              f"{', '.join(nodes)}; zero elsewhere.",
                        "manual_renewable_plants", "nampower_capacities", "manual_plant_locations"),
        )

    def get_capacity_lower_limit(self, element: Element) -> Attribute:
        """Existing fleet plus committed projects online by each year; with
        hydrogen (all but no_hydrogen) also the hydrogen projects' renewables."""
        _, existing = self._existing(element)
        projects = self.data["nampower_committed_projects"]
        planned = self.data["planned_hydrogen_projects"]
        share = self.data["assumptions"].value("hyphen_phase1_solar_share")
        nodes = list(dict.fromkeys(projects.nodes(element.name) + planned.nodes(element.name)))
        outside = set(nodes).difference(self.expandable_nodes(element))
        if outside:
            raise ValueError(f"{element.name} projects at nodes without a profile: {outside}")

        def committed(node: str, year: int) -> float:
            return projects.committed_by(element.name, year, node=node)

        def with_hydrogen(node: str, year: int) -> float:
            return committed(node, year) + planned.planned_by(element.name, year, node, share)

        without = capacity_lower_limit_df(element, existing, committed, nodes)
        return element.capacity_lower_limit.set_data(
            default_value=0.0, unit=element.power_unit,
            df=capacity_lower_limit_df(element, existing, with_hydrogen, nodes),
            scenarios=[Scenario(name, df=without)
                       for name, _, _ in scenarios(element, hydrogen="none")],
            source=cite(self, "Existing fleet per node plus committed projects online by each "
                              f"year: {projects.describe(element.name)}. With hydrogen (all but "
                              "no_hydrogen) also the hydrogen projects' renewables: "
                              f"{planned.describe(element.name, share)} (Hyphen Phase 1 "
                              f"{share:.0%} solar, assumption).",
                        "manual_renewable_plants", "nampower_capacities",
                        "nampower_committed_projects", "planned_hydrogen_projects",
                        "assumptions"),
        )

    def get_max_load(self, element: Element) -> Attribute:
        technology = TECHNOLOGY[element.name]
        profiles = self.profiles(element)
        description = (f"Hourly 2023 Renewables.ninja profiles of the {technology} plants at "
                       "each node, normalized by simulated capacity, weighted by installed "
                       "capacity")
        if technology == "wind":
            node = self.data["manual_plant_locations"].node("rosh_pinah_wind")
            target = self.data["nampower_capacities"].performance("wind_capacity_factor")
            description += (f"; at {node} scaled to a {target:.1%} annual capacity factor "
                            "(NamPower P50 yield of the Rosh Pinah wind farm)")
        borrowed = self.data["manual_nodes"].profile_nodes()
        if borrowed:
            description += "; " + ", ".join(f"{n} uses the profile of {src}"
                                            for n, src in borrowed.items())
        return element.max_load.set_data(
            default_value=float(profiles.to_numpy().mean()), unit="1", df=profiles,
            source=cite(self, description + ".", "manual_renewable_plants", "renewables_ninja",
                        "nampower_capacities", "manual_plant_locations", "manual_nodes"),
        )
