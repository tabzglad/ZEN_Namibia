from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Attribute, Dataset, Element, MetaData
from zen_creator.datasets.datasets.metadata import SourceInformation

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table
from zen_namibia.utils import model_years


class IEAFutureOfHydrogen2019(ItemValues, Dataset[pd.DataFrame]):
    """Electrolyser efficiency (LHV; 2030 and long term) and fixed O&M share."""

    name = "iea_future_of_hydrogen_2019"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="The Future of Hydrogen: Seizing today's opportunities",
            author=["IEA"],
            publication="International Energy Agency, Paris",
            publication_year=2019,
            url="https://www.iea.org/reports/the-future-of-hydrogen",
            note="Assumptions annex",
        )

    def _set_path(self) -> Path:
        return self.source_path / "03-technology" / "iea" / "future_of_hydrogen_2019.csv"

    def _set_data(self) -> pd.DataFrame:
        return read_item_table(self.path)

    def efficiency(self, year: int) -> float:
        """Electrolyser efficiency: the 2030 value, then rising in a straight line
        to the long-term value in 2050."""
        start = self.value("electrolyser_efficiency")
        end = self.value("electrolyser_efficiency_long_term")
        return start + (end - start) * min(max(year - 2030, 0), 20) / 20

    def get_conversion_factor(self, element: Element, nodes: list[str]) -> Attribute:
        """Hydrogen out per MWh of electricity, for each model year."""
        base = self.efficiency(2030)
        years = model_years(element)
        unit = f"{element.power_unit}h/{element.power_unit}h"
        variation = pd.DataFrame({n: [self.efficiency(y) / base for y in years] for n in nodes},
                                 index=pd.Index(years, name="year"))
        return element.conversion_factor.set_data(
            default_value=[{"hydrogen": {"default_value": base, "unit": unit}}],
            yearly_variations_df=variation,
            source=SourceInformation(
                description="Electrolyser efficiency (LHV): "
                            + ", ".join(f"{self.efficiency(y):.1%} in {y}" for y in years)
                            + f"; rising to {self.value('electrolyser_efficiency_long_term'):.0%}"
                            " in 2050.",
                metadata=self.metadata,
            ),
        )
