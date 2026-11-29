"""Scenarios of ZEN Namibia: electricity access levels.

Every level is a ZEN-garden scenario named ``access_<a>``. The default
scenario (constant access) is the model without scenario overrides and is not
listed, since zen-creator only registers scenarios that change something.

Access (electricity demand, see ElectricityAccess):
    const   access rate stays at its 2023 level (demand grows with NIRP only)
    80, 90  access rises linearly to 80% / 90% in 2040
    100     universal access in 2040 (Mission 300 national energy compact)

The scenario values themselves are data (assumptions and sources in
data/raw_data); this module only defines the names.
"""
from __future__ import annotations

ACCESS = ("const", "80", "90", "100")
DEFAULT = "const"


def scenario_name(access: str) -> str:
    return f"access_{access}"


def scenarios() -> list[tuple[str, str]]:
    """(name, access level) of every non-default scenario."""
    return [(scenario_name(a), a) for a in ACCESS if a != DEFAULT]
