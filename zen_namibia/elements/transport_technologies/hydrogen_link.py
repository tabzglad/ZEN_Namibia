from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator import Model

from zen_creator import Attribute, TransportTechnology

from zen_namibia.datasets.dataset_collections.hydrogen_demand import HydrogenDemand
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)


class HydrogenLink(TransportTechnology):
    """Virtual, free hydrogen link between the off-grid hydrogen sites, so the
    national target can be produced at either site (the model chooses)."""

    name: str = "hydrogen_link"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_reference_carrier(self) -> Attribute:
        return Attribute(name="reference_carrier", default_value=["hydrogen"], element=self)

    def _set_lifetime(self) -> Attribute:
        return ZENNamibiaAssumptions(self.source_path).get_lifetime(self, "hydrogen_link_lifetime")

    def _set_capacity_limit(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_link_capacity_limit(self)

    def _set_opex_specific_variable(self) -> Attribute:
        """Tiny cost against loop flows."""
        return ZENNamibiaAssumptions(self.source_path).get_attribute(
            self, "opex_specific_variable", "hydrogen_link_cost",
            unit=f"Euro/({self.power_unit}*h)")

    def _set_distance(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_link_distance(self)
