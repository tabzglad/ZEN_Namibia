"""NamPower annual reports: demand and prices (02-carrier/nampower/)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table

DEMAND_COLUMNS = [
    "year",
    "average_demand_mw",
    "energy_consumption_gwh",
    "peak_demand_mw",
    "sales_namibia_gwh",
]


def nampower_metadata(name: str) -> MetaData:
    """Citation shared by the NamPower datasets."""
    return MetaData(
        name=name,
        title="NamPower annual reports and statistics 2019-2025",
        author=["NamPower"],
        publication="NamPower Integrated Annual Reports",
        publication_year=2025,
        note="compiled in the ZEN Namibia baseline workbook",
    )


class NamPowerPrices(ItemValues, Dataset[pd.DataFrame]):
    """Average electricity import price and the Van Eck coal price (N$)."""

    name = "nampower_prices"

    def _set_metadata(self) -> MetaData:
        return nampower_metadata(self.name)

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "nampower" / "prices.csv"

    def _set_data(self) -> pd.DataFrame:
        data = read_item_table(self.path)
        if (data["value"] <= 0).any():
            raise ValueError("prices.csv has non-positive values")
        return data


class NamPowerDemand(Dataset[pd.DataFrame]):
    """NamPower annual electricity demand 2019-2025."""

    name = "nampower_demand"

    def _set_metadata(self) -> MetaData:
        return nampower_metadata(self.name)

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "nampower" / "demand.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        missing = set(DEMAND_COLUMNS).difference(data.columns)
        if missing:
            raise ValueError(f"demand.csv is missing columns: {', '.join(sorted(missing))}")
        data = data[DEMAND_COLUMNS].copy()
        data["node"] = "NAM"
        data = data.rename(columns={"average_demand_mw": "demand_mw"})
        data["year"] = pd.to_numeric(data["year"], errors="raise").astype(int)
        for column in ["demand_mw", "energy_consumption_gwh", "peak_demand_mw",
                       "sales_namibia_gwh"]:
            data[column] = pd.to_numeric(data[column], errors="raise")
        if data.isna().any().any():
            raise ValueError("demand.csv contains blank values")
        if data.duplicated(["year", "node"]).any():
            raise ValueError("demand.csv has duplicate year,node rows")
        if (data["demand_mw"] < 0).any():
            raise ValueError("demand_mw values must be non-negative")
        return data

    def loss_factor(self, year: int, metered_gwh: float = 0.0) -> float:
        """Energy fed in / sales: grosses sales up for grid losses. ``metered_gwh``
        (large customers, without losses) is left out of both."""
        row = self.demand_in(year)
        return ((float(row["energy_consumption_gwh"]) - metered_gwh)
                / (float(row["sales_namibia_gwh"]) - metered_gwh))

    def demand_in(self, year: int) -> pd.Series:
        """Row of demand.csv for a year."""
        rows = self.data.loc[self.data.year == year]
        if rows.empty:
            raise ValueError(f"No demand data for {year} in demand.csv")
        return rows.iloc[0]
