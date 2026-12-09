"""Scenarios: electricity access x hydrogen production, each with a readable name.

The base model (no overrides) is constant access with the low hydrogen target.
It is not run as the unnamed default (run_default_scenario: false in the
config); it is run under its own name, like the others.

Access (ElectricityAccess):
    const   2023 access rate kept; demand grows with the NIRP only
    80, 90  70% in 2030 (Mission 300), then 80% / 90% in 2040
    100     70% in 2030, universal access in 2040

Hydrogen (HydrogenDemand): production targets of Namibia's green hydrogen
strategy (Mt/yr in 2030, 2040), produced off-grid at two hydrogen sites
(NAM_HYPHEN near Luderitz, NAM_WALVIS at Walvis Bay) with no line to the grid;
a free hydrogen link joins them, so the model chooses where to produce. Wind,
solar, batteries, electrolysers and hydrogen storage there are sized freely.
    none      no hydrogen
    low       1 Mt in 2030, 5 Mt in 2040 (strategy, lower end)

The hydrogen sites are independent of the grid, so the hydrogen scenario is
run at constant access only; the four access levels without hydrogen give the
cost of access.
"""
from __future__ import annotations

from zen_creator import Element

from zen_namibia.utils import investment_years

DEFAULT = ("const", "low")
SELECTED = (
    ("const", "none"),
    ("80", "none"),
    ("90", "none"),
    ("100", "none"),
    ("const", "low"),
)
ACCESS_NAMES = {"const": "constant_access", "80": "access_80pct_by_2040",
                "90": "access_90pct_by_2040", "100": "universal_access_by_2040"}
# Strategy target item (namibia_hydrogen_strategy) per model year of each hydrogen setup.
HYDROGEN_TARGETS = {
    "low": {2030: "target_2030_low", 2040: "target_2040_low"},
}
HYDROGEN_NAMES = {"none": "no_hydrogen", "low": "hydrogen_1mt_2030_5mt_2040"}


def scenario_name(access: str, hydrogen: str) -> str:
    """E.g. constant_access_hydrogen_1mt_2030_5mt_2040, universal_access_by_2040_no_hydrogen."""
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
