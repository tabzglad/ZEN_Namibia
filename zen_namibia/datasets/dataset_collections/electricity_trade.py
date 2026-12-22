from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element, Scenario

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.dataset_collections.electricity_demand import ElectricityDemand
from zen_namibia.datasets.dataset_collections.monetary_conversion import MonetaryConversion
from zen_namibia.datasets.datasets.assumptions.no_hydrogen_imports import NoHydrogenImports
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)
from zen_namibia.datasets.datasets.carrier.nampower import NamPowerPrices
from zen_namibia.datasets.datasets.carrier.manual_import_contracts import ManualImportContracts
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.carrier.sapp import TOU_COLUMNS, SAPPMarketPrices
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.datasets.datasets.technology.manual_interconnectors import (
    ManualPlannedInterconnectors,
)
from zen_namibia.datasets.datasets.technology.sapp import SAPPTransferLimits
from zen_namibia.scenarios import GRID_EXPORT, scenario_name, scenarios
from zen_namibia.utils import DATA_YEAR, model_years


class ElectricityTrade(DatasetCollection):
    """Electricity imports and exports at the border nodes.

    South: buys and sells on the SAPP market at the hourly price, up to the SAPP
    line limit (the only node that exports). North: buys from Zambia and
    Zimbabwe at NamPower's average import price, up to the contracts.
    """

    name = "electricity_trade"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "sapp_market_prices": SAPPMarketPrices(self.source_path),
            "nampower_prices": NamPowerPrices(self.source_path),
            "manual_import_contracts": ManualImportContracts(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "sapp_transfer_limits": SAPPTransferLimits(self.source_path),
            "manual_planned_interconnectors": ManualPlannedInterconnectors(self.source_path),
            "monetary_conversion": MonetaryConversion(self.source_path),
            "electricity_demand": ElectricityDemand(self.source_path),
            "assumptions": ZENNamibiaAssumptions(self.source_path),
            "no_hydrogen_imports": NoHydrogenImports(self.source_path),
        }

    @property
    def _nodes(self) -> ManualNodes:
        return self.data["manual_nodes"]

    def import_limits(self, year: int = DATA_YEAR) -> dict[str, float]:
        """Most a node can import in one hour (MW): South, its border lines; North,
        per line, the smaller of the line and the contracts on it."""
        namibian = self._nodes.namibian_nodes()
        lines = self.data["sapp_transfer_limits"].node_limits(namibian).add(
            self.data["manual_planned_interconnectors"].node_limits(namibian, year),
            fill_value=0.0)
        caps = self.data["manual_import_contracts"].import_caps_mw(year)
        sapp = self._nodes.sapp_market_node()
        limits = {sapp: float(lines.loc[sapp].sum())}
        for node in self._nodes.contract_nodes():
            limits[node] = float(sum(min(mw, lines.get((node, line), 0.0))
                                     for (n, line), mw in caps.items() if n == node))
        return limits

    def contract_price(self) -> float:
        """NamPower's average import price (EUR/MWh), used for the North contracts."""
        nad = self.data["nampower_prices"].value("electricity_import_price")
        return self.data["monetary_conversion"].nad_to_euro(nad)

    def sapp_price(self, year: int) -> np.ndarray:
        """Hourly SAPP price (EUR/MWh) from the monthly time-of-use prices."""
        sapp = self.data["sapp_market_prices"]
        usd_per_eur = self.data["monetary_conversion"].monthly_usd_per_eur(year)
        monthly = {period: sapp.monthly_usd_per_mwh(year, period) / usd_per_eur
                   for period in TOU_COLUMNS}
        return sapp.hourly_from_monthly(year, monthly)

    def sapp_export_price(self) -> np.ndarray:
        """Hourly 2023 SAPP price, capped at the contract price so that North
        contract power cannot be resold at a profit."""
        return np.minimum(self.sapp_price(DATA_YEAR), self.contract_price())

    @staticmethod
    def _hourly_df(by_node: dict[str, np.ndarray | float]) -> pd.DataFrame:
        return pd.DataFrame(
            {node: np.ones(STEPS_PER_YEAR) * values for node, values in by_node.items()},
            index=pd.RangeIndex(STEPS_PER_YEAR, name="time"),
        )

    def _hourly(self, attr: Attribute, default: float, unit: str,
                by_node: dict[str, np.ndarray | float], source,
                variations: list[Scenario] | None = None) -> Attribute:
        return attr.set_data(default_value=default, unit=unit, df=self._hourly_df(by_node),
                             source=source, scenarios=variations)

    def _assumed(self, item: str) -> float:
        return self.data["assumptions"].value(item)

    def sapp_growth(self, element: Element) -> pd.DataFrame:
        """Rising-SAPP sensitivity: SAPP price per year relative to 2023 (North flat)."""
        years = model_years(element)
        growth = self._assumed("sapp_price_growth")
        sapp = self._nodes.sapp_market_node()
        return pd.DataFrame(
            {node: [(1 + growth) ** (y - DATA_YEAR) if node == sapp else 1.0 for y in years]
             for node in [sapp, *self._nodes.contract_nodes()]},
            index=pd.Index(years, name="year"))

    def get_price_import(self, element: Element) -> Attribute:
        sapp_node = self._nodes.sapp_market_node()
        rising = [Scenario(name, yearly_variations_df=self.sapp_growth(element))
                  for name, *_, trade in scenarios(element) if trade == "sapp_rising"]
        return self._hourly(
            element.price_import, self.contract_price(), f"Euro/({element.power_unit}*h)",
            {sapp_node: self.sapp_price(DATA_YEAR)},
            cite(self, f"{sapp_node}: hourly SAPP market price (monthly time-of-use prices, "
                       f"Eskom peak hours). {', '.join(self._nodes.contract_nodes())}: NamPower's "
                       "average import price. Rising-SAPP sensitivity: SAPP price "
                       f"+{self._assumed('sapp_price_growth'):.0%} a year from {DATA_YEAR}.",
                 "sapp_market_prices", "nampower_prices", "manual_nodes", "monetary_conversion",
                 "assumptions"),
            rising,
        )

    def get_price_export(self, element: Element) -> Attribute:
        """2023 and the grid hydrogen export runs: the SAPP price. Other runs: a
        token price, so only surplus is exported and no plant is built to export."""
        sapp_node = self._nodes.sapp_market_node()
        sapp = self.sapp_export_price()
        if DATA_YEAR in model_years(element):
            price, sapp_runs = sapp, []
        else:
            price = self._assumed("surplus_export_price")
            sapp_runs = [Scenario(name, df=self._hourly_df({sapp_node: sapp}))
                         for name, *_, hydrogen, _ in scenarios(element) if hydrogen in GRID_EXPORT]
        return self._hourly(
            element.price_export, 0.0, f"Euro/({element.power_unit}*h)", {sapp_node: price},
            cite(self, f"Exports at {sapp_node}. 2023 and grid hydrogen export runs: SAPP price, "
                       "capped at the North contract price. Other runs: "
                       f"{self._assumed('surplus_export_price'):g} EUR/MWh, so only surplus is "
                       "exported.", "sapp_market_prices", "nampower_prices", "manual_nodes",
                 "monetary_conversion", "assumptions"),
            sapp_runs,
        )

    def get_availability_import(self, element: Element) -> Attribute:
        """Imports only at the border nodes, up to import_limits each year."""
        years = model_years(element)
        by_year = {y: self.import_limits(y) for y in years}
        first = by_year[years[0]]
        variation = None
        if len(years) > 1:
            variation = pd.DataFrame(
                {n: [by_year[y][n] / first[n] if first[n] else 1.0 for y in years] for n in first},
                index=pd.Index(years, name="year"))
        return element.availability_import.set_data(
            default_value=0.0, unit=element.power_unit, df=self._hourly_df(first),
            yearly_variations_df=variation,
            source=cite(self, "Imports only at the border nodes: "
                       + "; ".join(f"{y}: " + ", ".join(f"{n} {v:,.0f} MW" for n, v in l.items())
                                   for y, l in by_year.items())
                       + ". South: the South African lines. North: the Zambezi link (ZESCO, "
                         "ZPC) and, later, the ANNA link to Angola.",
                 "manual_import_contracts", "sapp_transfer_limits",
                 "manual_planned_interconnectors", "manual_nodes"),
        )

    def import_caps(self, element: Element, access: str, use: str) -> pd.DataFrame:
        """Import-cap sensitivity: yearly imports (MWh) per border node, at most
        import_cap_share of national demand, split by the nodes' import limits."""
        share = self._assumed("import_cap_share")
        demand = self.data["electricity_demand"]
        rows = {}
        for year in model_years(element):
            limits = self.import_limits(year)
            total = sum(limits.values())
            cap = share * demand.energy_gwh(year, access, use) * 1000.0
            rows.update({(n, year): cap * mw / total for n, mw in limits.items()})
        return pd.DataFrame({"availability_import_yearly": list(rows.values())},
                            index=pd.MultiIndex.from_tuples(list(rows), names=["node", "year"]))

    def get_availability_import_yearly(self, element: Element) -> Attribute:
        """No yearly limit, except: the import-cap sensitivity, and the hydrogen runs
        (no more than the no-hydrogen run imports, so imports never make hydrogen)."""
        years = model_years(element)
        capped = []
        for name, access, use, hydrogen, trade in scenarios(element):
            if trade == "import_cap_20":
                capped.append(Scenario(name, df=self.import_caps(element, access, use)))
            elif hydrogen != "none":
                capped.append(Scenario(name, df=self.data["no_hydrogen_imports"].caps(
                    scenario_name(access, use, "none"), years)))
        return element.availability_import_yearly.set_data(
            default_value=np.inf, unit=f"{element.power_unit}*h", scenarios=capped,
            source=cite(self, "No yearly limit. Import-cap sensitivity: at most "
                              f"{self._assumed('import_cap_share'):.0%} of national demand. "
                              "Hydrogen runs: at most the no-hydrogen run's imports.",
                        "electricity_demand", "assumptions", "manual_import_contracts",
                        "sapp_transfer_limits", "manual_planned_interconnectors",
                        "no_hydrogen_imports"),
        )

    def get_availability_export(self, element: Element) -> Attribute:
        """Only the South exports, up to the SAPP line limit."""
        sapp_node = self._nodes.sapp_market_node()
        limit = self.import_limits()[sapp_node]
        return self._hourly(
            element.availability_export, 0.0, element.power_unit, {sapp_node: limit},
            cite(self, f"Exports only at {sapp_node}, up to the {limit:,.0f} MW SAPP line limit.",
                 "sapp_transfer_limits", "manual_nodes"),
        )

    def get_availability_export_yearly(self, element: Element) -> Attribute:
        """No yearly limit: the export price keeps exports to surplus."""
        return element.availability_export_yearly.set_data(
            default_value=np.inf, unit=f"{element.power_unit}*h",
            source=cite(self, "No yearly limit; the hourly line limit and the export price "
                              "apply.", "assumptions"))
