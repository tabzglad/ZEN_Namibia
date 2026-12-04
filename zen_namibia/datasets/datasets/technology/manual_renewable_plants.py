from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData

PLANT_COLUMNS = [
    "technology",
    "plant",
    "capacity_mw",
    "capacity_factor_2023_percent",
    "profile_file",
    "node",
]


class ManualRenewablePlants(Dataset[pd.DataFrame]):
    """Namibia's 2023 wind and solar plants: capacity, node (from coordinates
    and region) and Renewables.ninja profile, from which the capacity factors
    are calculated."""

    name = "manual_renewable_plants"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Namibia wind and solar plants in operation in 2023",
            author=["ZEN Namibia"],
            publication="ZEN Namibia",
            publication_year=2026,
            note=(
                "2023 operating-plant roster compiled from the project list; "
                "profile files are from Renewables.ninja"
            ),
        )

    def _set_path(self) -> Path:
        return (
            self.source_path / "03-technology" / "manual_renewable_plants"
            / "renewable_plants.csv"
        )

    def _set_data(self) -> pd.DataFrame:
        raw = pd.read_csv(self.path)
        missing = set(PLANT_COLUMNS).difference(raw.columns)
        if missing:
            raise ValueError(
                f"renewable_plants.csv is missing columns: {', '.join(sorted(missing))}"
            )
        data = raw[PLANT_COLUMNS].copy()
        if "project_category" in raw.columns:
            data["project_category"] = raw["project_category"].fillna("")
        for column in ("capacity_mw", "capacity_factor_2023_percent"):
            data[column] = pd.to_numeric(data[column], errors="raise")
        if data[PLANT_COLUMNS].isna().any().any() or data["plant"].duplicated().any():
            raise ValueError("renewable_plants.csv has blank values or duplicate plants")
        if ((data["capacity_mw"] < 0).any()
                or not data["capacity_factor_2023_percent"].between(0, 100).all()):
            raise ValueError("renewable_plants.csv needs capacities >= 0 and capacity factors "
                             "in 0-100%")
        if not set(data["technology"]).issubset({"wind", "solar"}):
            raise ValueError("technology must be wind or solar")
        return data

    def plants(self, technology: str) -> pd.DataFrame:
        """Plants of ``wind`` or ``solar``."""
        return self.data.loc[self.data.technology == technology]
