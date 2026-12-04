from __future__ import annotations

from math import inf
from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.dataset_collections.monetary_conversion import MonetaryConversion
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.technology.manual_transmission import (
    ManualCandidateLines,
    ManualLineCosts,
    ManualTransmission,
)
from zen_namibia.datasets.datasets.technology.sapp import SAPPTransferLimits, edge_name
from zen_namibia.scenarios import scenarios
from zen_namibia.utils import DATA_YEAR, investment_years, model_years

# Line whose reported cost prices the candidate lines (line_costs.csv).
COST_REFERENCE_LINE = "auas_kokerboom_2"


class Interconnectors(DatasetCollection):
    """Power lines between the nodes, one capacity per direction:

    - cross-border: SAPP transfer limits;
    - NamPower's internal corridors: circuits x assumed capacity per circuit
      by voltage; later lines (Auas-Gerus 2024, second Auas-Kokerboom 2028)
      from their year; not expandable;
    - candidate lines (Hyphen's site to the grid): any size from their first
      year at the cost per MW-km of the second Auas-Kokerboom line; not in
      no_hydrogen and islanded_hydrogen.
    """

    name = "interconnectors"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)
        nodes = set(self.data["manual_nodes"].nodes())
        used = set(self.data["sapp_transfer_limits"].nodes())
        for key in ("manual_transmission", "manual_candidate_lines"):
            used |= set(self.data[key].data[["node_from", "node_to"]].to_numpy().ravel())
        if used - nodes:
            raise ValueError(f"Lines use nodes not in nodes.csv: {sorted(used - nodes)}")

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "sapp_transfer_limits": SAPPTransferLimits(self.source_path),
            "manual_transmission": ManualTransmission(self.source_path),
            "manual_candidate_lines": ManualCandidateLines(self.source_path),
            "manual_line_costs": ManualLineCosts(self.source_path),
            "monetary_conversion": MonetaryConversion(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
        }

    def internal_capacities(self, year: int) -> pd.Series:
        """MW per directed internal edge from the lines in service in a year."""
        lines = self.data["manual_transmission"].lines_online(year)
        assumptions = self.data["assumptions"]
        capacity = {}
        for line in lines.itertuples():
            mw = line.circuits * assumptions.value(f"line_capacity_{line.voltage_kv}kv")
            for a, b in ((line.node_from, line.node_to), (line.node_to, line.node_from)):
                capacity[edge_name(a, b)] = capacity.get(edge_name(a, b), 0.0) + mw
        return pd.Series(capacity, dtype=float)

    def capacities(self, year: int) -> pd.Series:
        """Capacity per directed edge in a year, cross-border and internal."""
        sapp = self.data["sapp_transfer_limits"].edge_capacities()
        return pd.concat([sapp, self.internal_capacities(year)]).rename_axis("edge")

    def candidate_edges(self) -> dict[str, tuple[str, float, int]]:
        """Directed edges of the candidate lines -> (line, length in km, first year)."""
        edges = {}
        for line in self.data["manual_candidate_lines"].data.itertuples():
            for a, b in ((line.node_from, line.node_to), (line.node_to, line.node_from)):
                edges[edge_name(a, b)] = (line.Index, float(line.length_km), int(line.first_year))
        return edges

    def candidate_capex_per_mw_km(self) -> float:
        """EUR per MW-km per direction of a candidate line: the second Auas-Kokerboom
        line's cost over its length and capacity, halved (ZEN-garden prices each
        direction separately)."""
        ref = self.data["manual_line_costs"].data.loc[COST_REFERENCE_LINE]
        mw = ref.circuits * self.data["assumptions"].value(f"line_capacity_{ref.voltage_kv}kv")
        nad = ref.cost_nad / (mw * ref.length_km) / 2
        return self.data["monetary_conversion"].nad_to_euro(nad)

    def _edges(self, element: Element) -> pd.Index:
        """Edges with capacity in the last model year, plus the candidate lines."""
        last = max(model_years(element))
        existing = self.capacities(last).index
        return existing.append(pd.Index(
            [e for e in self.candidate_edges() if e not in existing], name="edge"))

    def get_set_edges(self, element: Element) -> Attribute:
        """One directed edge per direction of each line."""
        edges = self._edges(element)
        return element.set_edges.set_data(
            df=pd.DataFrame([edge.split("-") for edge in edges],
                            columns=["node_from", "node_to"], index=edges),
            source=cite(self, "One edge per direction of each SAPP interconnector, NamPower "
                              "corridor and candidate line.",
                        "sapp_transfer_limits", "manual_transmission", "manual_candidate_lines"),
        )

    def _per_year(self, element: Element, name: str, years: list[int]) -> pd.DataFrame:
        edges = self._edges(element)
        rows = {(edge, year): self.capacities(year).get(edge, 0.0)
                for edge in edges for year in years}
        return pd.DataFrame(
            {name: list(rows.values())},
            index=pd.MultiIndex.from_tuples(list(rows), names=["edge", "year"]),
        )

    def _description(self, what: str) -> str:
        return (f"{what}: cross-border lines at the SAPP transfer limit per direction; "
                "NamPower's corridors at circuits in service x assumed capacity per circuit by "
                "voltage (surge impedance loading).")

    def get_capacity_existing(self, element: Element) -> Attribute:
        reference_year = DATA_YEAR
        capacities = self.capacities(reference_year)
        capacities = capacities[capacities > 0]
        df = pd.DataFrame(
            {"capacity_existing": capacities.to_numpy()},
            index=pd.MultiIndex.from_tuples(
                [(edge, reference_year) for edge in capacities.index],
                names=["edge", "year_construction"]),
        )
        return element.capacity_existing.set_data(
            default_value=0.0, unit=element.power_unit, df=df,
            source=cite(self, self._description(f"Lines in service in {reference_year}")),
        )

    def get_capacity_limit(self, element: Element) -> Attribute:
        """Lines in service each year (not expandable); candidate lines zero, except
        unlimited from their first year in grid_connected_hydrogen and integrated_hydrogen."""
        df = self._per_year(element, "capacity_limit", model_years(element))
        candidates = self.candidate_edges()
        linked = df.copy()
        for edge, year in df.index:
            if edge in candidates:
                df.loc[(edge, year), "capacity_limit"] = 0.0
                if year >= candidates[edge][2]:
                    linked.loc[(edge, year), "capacity_limit"] = inf
        # Island equals the base model; listing it registers it as a named scenario.
        variations = ([Scenario(name, df=linked) for setup in ("grid", "integrated")
                       for name, _, _ in scenarios(element, hydrogen=setup)]
                      + [Scenario(name, df=df.copy())
                         for name, _, _ in scenarios(element, hydrogen="island")])
        lines = ", ".join(sorted({c[0] for c in candidates.values()}))
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit, df=df, scenarios=variations,
            source=cite(self, self._description(
                "Lines in service in each year, not expandable beyond them")
                + f" Candidate lines ({lines}): zero; unlimited from their first year in "
                  "grid_connected_hydrogen and integrated_hydrogen."),
        )

    def get_capacity_lower_limit(self, element: Element) -> Attribute:
        """Lines commissioned after the data year are built by their year."""
        later = investment_years(element)
        attr = element.capacity_lower_limit
        if not later:
            return attr
        return attr.set_data(
            default_value=0.0, unit=element.power_unit,
            df=self._per_year(element, "capacity_lower_limit", later),
            source=cite(self, self._description(
                "Lines in service in each later year must be built, incl. those "
                "commissioned after the data year")),
        )

    def get_capex_per_distance_transport(self, element: Element) -> Attribute:
        """Only candidate lines cost anything; existing and committed lines are built anyway."""
        capex = self.candidate_capex_per_mw_km()
        ref = self.data["manual_line_costs"].data.loc[COST_REFERENCE_LINE]
        edges = list(self.candidate_edges())
        return element.capex_per_distance_transport.set_data(
            default_value=0.0, unit=f"Euro/({element.power_unit})/km",
            df=pd.DataFrame({"capex_per_distance_transport": [capex] * len(edges)},
                            index=pd.Index(edges, name="edge")),
            source=cite(self, f"Candidate lines: N${ref.cost_nad / 1e9:.1f} bn ({ref.cost_year}) "
                              f"for the second Auas-Kokerboom line ({ref.length_km:.0f} km, "
                              f"{ref.circuits} x {ref.voltage_kv} kV at the assumed capacity per "
                              "circuit) per MW-km, halved per direction, 2023 N$/EUR rate: "
                              f"{capex:.0f} EUR/MW/km per direction. Other lines: zero (built "
                              "anyway).",
                        "manual_line_costs", "assumptions", "monetary_conversion"),
        )

    def get_distance(self, element: Element) -> Attribute:
        """Candidate lines: route length (sets their cost). Others: straight-line
        distance between the nodes, informative only."""
        edges = self._edges(element)
        nodes = self.data["manual_nodes"]
        candidates = self.candidate_edges()
        distances = [candidates[e][1] if e in candidates else nodes.distance_km(*e.split("-"))
                     for e in edges]
        return element.distance.set_data(
            default_value=0.0, unit="km",
            df=pd.DataFrame({"distance": distances}, index=edges),
            source=cite(self, "Candidate lines: route length (candidate_lines.csv), which sets "
                              "their cost. Other lines: great-circle distance between the nodes "
                              "(informative only: no losses or costs).",
                        "manual_nodes", "manual_candidate_lines"),
        )
