from __future__ import annotations

from math import inf
from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.namibia_hydrogen_strategy import (
    NamibiaHydrogenStrategy,
)
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.dataset_collections.interconnectors import Interconnectors
from zen_namibia.scenarios import DEFAULT, HYDROGEN_NAMES, HYDROGEN_TARGETS, scenarios
from zen_namibia.utils import investment_years, model_years


class HydrogenDemand(DatasetCollection):
    """Flat green hydrogen demand (MW, LHV): the production target of the hydrogen
    scenario (Namibia's hydrogen strategy), split equally over the off-grid
    hydrogen sites. A free hydrogen link joins the sites, so the model chooses
    where to produce: the target is national, wherever it is made. Electrolysers
    and hydrogen storage may be built only at the sites."""

    name = "hydrogen_demand"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "namibia_hydrogen_strategy": NamibiaHydrogenStrategy(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "interconnectors": Interconnectors(self.source_path),
        }

    def sites(self) -> list[str]:
        return self.data["manual_nodes"].hydrogen_nodes()

    def mw_per_mt(self) -> float:
        """Flat demand (MW, LHV) of 1 Mt of hydrogen per year."""
        lhv = self.data["assumptions"].value("hydrogen_lhv")  # kWh/kg = MWh/t
        return 1e6 * lhv / 8760.0

    def target_mt(self, hydrogen: str, year: int) -> float:
        """Production target (Mt/yr) of a hydrogen setup in a model year; zero
        without hydrogen and before the strategy's first target year."""
        targets = HYDROGEN_TARGETS.get(hydrogen, {})
        if not targets or year < min(targets):
            return 0.0
        if year not in targets:
            raise ValueError(f"No hydrogen target for {year} in setup '{hydrogen}'")
        return self.data["namibia_hydrogen_strategy"].target_mt(targets[year])

    def _yearly(self, element: Element, hydrogen: str) -> pd.DataFrame:
        """Demand of each model year as a multiple of 1 Mt/yr (at every site)."""
        years = model_years(element)
        target = [self.target_mt(hydrogen, year) for year in years]
        return pd.DataFrame({site: target for site in self.sites()},
                            index=pd.Index(years, name="year"))

    def get_demand(self, element: Element) -> Attribute:
        sites = self.sites()
        share = self.mw_per_mt() / len(sites)
        hourly = pd.DataFrame({site: np.full(STEPS_PER_YEAR, share) for site in sites},
                              index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))
        # The base model is DEFAULT's setup; every selected scenario is listed
        # (the base one with identical data) so all run under their names.
        variations = [Scenario(name, yearly_variations_df=self._yearly(element, hydrogen))
                      for name, _, hydrogen in scenarios(element)]
        strategy = self.data["namibia_hydrogen_strategy"]
        setups = "; ".join(
            f"{HYDROGEN_NAMES[h]}: " + ", ".join(
                f"{strategy.target_mt(item):g} Mt in {year}" for year, item in targets.items())
            for h, targets in HYDROGEN_TARGETS.items())
        return element.demand.set_data(
            default_value=0.0,
            unit=element.power_unit,
            df=hourly,
            yearly_variations_df=self._yearly(element, DEFAULT[1]),
            scenarios=variations,
            source=cite(
                self,
                f"Flat demand: production target of Namibia's green hydrogen strategy x LHV "
                f"({self.mw_per_mt():,.0f} MW per Mt/yr), split equally over the off-grid "
                f"hydrogen sites {', '.join(sites)}, which a free hydrogen link joins (the model "
                f"chooses where to produce). {setups}; no_hydrogen: none.",
            ),
        )

    def get_technology_capacity_limit(self, element: Element, energy: bool = False) -> Attribute:
        """Electrolysers and hydrogen storage only at the hydrogen site."""
        return self.data["manual_nodes"].get_new_technology_capacity_limit(
            element, where="hydrogen", energy=energy)

    # ---------- hydrogen link between the sites ----------

    def get_link_capacity_limit(self, element: Element) -> Attribute:
        """Unlimited between the hydrogen sites in the investment years."""
        edges = self.data["interconnectors"].hydrogen_edges()
        later = set(investment_years(element))
        rows = {(edge, year): (inf if year in later else 0.0)
                for edge in edges for year in model_years(element)}
        df = pd.DataFrame({"capacity_limit": list(rows.values())},
                          index=pd.MultiIndex.from_tuples(list(rows), names=["edge", "year"]))
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit, df=df,
            source=cite(self, "Assumption: a virtual, free link between the off-grid hydrogen "
                              "sites, unlimited from the first investment year, so the national "
                              "target can be produced at either site (no cost of shipping or "
                              "piping hydrogen between them).", "manual_nodes"),
        )

    def get_link_distance(self, element: Element) -> Attribute:
        """Great-circle distance between the sites (informative only)."""
        edges = self.data["interconnectors"].hydrogen_edges()
        nodes = self.data["manual_nodes"]
        return element.distance.set_data(
            default_value=0.0, unit="km",
            df=pd.DataFrame({"distance": [nodes.distance_km(*e.split("-")) for e in edges]},
                            index=edges),
            source=cite(self, "Great-circle distance between the hydrogen sites (informative "
                              "only: no losses or costs).", "manual_nodes"),
        )
