from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.gh2_namibia import GH2NamibiaPipeline
from zen_namibia.datasets.datasets.carrier.hyiron import HyIronOshivela
from zen_namibia.datasets.datasets.carrier.hyphen import HyphenHydrogen
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.energy_system.manual_plant_locations import (
    ManualPlantLocations,
)
from zen_namibia.scenarios import scenarios
from zen_namibia.utils import model_years


class HydrogenDemand(DatasetCollection):
    """Flat green hydrogen demand (MW, LHV) and where hydrogen technologies may
    be built, per hydrogen scenario:

    - export (all but no_hydrogen): Hyphen Phase 1 at its site, plus Zhero and
      HopHydro at the coast (gh2_namibia), each from its first year;
    - domestic (integrated_hydrogen only): HyIron's Oshivela plant near Arandis.

    The coast projects are on the grid, so in islanded_hydrogen only Hyphen is off it.
    """

    name = "hydrogen_demand"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "hyphen": HyphenHydrogen(self.source_path),
            "hyiron": HyIronOshivela(self.source_path),
            "gh2_namibia_pipeline": GH2NamibiaPipeline(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "manual_plant_locations": ManualPlantLocations(self.source_path),
        }

    def first_year(self) -> int:
        return self.data["hyphen"].first_year()

    def _mw(self, tonnes: float) -> float:
        lhv = self.data["assumptions"].value("hydrogen_lhv")  # kWh/kg = MWh/t
        return tonnes * lhv / 8760.0

    def demand_mw(self) -> float:
        """Hyphen's flat hydrogen demand (MW, LHV)."""
        return self._mw(self.data["hyphen"].demand_tonnes())

    def domestic_tonnes(self) -> float:
        """HyIron's hydrogen use (t/yr): iron output x hydrogen per tonne of iron."""
        per_tonne = self.data["assumptions"].value("hydrogen_per_tonne_iron")
        return self.data["hyiron"].iron_tonnes() * per_tonne

    def domestic_node(self) -> str:
        return self.data["manual_plant_locations"].node("hyiron_oshivela")

    def pipeline_nodes(self) -> list[str]:
        """Nodes of the modelled pipeline projects (Zhero, HopHydro)."""
        return list(dict.fromkeys(self.data["gh2_namibia_pipeline"].modelled()["node"]))

    def _consumers(self, export: bool, domestic: bool) -> list[tuple[str, float, int]]:
        """(node, MW, first year) of each hydrogen consumer."""
        consumers = []
        if export:
            consumers.append((self.data["manual_nodes"].hydrogen_node(), self.demand_mw(),
                              self.first_year()))
            consumers += [(r.node, self._mw(r.tonnes), int(r.first_year))
                          for r in self.data["gh2_namibia_pipeline"].modelled().itertuples()]
        if domestic:
            consumers.append((self.domestic_node(), self._mw(self.domestic_tonnes()),
                              self.data["hyiron"].first_year()))
        return consumers

    def _demand(self, years: list[int], export: bool, domestic: bool
                ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Hourly demand per node and the share of it online in each year."""
        consumers = self._consumers(export, domestic)
        total: dict[str, float] = {}
        for node, mw, _ in consumers:
            total[node] = total.get(node, 0.0) + mw
        hourly = pd.DataFrame({n: np.full(STEPS_PER_YEAR, mw) for n, mw in total.items()},
                              index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))
        yearly = pd.DataFrame(
            {n: [sum(mw for c, mw, first in consumers if c == n and year >= first) / total[n]
                 for year in years] for n in total},
            index=pd.Index(years, name="year"))
        return hourly, yearly

    def get_demand(self, element: Element) -> Attribute:
        years = model_years(element)
        hyphen = self.data["hyphen"]
        export_node = self.data["manual_nodes"].hydrogen_node()
        df, yearly = self._demand(years, export=True, domestic=False)
        no_hydrogen = yearly * 0.0
        integrated_df, integrated_yearly = self._demand(years, export=True, domestic=True)
        variations = (
            [Scenario(name, yearly_variations_df=no_hydrogen)
             for name, _, _ in scenarios(element, hydrogen="none")]
            + [Scenario(name, df=integrated_df, yearly_variations_df=integrated_yearly)
               for name, _, _ in scenarios(element, hydrogen="integrated")]
        )
        domestic_node = self.domestic_node()
        hyiron = self.data["hyiron"]
        projects = "; ".join(f"{name} {r.tonnes:,.0f} t/yr at {r.node} from {r.first_year}"
                             for name, r in self.data["gh2_namibia_pipeline"].modelled().iterrows())
        return element.demand.set_data(
            default_value=0.0,
            unit=element.power_unit,
            df=df,
            yearly_variations_df=yearly,
            scenarios=variations,
            source=cite(
                self,
                f"Hyphen Phase 1 output ({hyphen.demand_tonnes():,.0f} t/yr) x LHV, flat at "
                f"{export_node} from {self.first_year()}; plus the dated pipeline projects "
                f"({projects}). no_hydrogen: no hydrogen demand. "
                f"integrated_hydrogen: also HyIron's Oshivela green iron plant at "
                f"{domestic_node}, {hyiron.iron_tonnes():,.0f} t iron/yr x "
                f"{self.data['assumptions'].value('hydrogen_per_tonne_iron')} t H2/t = "
                f"{self.domestic_tonnes():,.0f} t H2/yr, from {hyiron.first_year()}.",
            ),
        )

    def get_technology_capacity_limit(self, element: Element, energy: bool = False) -> Attribute:
        """Electrolysers and hydrogen storage at Hyphen's site and the pipeline
        nodes; in integrated_hydrogen also at HyIron's node."""
        nodes = self.data["manual_nodes"]
        export_nodes = list(dict.fromkeys(nodes.new_technology_nodes("hydrogen")
                                          + self.pipeline_nodes()))
        integrated_nodes = list(dict.fromkeys(export_nodes + [self.domestic_node()]))
        integrated = nodes.new_technology_limit_df(element, integrated_nodes, energy)
        return nodes.get_new_technology_capacity_limit(
            element, where="hydrogen", energy=energy, extra_nodes=self.pipeline_nodes(),
            scenarios=[Scenario(name, df=integrated)
                       for name, _, _ in scenarios(element, hydrogen="integrated")],
        )
