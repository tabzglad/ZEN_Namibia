from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, Element, MetaData
from zen_creator.datasets.datasets.metadata import AssumptionInformation

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class ZENNamibiaAssumptions(ItemValues, Dataset[pd.DataFrame]):
    """ZEN Namibia's own modelling assumptions, each with its reason
    (05-assumptions/zen_namibia_assumptions.csv)."""

    name = "zen_namibia_assumptions"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="ZEN Namibia modelling assumptions",
            author=["ZEN Namibia"],
            publication="ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv",
            publication_year=2026,
        )

    def _set_path(self) -> Path:
        return self.source_path / "05-assumptions" / "zen_namibia_assumptions.csv"

    def _set_data(self) -> pd.DataFrame:
        return read_item_table(self.path, note_column="description")

    def assumption(self, *items: str, description: str | None = None) -> AssumptionInformation:
        """Source entry describing one or more assumptions."""
        rows = [
            f"{item} = {self.data.loc[item, 'value']:g} {self.data.loc[item, 'unit']}: "
            f"{self.data.loc[item, 'description']}"
            for item in items
        ]
        text = "; ".join(rows)
        return AssumptionInformation(
            description=f"{description} ({text})" if description else f"Assumption: {text}",
            metadata=self.metadata,
        )

    def get_attribute(
        self, element: Element, attribute: str, item: str, unit: str | None = None
    ) -> Attribute:
        """Attribute set to one assumed value."""
        return getattr(element, attribute).set_data(
            default_value=self.value(item), unit=unit, source=self.assumption(item)
        )

    def get_lifetime(self, element: Element, item: str) -> Attribute:
        return getattr(element, "lifetime").set_data(
            default_value=int(self.value(item)), unit="1", source=self.assumption(item)
        )

    def get_storage_efficiency(self, element: Element, attribute: str, item: str) -> Attribute:
        """Half of the round-trip losses on charging, half on discharging."""
        return getattr(element, attribute).set_data(
            default_value=self.value(item) ** 0.5, unit="1",
            source=self.assumption(item, description="Square root of the round-trip efficiency"),
        )
