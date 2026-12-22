from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator import Model

from zen_creator import Attribute, TransportTechnology

from zen_namibia.datasets.dataset_collections.interconnectors import Interconnectors
from zen_namibia.datasets.datasets.assumptions.zen_namibia_assumptions import (
    ZENNamibiaAssumptions,
)


class HydrogenLink(TransportTechnology):
    """Hydrogen pipelines from each region to the port at the coast, at the
    European Hydrogen Backbone cost."""

    name: str = "hydrogen_link"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_reference_carrier(self) -> Attribute:
        return Attribute(name="reference_carrier", default_value=["hydrogen"], element=self)

    def _set_lifetime(self) -> Attribute:
        return Interconnectors(self.source_path).get_lifetime(self)

    def _set_capacity_limit(self) -> Attribute:
        return Interconnectors(self.source_path).get_pipeline_capacity_limit(self)

    def _set_capex_per_distance_transport(self) -> Attribute:
        return Interconnectors(self.source_path).get_capex_per_distance(self)

    def _set_opex_specific_fixed(self) -> Attribute:
        return Interconnectors(self.source_path).get_opex_specific_fixed(self)

    def _set_transport_loss_factor_linear(self) -> Attribute:
        """Energy to compress the hydrogen, counted as a small hydrogen loss."""
        return ZENNamibiaAssumptions(self.source_path).get_attribute(
            self, "transport_loss_factor_linear", "hydrogen_link_loss_per_km", unit="1/km")

    def _set_distance(self) -> Attribute:
        return Interconnectors(self.source_path).get_distance(self)
