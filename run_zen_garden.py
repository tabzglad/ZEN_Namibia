"""Solve a built dataset: python run_zen_garden.py [planning|calibration]

planning (default): 2030 and 2040 with all scenarios; calibration: 2023 only.
"""
import os
import sys
from pathlib import Path

import yaml
from zen_garden import run

from global_vars import PROJECT_DIR, case_from_argv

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


def run_zen_garden(case: dict[str, Path]):
    NODEFILE_DIR.mkdir(exist_ok=True)
    config_path = PROJECT_DIR / f"config_{case['dataset'].name}.yaml"
    config_path.write_text(yaml.safe_dump(solver_config(case), sort_keys=False),
                           encoding="utf-8")
    run(config=config_path)


if __name__ == "__main__":
    run_zen_garden(case_from_argv(sys.argv))
