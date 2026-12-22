from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class NSACensus(Dataset[pd.DataFrame]):
    """Population, households and main source of lighting by region (2023 census)."""

    name = "nsa_census"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Namibia 2023 Population and Housing Census Main Report",
            author=["Namibia Statistics Agency"],
            publication="Namibia Statistics Agency, Windhoek",
            publication_year=2024,
            url=("https://census.nsanamibia.com/wp-content/uploads/2024/10/"
                 "2023-Population-and-Housing-Census-Main-Report-28-Oct-2024.pdf"),
            note=("Table 2.1 (population 2011 and 2023), Table 7.8 (households and main "
                  "source of lighting: electricity from mains, solar energy); node: the "
                  "region's model node (nodes.csv)"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "nsa_census" / "households_by_region.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path, index_col="region")
        if abs(data["households_2023"].sum() - 756339) > 0:
            raise ValueError("households_by_region.csv does not add up to 756,339 households")
        return data

    def without_access(self) -> pd.Series:
        """Households without electricity (neither mains nor solar) in 2023."""
        d = self.data
        return d["households_2023"] * (1 - (d["mains_electricity_pct"] + d["solar_pct"]) / 100)

    def growth_shares(self) -> pd.Series:
        """Share of the 2011-2023 population growth in each region."""
        growth = self.data["population_2023"] - self.data["population_2011"]
        return growth / growth.sum()
