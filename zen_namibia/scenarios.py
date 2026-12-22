"""The model runs. Each run combines a demand case, a hydrogen setup and, for
some, a sensitivity, and gets a readable name.

Demand (four cases, no hydrogen):
    access  const   today's share of households with electricity (59.5%)
            100     70% in 2030, everyone in 2040
    use     const   each household uses as much as today
            rising  each household uses more every year

Hydrogen (universal access, rising use). Hydrogen demand is 10%, 25% or 50% of
the year's electricity demand, delivered at the coast:
    grid         made with power from the national grid
    island       made by a separate system of new wind, solar and batteries,
                 not linked to the grid
    export       island, sold abroad at a fixed price (EUR/kg); the model
                 decides how much to make
    grid export  as export, but from the grid; electricity exports also earn
                 the SAPP price, so the model picks the better export
Hydrogen runs may not import more electricity than the no-hydrogen run, and
may not build new biomass, so neither is used to make hydrogen.

Sensitivities (no hydrogen, on the lowest and highest demand case):
    sapp_rising    SAPP import prices rise every year
    import_cap_20  imports at most 20% of demand (80% self-sufficiency)
    baynes_5pct    Baynes hydro financed at 5% instead of 8%
"""
from __future__ import annotations

from zen_creator import Element

from zen_namibia.utils import investment_years

# Base data: universal access, rising use, no hydrogen (not a run of its own).
# Each run below is (access, use, hydrogen setup).
DEFAULT = ("100", "rising", "none")
SELECTED = (
    ("const", "const", "none"),
    ("const", "rising", "none"),
    ("100", "const", "none"),
    ("100", "rising", "none"),
    ("100", "rising", "island_10"),
    ("100", "rising", "grid_10"),
    ("100", "rising", "island_25"),
    ("100", "rising", "grid_25"),
    ("100", "rising", "island_50"),
    ("100", "rising", "grid_50"),
    ("100", "rising", "export_3"),
    ("100", "rising", "export_4"),
    ("100", "rising", "export_5"),
    ("100", "rising", "export_6"),
    ("100", "rising", "grid_export_4"),
    ("100", "rising", "grid_export_5"),
)
# Sensitivity runs: (access, use, sensitivity), all without hydrogen.
SENSITIVITIES = tuple((a, u, t) for t in ("sapp_rising", "import_cap_20", "baynes_5pct")
                      for a, u in (("const", "const"), ("100", "rising")))
TRADE_NAMES = {"base": "", "sapp_rising": "_sapp_price_rising",
               "import_cap_20": "_imports_max_20pct", "baynes_5pct": "_baynes_discount_5pct"}
ACCESS_NAMES = {"const": "constant_access_rate",
                "80": "access_80pct_by_2040", "90": "access_90pct_by_2040",
                "100": "universal_access_2040"}
USE_NAMES = {"const": "constant_use", "rising": "rising_use"}
# Hydrogen demand as a share of the year's electricity demand (energy content).
HYDROGEN_SHARE = {"island_10": 0.10, "grid_10": 0.10, "island_25": 0.25, "grid_25": 0.25,
                  "island_50": 0.50, "grid_50": 0.50}
HYDROGEN_NAMES = {"none": "no_hydrogen",
                  "island_10": "hydrogen_10pct_island", "grid_10": "hydrogen_10pct_grid",
                  "island_25": "hydrogen_25pct_island", "grid_25": "hydrogen_25pct_grid",
                  "island_50": "hydrogen_50pct_island", "grid_50": "hydrogen_50pct_grid",
                  "export_3": "hydrogen_export_3eur", "export_4": "hydrogen_export_4eur",
                  "export_5": "hydrogen_export_5eur", "export_6": "hydrogen_export_6eur",
                  "grid_export_4": "hydrogen_export_4eur_grid",
                  "grid_export_5": "hydrogen_export_5eur_grid"}
# Hydrogen export price (EUR/kg). Exports are capped at EXPORT_CAP's output.
HYDROGEN_EXPORT_PRICE = {"export_3": 3.0, "export_4": 4.0, "export_5": 5.0, "export_6": 6.0,
                         "grid_export_4": 4.0, "grid_export_5": 5.0}
EXPORT_CAP = "island_25"
# Setups that make hydrogen with grid power (the others use the island system).
GRID_CONNECTED = ("grid_10", "grid_25", "grid_50", "grid_export_4", "grid_export_5")
# Grid export runs: electricity exports also earn the SAPP price.
GRID_EXPORT = tuple(h for h in GRID_CONNECTED if h in HYDROGEN_EXPORT_PRICE)


def scenario_name(access: str, use: str, hydrogen: str, trade: str = "base") -> str:
    """E.g. universal_access_2040_rising_use_hydrogen_25pct_grid."""
    return (f"{ACCESS_NAMES[access]}_{USE_NAMES[use]}_{HYDROGEN_NAMES[hydrogen]}"
            f"{TRADE_NAMES[trade]}")


def scenarios(element: Element) -> list[tuple[str, str, str, str, str]]:
    """(name, access, use, hydrogen, trade) of the selected scenarios and the
    sensitivities; empty in a calibration run."""
    if not investment_years(element):
        return []
    runs = [(a, u, h, "base") for a, u, h in SELECTED]
    runs += [(a, u, "none", t) for a, u, t in SENSITIVITIES]
    return [(scenario_name(*run), *run) for run in runs]
