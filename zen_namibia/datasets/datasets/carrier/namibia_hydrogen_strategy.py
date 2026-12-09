from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class NamibiaHydrogenStrategy(ItemValues, Dataset[pd.DataFrame]):
    """Hydrogen production targets of Namibia's green hydrogen strategy (Mt/yr)."""

    name = "namibia_hydrogen_strategy"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Namibia Green Hydrogen and Derivatives Strategy",
            author=["Government of the Republic of Namibia", "Namibia Green Hydrogen Council"],
            publication="Namibia Green Hydrogen and Derivatives Strategy, November 2022",
            publication_year=2022,
            url="https://gh2.org/countries/namibia",
        )

    def _set_path(self) -> Path:
        return (self.source_path / "02-carrier" / "namibia_hydrogen_strategy"
                / "production_targets.csv")

    def _set_data(self) -> pd.DataFrame:
        return read_item_table(self.path)

    def target_mt(self, item: str) -> float:
        return self.value(item)
