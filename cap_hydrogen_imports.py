"""Save how much electricity each no-hydrogen run imports, as the import limit
of the hydrogen runs: python cap_hydrogen_imports.py [results folder]

Order: solve the no-hydrogen runs, run this, rebuild the dataset, then solve
the hydrogen runs.
"""
import sys
from pathlib import Path

import pandas as pd
from zen_garden.postprocess.results import Results

RESULTS = Path("outputs_2030_2040/zen_namibia_dataset_2030_2040")
CSV = Path("data/raw_data/05-assumptions/no_hydrogen_imports.csv")


def main(results: Path = RESULTS) -> None:
    r = Results(str(results))
    rows = []
    for scenario in r.scenarios:
        name = scenario.removeprefix("scenario_")
        if not name.endswith("_no_hydrogen"):
            continue
        imports = r.get_total("flow_import", scenario_name=scenario).loc["electricity"]
        for node, by_year in imports[imports.sum(axis=1) > 0].iterrows():
            rows += [{"scenario": name, "node": node, "year": int(year),
                      "imports_mwh": round(float(mwh), 1),
                      "source": f"ZEN Namibia results, {results.as_posix()}"}
                     for year, mwh in by_year.items()]
    pd.DataFrame(rows).to_csv(CSV, index=False)
    print(f"Wrote {len(rows)} rows to {CSV}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTS)
