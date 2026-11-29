from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class UNWorldPopulationProspects(Dataset[pd.Series]):
    """Namibia's mid-year population, UN World Population Prospects 2024, medium variant."""

    name = "un_world_population_prospects"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="World Population Prospects 2024",
            author=["United Nations, Department of Economic and Social Affairs, Population Division"],
            publication="United Nations, DESA, Population Division",
            publication_year=2024,
            url="https://population.un.org/wpp/",
            note=("Namibia, total population on 1 July, estimates to 2023 and medium-variant "
                  "projection after; values as republished by statisticstimes.com and "
                  "worldometers.info"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "un_wpp" / "population_namibia_2024.csv"

    def _set_data(self) -> pd.Series:
        data = pd.read_csv(self.path)
        if not {"year", "population"}.issubset(data.columns):
            raise ValueError("population_namibia_2024.csv needs year and population")
        return pd.to_numeric(data.set_index("year")["population"], errors="raise").astype(float)

    def population(self, year: int) -> float:
        if year not in self.data.index:
            raise KeyError(f"No UN WPP population for {year}")
        return float(self.data[year])
