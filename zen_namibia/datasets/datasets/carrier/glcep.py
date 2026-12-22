from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

from zen_namibia.datasets.datasets._item_table import ItemValues, read_item_table


class ElectrificationPlan(ItemValues, Dataset[pd.DataFrame]):
    """Cost of universal electricity access (Geospatial Least-Cost Electrification Plan)."""

    name = "glcep"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Geospatial Least-Cost Electrification Plan: cost of universal access",
            author=["Ministry of Mines and Energy, Namibia"],
            publication="The Brief, 14 April 2025",
            publication_year=2025,
            url="https://thebrief.com.na/2025/04/namibia-electrifies-2634-households-in-two-years/",
            note="Figures of the 2022 plan as reported by The Brief; the plan itself not checked",
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "glcep" / "electrification_cost.csv"

    def _set_data(self) -> pd.DataFrame:
        return read_item_table(self.path)

    def cost_per_connection_nad(self) -> float:
        """Average cost of a new connection (N$; grid and off-grid mix of the plan)."""
        return self.value("universal_access_cost") / self.value("households_to_connect")
