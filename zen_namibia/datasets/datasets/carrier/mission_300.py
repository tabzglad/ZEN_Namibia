from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class NationalEnergyCompact(ItemValues, Dataset[pd.DataFrame]):
    """Namibia's electricity access rate and access targets (Mission 300 compact)."""

    name = "national_energy_compact"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Namibia National Energy Compact (Mission 300)",
            author=["Ministry of Mines and Energy, Namibia"],
            publication=("Mission 300 Africa Energy Summit, Dar es Salaam "
                         "(World Bank and African Development Bank)"),
            publication_year=2025,
            url=("https://thedocs.worldbank.org/en/doc/8b7f99a2b9e318450063dc9d1009c669-"
                 "0010012025/original/Namibia-National-Energy-Compact-Mission-300.pdf"),
            note=("2030 target confirmed by New Era (16 June 2025); 2040 deadline by The Brief "
                  "(21 January 2025)"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "mission_300" / "national_energy_compact.csv"

    def _set_data(self) -> pd.DataFrame:
        return read_item_table(self.path)

    def access_rate(self) -> float:
        """Share of the population with electricity access in 2023."""
        return self.value("access_rate_2023")

    def grid_access_rate(self) -> float:
        """Share of households with a grid connection in 2023 (the rest of the
        access rate is off-grid)."""
        return self.value("grid_access_rate_2023")

    def access_target_2030(self) -> float:
        """Share of the population with electricity access targeted for 2030."""
        return self.value("access_target_2030")

    def universal_access_year(self) -> int:
        return int(self.value("universal_access_year"))
