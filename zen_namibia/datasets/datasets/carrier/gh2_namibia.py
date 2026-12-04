from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class GH2NamibiaPipeline(Dataset[pd.DataFrame]):
    """Namibia's green hydrogen project pipeline: output, first year and node.
    Only projects marked ``in_hydrogen_scenarios`` (Zhero and HopHydro, at the
    coast) add hydrogen demand; Hyphen and HyIron have their own files."""

    name = "gh2_namibia_pipeline"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="Namibia Green Industries Reference Pipeline",
            author=["GH2 Namibia"],
            publication=(
                "Namibia Green Industries Reference Pipeline, November 2026; hydrogen "
                "converted from ammonia (17.6% by mass); HopHydro from Elof Hansson Clean "
                "Tech (430,000 t/yr ammonia)"
            ),
            publication_year=2026,
            url=("https://gh2namibia.com/wp-content/uploads/2026/11/"
                 "Namibia-Green-Industries-reference-pipeline_November-2026.pdf"),
        )

    def _set_path(self) -> Path:
        return self.source_path / "02-carrier" / "gh2_namibia" / "project_pipeline.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        required = {"project", "hydrogen_kt_per_year", "first_year", "node",
                    "in_hydrogen_scenarios"}
        missing = required.difference(data.columns)
        if missing:
            raise ValueError("project_pipeline.csv is missing columns: " + ", ".join(sorted(missing)))
        if not set(data["in_hydrogen_scenarios"]).issubset({"yes", "no"}):
            raise ValueError("project_pipeline.csv in_hydrogen_scenarios must be yes or no")
        modelled = data.loc[data["in_hydrogen_scenarios"] == "yes"]
        if modelled[["hydrogen_kt_per_year", "first_year", "node"]].isna().any().any():
            raise ValueError("project_pipeline.csv: modelled projects need hydrogen, first year and node")
        return data.set_index("project")

    def modelled(self) -> pd.DataFrame:
        """Node, tonnes per year and first year of the modelled projects."""
        rows = self.data.loc[self.data["in_hydrogen_scenarios"] == "yes"]
        return pd.DataFrame({
            "node": rows["node"],
            "tonnes": rows["hydrogen_kt_per_year"].astype(float) * 1000.0,
            "first_year": rows["first_year"].astype(int),
        })
