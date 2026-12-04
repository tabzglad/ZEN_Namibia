"""Scenarios: electricity access x hydrogen setup, each with a readable name.

The base model (no overrides) is constant access with island hydrogen. It is
not run as the unnamed default (run_default_scenario: false in the config);
instead it is run under its own name, like the others.

Access (ElectricityAccess):
    const   2023 access rate kept; demand grows with the NIRP only
    80      70% in 2030 (Mission 300), then 80% in 2040
    100     70% in 2030, universal access in 2040

Hydrogen (HydrogenDemand):
    none        no hydrogen
    island      Hyphen Phase 1 off-grid at its site; Zhero and HopHydro at the coast node
    grid        island, plus a buildable line from Hyphen's site to the grid
    integrated  grid, plus HyIron's green iron demand at the coast
With hydrogen, the projects' planned wind and solar are minimum capacities
(RenewableFleet, planned_projects.csv).

Only the island setup is run, at constant access; the three access levels
without hydrogen give the cost of access. grid and integrated remain available
as setups but are not selected.
"""
from __future__ import annotations

from zen_creator import Element

from zen_namibia.utils import investment_years

DEFAULT = ("const", "island")
SELECTED = (
    ("const", "none"),
    ("80", "none"),
    ("100", "none"),
    ("const", "island"),
)
ACCESS_NAMES = {"const": "constant_access", "80": "access_80pct_by_2040",
                "100": "universal_access_by_2040"}
HYDROGEN_NAMES = {"none": "no_hydrogen", "island": "islanded_hydrogen",
                  "grid": "grid_connected_hydrogen", "integrated": "integrated_hydrogen"}


def scenario_name(access: str, hydrogen: str) -> str:
    """E.g. constant_access_islanded_hydrogen, universal_access_by_2040_no_hydrogen."""
    return f"{ACCESS_NAMES[access]}_{HYDROGEN_NAMES[hydrogen]}"


def scenarios(element: Element, access: str | None = None,
              hydrogen: str | None = None) -> list[tuple[str, str, str]]:
    """(name, access, hydrogen) of the selected scenarios, optionally filtered;
    empty in a calibration run."""
    if not investment_years(element):
        return []
    return [
        (scenario_name(a, h), a, h)
        for a, h in SELECTED
        if (access is None or a == access)
        and (hydrogen is None or h == hydrogen)
    ]
