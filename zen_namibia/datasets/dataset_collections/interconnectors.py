from __future__ import annotations

from math import inf
from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.technology.dea_transport import DEATransport
from zen_namibia.datasets.datasets.technology.manual_transmission import ManualTransmission
from zen_namibia.datasets.datasets.technology.sapp import edge_name
from zen_namibia.utils import DATA_YEAR, investment_years, model_years


class Interconnectors(DatasetCollection):
    """Power lines between the Namibian nodes, one capacity per direction:

    - NamPower's corridors: circuits x assumed capacity per circuit by voltage;
      later lines (Auas-Gerus 2024, second Auas-Kokerboom 2028) from their year;
      expandable in the investment years at the DEA overhead line cost per MW-km,
      over the great-circle distance x a length factor; half the cost is charged on
      each direction, so a line built both ways pays its cost once;
    - hydrogen pipelines (hydrogen_link) from each node to its system's port.
    Cross-border trade is at the nodes (ElectricityTrade), not on lines.
    """

    name = "interconnectors"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)
        nodes = set(self.data["manual_nodes"].nodes())
        used = set(self.data["manual_transmission"].data[["node_from", "node_to"]]
                   .to_numpy().ravel())
        if used - nodes:
            raise ValueError(f"Lines use nodes not in nodes.csv: {sorted(used - nodes)}")

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "dea_technology_data_transport": DEATransport(self.source_path),
            "manual_transmission": ManualTransmission(self.source_path),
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
        """Capacity per directed edge in a year."""
        return self.internal_capacities(year).rename_axis("edge")

    def _edges(self, element: Element) -> pd.Index:
        """Edges with capacity in the last model year."""
        return self.capacities(max(model_years(element))).index

    def pipeline_edges(self) -> pd.Index:
        """One hydrogen pipeline from each node to its system's hydrogen port (grid
        regions to NAM_COAST, island nodes to ISL_COAST)."""
        nodes = self.data["manual_nodes"]
        edges = []
        for role, members in (("domestic", nodes.domestic_nodes()), ("island", nodes.island_nodes())):
            port = nodes.hydrogen_port(role)
            edges += [edge_name(n, port) for n in members if n != port]
        return pd.Index(edges, name="edge")

    def get_set_edges(self, element: Element) -> Attribute:
        """One directed edge per direction of each line, plus the hydrogen pipelines."""
        edges = self._edges(element).append(self.pipeline_edges()).drop_duplicates()
        return element.set_edges.set_data(
            df=pd.DataFrame([edge.split("-") for edge in edges],
                            columns=["node_from", "node_to"], index=edges),
            source=cite(self, "One edge per direction of each NamPower corridor, plus one "
                              "hydrogen pipeline edge from each node to its system's hydrogen "
                              "port.", "manual_transmission", "manual_nodes"),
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
        return (f"{what}: NamPower's corridors at circuits in service x assumed capacity per "
                "circuit by voltage (surge impedance loading).")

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
        """Lines in service in the data year; unlimited corridors in the investment
        years."""
        df = self._per_year(element, "capacity_limit", model_years(element))
        df.loc[df.index.get_level_values("year").isin(investment_years(element)),
               "capacity_limit"] = inf
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit, df=df,
            source=cite(self, self._description("Lines in service in the data year")
                        + " Expandable without limit in the investment years."),
        )

    def length_km(self, edge: str) -> float:
        """Line length: great-circle distance between the node coordinates x the
        length factor (assumptions)."""
        return (self.data["manual_nodes"].distance_km(*edge.split("-"))
                * self.data["assumptions"].value("line_length_factor"))

    def _edges_of(self, element: Element) -> pd.Index:
        """The power line's or the hydrogen pipeline's edges."""
        return self.pipeline_edges() if element.name == "hydrogen_link" else self._edges(element)

    def _costs(self, element: Element) -> tuple[str, str, float]:
        """DEA key prefix, name and share of the cost charged per directed edge: half
        for lines (both directions are built), all for the one-way pipelines."""
        if element.name == "hydrogen_link":
            return "h2_pipeline", "hydrogen pipeline", 1.0
        return "hvac_overhead", "overhead AC line", 0.5

    def get_capex_per_distance(self, element: Element) -> Attribute:
        """DEA capex per MW-km, halved per direction for lines."""
        key, what, share = self._costs(element)
        capex = self.data["dea_technology_data_transport"].value(f"{key}_capex")
        edges = self._edges_of(element)
        return element.capex_per_distance_transport.set_data(
            default_value=0.0, unit=f"Euro/({element.power_unit}*km)",
            df=pd.DataFrame({"capex_per_distance_transport": share * capex}, index=edges),
            source=cite(self, f"{what.capitalize()}: EUR {capex:,.0f}/MW/km (2025 euros, not "
                              "deflated)" + (", half on each direction, so a line built both "
                                             "ways pays its cost once" if share < 1 else "")
                              + ".", "dea_technology_data_transport"),
        )

    def get_opex_specific_fixed(self, element: Element) -> Attribute:
        """DEA fixed O&M share x capex x length, halved per direction for lines."""
        key, what, share = self._costs(element)
        dea = self.data["dea_technology_data_transport"]
        per_km = share * dea.value(f"{key}_fixed_om") * dea.value(f"{key}_capex")
        edges = self._edges_of(element)
        return element.opex_specific_fixed.set_data(
            default_value=0.0, unit=f"Euro/{element.power_unit}",
            df=pd.DataFrame({"opex_specific_fixed": [per_km * self.length_km(e) for e in edges]},
                            index=edges),
            source=cite(self, f"Fixed O&M of the {what} "
                              f"({dea.value(f'{key}_fixed_om'):.1%} of capex per year) x length"
                              + (", half on each direction" if share < 1 else "") + ".",
                        "dea_technology_data_transport", "assumptions"),
        )

    def get_lifetime(self, element: Element) -> Attribute:
        key, what, _ = self._costs(element)
        dea = self.data["dea_technology_data_transport"]
        return element.lifetime.set_data(
            default_value=int(dea.value(f"{key}_lifetime")), unit="1",
            source=cite(self, f"Lifetime of the {what}.", "dea_technology_data_transport"))

    def get_pipeline_capacity_limit(self, element: Element) -> Attribute:
        """Hydrogen pipelines: none in the data year, unlimited later."""
        later = set(investment_years(element))
        rows = {(edge, year): (inf if year in later else 0.0)
                for edge in self.pipeline_edges() for year in model_years(element)}
        return element.capacity_limit.set_data(
            default_value=0.0, unit=element.power_unit,
            df=pd.DataFrame({"capacity_limit": list(rows.values())},
                            index=pd.MultiIndex.from_tuples(list(rows), names=["edge", "year"])),
            source=cite(self, "Assumption: a hydrogen pipeline from each node to its system's "
                              "port, unlimited from the first investment year.", "manual_nodes"),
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

    def get_distance(self, element: Element) -> Attribute:
        """Line or pipeline length per edge (length_km), for the capex per MW-km."""
        edges = self._edges_of(element)
        factor = self.data["assumptions"].value("line_length_factor")
        return element.distance.set_data(
            default_value=0.0, unit="km",
            df=pd.DataFrame({"distance": [self.length_km(e) for e in edges]}, index=edges),
            source=cite(self, f"Great-circle distance between the node coordinates x {factor} "
                              "(assumption: routing detours).", "manual_nodes", "assumptions"),
        )
