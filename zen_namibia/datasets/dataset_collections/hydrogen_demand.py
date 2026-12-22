from __future__ import annotations

from math import inf
from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.datasets.datasets.metadata import AssumptionInformation
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.technology.nampower_projects import NamPowerCommittedProjects
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.dataset_collections.electricity_demand import ElectricityDemand
from zen_namibia.scenarios import (
    DEFAULT, EXPORT_CAP, GRID_CONNECTED, HYDROGEN_EXPORT_PRICE, HYDROGEN_SHARE, scenarios,
)
from zen_namibia.utils import DATA_YEAR, investment_years, model_years

# Datasets cited by the hydrogen demand and export attributes.
HYDROGEN_KEYS = ("electricity_demand", "assumptions", "manual_nodes")


class HydrogenDemand(DatasetCollection):
    """Flat green hydrogen demand (MW, LHV): a share of the year's national
    electricity demand (of the scenario's demand case), delivered at a hydrogen
    port: NAM_COAST when grid-connected, ISL_COAST (the island system) otherwise.
    Electrolysers and hydrogen storage may be built at every node; pipelines
    (Interconnectors) bring hydrogen to the port."""

    name = "hydrogen_demand"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "electricity_demand": ElectricityDemand(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "nampower_committed_projects": NamPowerCommittedProjects(self.source_path),
        }

    def ports(self) -> dict[str, str]:
        """Port where hydrogen is delivered: one for the grid, one for the island."""
        nodes = self.data["manual_nodes"]
        return {role: nodes.hydrogen_port(role) for role in ("domestic", "island")}

    def port(self, hydrogen: str) -> str:
        """Port used by a hydrogen setup."""
        return self.ports()["domestic" if hydrogen in GRID_CONNECTED else "island"]

    def mw_per_mt(self) -> float:
        """Flat demand (MW, LHV) of 1 Mt of hydrogen per year."""
        lhv = self.data["assumptions"].value("hydrogen_lhv")  # kWh/kg = MWh/t
        return 1e6 * lhv / STEPS_PER_YEAR

    def total_mw(self, year: int, access: str, use: str, hydrogen: str) -> float:
        """National flat hydrogen demand (MW, LHV) of a scenario in a model year."""
        share = HYDROGEN_SHARE.get(hydrogen, 0.0)
        if not share or year <= DATA_YEAR:
            return 0.0
        return share * self.data["electricity_demand"].energy_gwh(year, access, use) * 1e3 / STEPS_PER_YEAR

    def mt(self, year: int, access: str, use: str, hydrogen: str) -> float:
        """Hydrogen production (Mt/yr) of a scenario in a model year."""
        return self.total_mw(year, access, use, hydrogen) / self.mw_per_mt()

    def _yearly(self, element: Element, access: str, use: str, hydrogen: str,
                port: str | None = None) -> pd.DataFrame:
        """Hydrogen demand (MW) per model year at one port (the setup's, unless
        ``port`` is given); zero at the other port."""
        years = model_years(element)
        total = [self.total_mw(y, access, use, hydrogen) for y in years]
        port = port or self.port(hydrogen)
        return pd.DataFrame({p: total if p == port else [0.0] * len(years)
                             for p in self.ports().values()},
                            index=pd.Index(years, name="year"))

    def get_demand(self, element: Element) -> Attribute:
        ports = self.ports()
        # Every selected scenario is listed, so all run under their names.
        variations = [Scenario(name, yearly_variations_df=self._yearly(element, a, u, h))
                      for name, a, u, h, _ in scenarios(element)]
        years = investment_years(element)
        setups = "; ".join(
            f"{share:.0%}: " + ", ".join(
                f"{self.mt(y, *DEFAULT[:2], h) * 1e3:,.0f} kt in {y}" for y in years)
            for h, share in HYDROGEN_SHARE.items() if h.startswith("island"))
        return element.demand.set_data(
            default_value=0.0,
            unit=element.power_unit,
            df=self._hourly_ones(),
            yearly_variations_df=self._yearly(element, *DEFAULT),
            scenarios=variations,
            source=cite(
                self,
                "Flat demand: hydrogen energy (LHV) of "
                + " or ".join(f"{s:.0%}" for s in sorted(set(HYDROGEN_SHARE.values())))
                + " of the year's national electricity demand (universal access, rising use). "
                f"{setups}; no_hydrogen: none. Grid-connected: delivered at {ports['domestic']}, "
                "produced from the grid regions; island: delivered at "
                f"{ports['island']}, produced by the island system (mirror nodes without "
                "demand, trade, existing plants or power lines).",
                *HYDROGEN_KEYS,
            ),
        )

    def get_technology_capacity_limit(self, element: Element, energy: bool = False) -> Attribute:
        """Electrolysers and hydrogen storage at every node (grid and island)."""
        return self.data["manual_nodes"].get_new_technology_capacity_limit(
            element, where="namibia", energy=energy)

    def get_biomass_capacity_limit(self, element: Element) -> Attribute:
        """Any grid region; in the hydrogen scenarios only the committed plants, so
        biomass does not supply the electrolysers."""
        limit = self.data["manual_nodes"].get_new_technology_capacity_limit(element)
        if limit.df is None:
            return limit
        projects = self.data["nampower_committed_projects"]
        committed = limit.df.copy()
        committed.iloc[:, 0] = [projects.committed_by(element.name, year, node=node)
                                for node, year in committed.index]
        return limit.set_data(
            scenarios=[Scenario(name, df=committed)
                       for name, _, _, hydrogen, _ in scenarios(element) if hydrogen != "none"],
            source=AssumptionInformation(
                description="Hydrogen scenarios: biomass capacity limited to the committed "
                            "plants (Otjikoto), so biomass does not supply hydrogen."))

    # ---------- export-price runs ----------

    def _hourly_ones(self) -> pd.DataFrame:
        return pd.DataFrame({p: np.ones(STEPS_PER_YEAR) for p in self.ports().values()},
                            index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))

    def get_availability_export(self, element: Element) -> Attribute:
        """Export runs: hydrogen can be sold at the run's port, up to the 25% case's
        output. Other runs: no hydrogen exports."""
        variations = [Scenario(name, yearly_variations_df=self._yearly(
                          element, a, u, EXPORT_CAP, self.port(h)))
                      for name, a, u, h, _ in scenarios(element) if h in HYDROGEN_EXPORT_PRICE]
        return element.availability_export.set_data(
            default_value=0.0, unit=element.power_unit, df=self._hourly_ones(),
            yearly_variations_df=self._yearly(element, *DEFAULT[:2], "none"),
            scenarios=variations,
            source=cite(self, "Export runs only: hydrogen export at the port up to the flat "
                              f"output of the {HYDROGEN_SHARE[EXPORT_CAP]:.0%} "
                              f"{EXPORT_CAP.split('_')[0]} case; none otherwise.", *HYDROGEN_KEYS),
        )

    def get_availability_export_yearly(self, element: Element) -> Attribute:
        """No yearly cap: the hourly cap limits export."""
        return element.availability_export_yearly.set_data(
            default_value=inf, unit=f"{element.power_unit}*h",
            source=cite(self, "No yearly cap; export is limited hourly.", *HYDROGEN_KEYS),
        )

    def get_price_export(self, element: Element) -> Attribute:
        """Export runs: the scenario's price (EUR/kg) as EUR/MWh (LHV)."""
        lhv = self.data["assumptions"].value("hydrogen_lhv")  # MWh/t
        variations = [Scenario(name, df=self._hourly_ones() * HYDROGEN_EXPORT_PRICE[h] * 1e3 / lhv)
                      for name, _, _, h, _ in scenarios(element) if h in HYDROGEN_EXPORT_PRICE]
        return element.price_export.set_data(
            default_value=0.0, unit=f"Euro/({element.power_unit}*h)", df=self._hourly_ones() * 0.0,
            scenarios=variations,
            source=cite(self, "Export runs: assumed export price at the port, "
                              + ", ".join(f"EUR {v:g}/kg" for v in HYDROGEN_EXPORT_PRICE.values())
                              + " (EUR 30/MWh per EUR/kg at the LHV).", *HYDROGEN_KEYS),
        )
