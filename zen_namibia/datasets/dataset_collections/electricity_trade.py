from __future__ import annotations

from math import inf
from pathlib import Path

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element

from zen_namibia.datasets.dataset_collections._sources import cite
from zen_namibia.datasets.dataset_collections.monetary_conversion import MonetaryConversion
from zen_namibia.datasets.datasets.carrier.nampower import NamPowerPrices, NamPowerTrade
from zen_namibia.datasets.datasets.carrier.nampower_import_contracts import (
    NamPowerImportContracts,
)
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR
from zen_namibia.datasets.datasets.carrier.sapp import TOU_COLUMNS, SAPPMarketPrices
from zen_namibia.datasets.datasets.energy_system.manual_nodes import ManualNodes
from zen_namibia.utils import DATA_YEAR


class ElectricityTrade(DatasetCollection):
    """Imports and exports at the neighbouring nodes: South Africa trades at the
    hourly SAPP time-of-use price and is the only exporter; Zambia and Zimbabwe
    import at NamPower's average import price, capped at the contract sizes."""

    name = "electricity_trade"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset | DatasetCollection]:
        return {
            "sapp_market_prices": SAPPMarketPrices(self.source_path),
            "nampower_prices": NamPowerPrices(self.source_path),
            "nampower_trade": NamPowerTrade(self.source_path),
            "nampower_import_contracts": NamPowerImportContracts(self.source_path),
            "manual_nodes": ManualNodes(self.source_path),
            "monetary_conversion": MonetaryConversion(self.source_path),
        }

    @property
    def _nodes(self) -> ManualNodes:
        return self.data["manual_nodes"]

    def contract_price(self) -> float:
        """NamPower's average import price (EUR/MWh), for the ZESCO and ZPC contracts."""
        nad = self.data["nampower_prices"].value("electricity_import_price")
        return self.data["monetary_conversion"].nad_to_euro(nad)

    def sapp_price(self, year: int) -> np.ndarray:
        """Hourly SAPP time-of-use price in euros, at each month's ECB rate."""
        sapp = self.data["sapp_market_prices"]
        usd_per_eur = self.data["monetary_conversion"].monthly_usd_per_eur(year)
        monthly = {period: sapp.monthly_usd_per_mwh(year, period) / usd_per_eur
                   for period in TOU_COLUMNS}
        return sapp.hourly_from_monthly(year, monthly)

    def _hourly(self, attr: Attribute, default: float, unit: str,
                by_node: dict[str, np.ndarray | float], source) -> Attribute:
        df = pd.DataFrame(
            {node: np.ones(STEPS_PER_YEAR) * values for node, values in by_node.items()},
            index=pd.RangeIndex(STEPS_PER_YEAR, name="time"),
        )
        return attr.set_data(default_value=default, unit=unit, df=df, source=source)

    def get_price_import(self, element: Element) -> Attribute:
        sapp_node = self._nodes.sapp_market_node()
        return self._hourly(
            element.price_import, self.contract_price(), f"Euro/({element.power_unit}*h)",
            {sapp_node: self.sapp_price(DATA_YEAR)},
            cite(self, f"{sapp_node}: SAPP day-ahead monthly price of each hour's time-of-use "
                       "period (Eskom Megaflex hours), at the ECB monthly USD/EUR rate. Contract "
                       "nodes (ZESCO, ZPC): NamPower's average import price (contract prices "
                       "unpublished), at the 2023 Bank of Namibia N$/EUR rate.",
                 "sapp_market_prices", "nampower_prices", "manual_nodes", "monetary_conversion"),
        )

    def get_price_export(self, element: Element) -> Attribute:
        """Hourly SAPP price, capped at the contract import price so contract
        imports cannot be resold into SAPP."""
        sapp_node = self._nodes.sapp_market_node()
        export = np.minimum(self.sapp_price(DATA_YEAR), self.contract_price())
        return self._hourly(
            element.price_export, 0.0, f"Euro/({element.power_unit}*h)", {sapp_node: export},
            cite(self, f"Exports at {sapp_node}: hourly SAPP price, capped at NamPower's "
                       "average import price so contract imports are not resold.",
                 "sapp_market_prices", "nampower_prices", "manual_nodes", "monetary_conversion"),
        )

    def get_availability_import(self, element: Element) -> Attribute:
        """None at Namibian nodes; contract nodes capped at the contract size."""
        domestic = self._nodes.namibian_nodes()
        caps = self.data["nampower_import_contracts"].import_caps_mw().to_dict()
        if set(domestic) & set(caps):
            raise ValueError("import_contracts.csv caps a Namibian node")
        return self._hourly(
            element.availability_import, inf, element.power_unit,
            {**{node: 0.0 for node in domestic}, **caps},
            cite(self, "No imports at the Namibian nodes (incl. the hydrogen sites); contract nodes "
                       "capped at the contract size (ZESCO 180 MW, ZPC 80 MW); South Africa "
                       "limited only by the interconnector.",
                 "nampower_import_contracts", "manual_nodes"),
        )

    def get_availability_export(self, element: Element) -> Attribute:
        """Only the SAPP node exports (NamPower's exports are SAPP sales); this
        also stops buying and reselling at a contract node."""
        sapp_node = self._nodes.sapp_market_node()
        no_export = self._nodes.nodes().drop(sapp_node)
        return self._hourly(
            element.availability_export, inf, element.power_unit,
            {node: 0.0 for node in no_export},
            cite(self, f"Exports only at {sapp_node} (NamPower's exports are SAPP market sales).",
                 "manual_nodes"),
        )

    def get_availability_export_yearly(self, element: Element) -> Attribute:
        return self.data["nampower_trade"].get_availability_export_yearly(
            element, self._nodes.sapp_market_node())
