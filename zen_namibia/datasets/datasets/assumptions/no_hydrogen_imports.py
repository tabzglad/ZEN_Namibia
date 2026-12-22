from __future__ import annotations

from pathlib import Path

import pandas as pd
from zen_creator import Dataset, MetaData


class NoHydrogenImports(Dataset[pd.DataFrame]):
    """How much electricity each no-hydrogen run imports per region and year
    (MWh). Hydrogen runs may not import more, so imports never make hydrogen.
    Written from the results by cap_hydrogen_imports.py."""

    name = "no_hydrogen_imports"

    def _set_metadata(self) -> MetaData:
        return MetaData(
            name=self.name,
            title="ZEN Namibia no-hydrogen imports",
            author=["ZEN Namibia"],
            publication="ZEN Namibia, data/raw_data/05-assumptions/no_hydrogen_imports.csv",
            publication_year=2026,
            note="Model results of the no-hydrogen scenarios (cap_hydrogen_imports.py)",
        )

    def _set_path(self) -> Path:
        return self.source_path / "05-assumptions" / "no_hydrogen_imports.csv"

    def _set_data(self) -> pd.DataFrame:
        data = pd.read_csv(self.path)
        if (data["imports_mwh"] < 0).any():
            raise ValueError("no_hydrogen_imports.csv has negative imports")
        return data

    def caps(self, scenario: str, years: list[int]) -> pd.DataFrame:
        """Imports (MWh) per node and model year of a no-hydrogen scenario."""
        rows = self.data[(self.data["scenario"] == scenario) & self.data["year"].isin(years)]
        if set(rows["year"]) != set(years):
            raise ValueError(f"no_hydrogen_imports.csv lacks {scenario} in {years}: "
                             "run cap_hydrogen_imports.py")
        return (rows.set_index(["node", "year"])[["imports_mwh"]]
                .rename(columns={"imports_mwh": "availability_import_yearly"}))
