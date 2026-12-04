from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from zen_creator import Model

from zen_creator import Attribute, Carrier

from zen_namibia.datasets.dataset_collections.hydrogen_demand import HydrogenDemand


class Hydrogen(Carrier):
    """Green hydrogen (MW, lower heating value): flat demand of the hydrogen
    projects; not importable, so it comes from Namibian electrolysers."""

    name: str = "hydrogen"

    def __init__(self, model: Model, power_unit: str = "MW"):
        super().__init__(model=model, power_unit=power_unit)

    def _set_demand(self) -> Attribute:
        return HydrogenDemand(self.source_path).get_demand(self)
