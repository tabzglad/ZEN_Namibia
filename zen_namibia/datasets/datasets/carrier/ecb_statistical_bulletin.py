from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class ECBDistributionSales(Dataset[pd.DataFrame]):
    """End-user electricity sales of each distribution licensee in 2022 (GWh),
    with the model node of its supply area."""

    name = "ecb_distribution_sales"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Electricity Supply Industry Statistical Bulletin 2022",
            author=["Electricity Control Board"],
            publication="Electricity Control Board, Namibia",
            publication_year=2024,
            url="https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf",
            note=("Appendix Tables 6-8, pp. 42-43: domestic, commercial and large power user "
                  "sales per licensee; rows matched to licensees with Tables 3-5 and 9-11"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "ecb" / "distribution_sales_2022.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path, keep_default_na=False)
        if not {"licensee", "node", "sales_gwh"}.issubset(data.columns):
            raise ValueError("distribution_sales_2022.csv needs licensee, node and sales_gwh")
        data["sales_gwh"] = pd.to_numeric(data["sales_gwh"], errors="raise")
        return data.set_index("licensee")


class ECBDomesticConsumption(Dataset[pd.DataFrame]):
    """Electricity sold to households (domestic customers) and their number,
    2011-2022."""

    name = "ecb_domestic_consumption"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Electricity Supply Industry Statistical Bulletin 2022",
            author=["Electricity Control Board"],
            publication="Electricity Control Board, Namibia",
            publication_year=2024,
            url="https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf",
            note="Table 6 (domestic consumption) and Table 3 (domestic customers)",
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "ecb" / "domestic_consumption.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        if not {"year", "domestic_consumption_mwh", "domestic_customers"}.issubset(data.columns):
            raise ValueError("domestic_consumption.csv needs year, domestic_consumption_mwh "
                             "and domestic_customers")
        return data.set_index("year")

    def latest_year(self) -> int:
        return int(self.data.index.max())

    def consumption_gwh(self, year: int) -> float:
        return float(self.data.loc[year, "domestic_consumption_mwh"]) / 1e3
