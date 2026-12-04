from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class HyIronOshivela(ItemValues, Dataset[pd.DataFrame]):
    """HyIron's Oshivela green iron plant near Arandis: annual iron output and first year."""

    name = "hyiron_oshivela"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="HyIron Oshivela green iron project (Arandis, Erongo)",
            author=["HyIron", "New Era", "gasworld"],
            publication=("HyIron, 'Oshivela: Green Iron from Namibia' (ESMAP, December 2025); "
                         "New Era, 'HyIron seals deal with German auto company'; gasworld"),
            publication_year=2025,
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "hyiron" / "oshivela.csv"

    def _set_data(self) -> pd.DataFrame:
        return read_item_table(self.path)

    def iron_tonnes(self) -> float:
        return self.value("iron_output")

    def first_year(self) -> int:
        return int(self.value("first_year"))
