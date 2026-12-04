from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

# planning: 2030 and 2040 with investment and scenarios; calibration: 2023, dispatch only.
CASES = {
    "planning": {
        "config": PROJECT_DIR / "data" / "zen_namibia_config.yaml",
        "dataset": PROJECT_DIR / "zen_namibia_dataset_2030_2040",
        "outputs": PROJECT_DIR / "outputs_2030_2040",
    },
    "calibration": {
        "config": PROJECT_DIR / "data" / "zen_namibia_config_calibration_2023.yaml",
        "dataset": PROJECT_DIR / "zen_namibia_dataset_dispatch_2023",
        "outputs": PROJECT_DIR / "outputs_dispatch_2023",
    },
}
DEFAULT_CASE = "planning"


def case_from_argv(argv: list[str]) -> dict[str, Path]:
    """The case named on the command line (default: planning)."""
    name = argv[1] if len(argv) > 1 else DEFAULT_CASE
    if name not in CASES:
        raise SystemExit(f"Unknown case '{name}'; use one of {', '.join(CASES)}")
    return CASES[name]
