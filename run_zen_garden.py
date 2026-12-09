"""Solve a built dataset: python run_zen_garden.py [planning|calibration] [index ...]

planning (default): 2030 and 2040 with all scenarios; calibration: 2023 only.
Each scenario is solved in its own process; give scenario indices (0-based, in
the order of the dataset's scenarios.yaml) to solve only those.
"""
import os
import subprocess
import sys
from pathlib import Path

import yaml
from zen_garden import run

from global_vars import DEFAULT_CASE, PROJECT_DIR, case_from_argv

NODEFILE_DIR = PROJECT_DIR / "gurobi_nodefiles"


def solver_config(case: dict[str, Path]) -> dict:
    return {
        "analysis": {
            "dataset": str(case["dataset"]),
            "objective": "total_cost",
            "sense": "min",
            "folder_output": str(case["outputs"]),
        },
        "solver": {
            "name": "gurobi",
            # Low memory: sparser presolve, node files to disk above 0.5 GB.
            # One thread locally; on Euler, the cores Slurm allocates.
            "solver_options": {
                "Threads": int(os.environ.get("SLURM_CPUS_PER_TASK", 1)),
                # Barrier without crossover: dual simplex stalls on this degenerate LP.
                "Method": 2,
                "Crossover": 0,
                "PreSparsify": 1,
                "NodefileStart": 0.5,
                "NodefileDir": str(NODEFILE_DIR),
            },
            "save_duals": False,
            "save_reduced_costs": False,
            "use_scaling": True,
        },
    }


def write_config(case: dict[str, Path]) -> Path:
    NODEFILE_DIR.mkdir(exist_ok=True)
    config_path = PROJECT_DIR / f"config_{case['dataset'].name}.yaml"
    config_path.write_text(yaml.safe_dump(solver_config(case), sort_keys=False),
                           encoding="utf-8")
    return config_path


def scenario_count(case: dict[str, Path]) -> int:
    path = case["dataset"] / "scenarios.yaml"
    return len(yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.exists() else 0


def run_zen_garden(case: dict[str, Path], job_index: list[int] | None = None):
    run(config=write_config(case), job_index=job_index)


def run_each_scenario(case_name: str, case: dict[str, Path]):
    """Solve each scenario in its own process, so memory is freed between them
    (all scenarios in one process do not fit in 16 GB)."""
    count = scenario_count(case)
    if count <= 1:
        run_zen_garden(case)
        return
    for index in range(count):
        subprocess.run([sys.executable, __file__, case_name, str(index)], check=True)


if __name__ == "__main__":
    case = case_from_argv(sys.argv)
    if len(sys.argv) > 2:  # scenario indices, in scenarios.yaml order
        run_zen_garden(case, [int(i) for i in sys.argv[2:]])
    else:
        run_each_scenario(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CASE, case)
