"""Shared attribute setters of the imported fuels (coal, HFO, wood chips)."""
from __future__ import annotations

from typing import ClassVar

from zen_creator import Attribute, Carrier

from zen_namibia.datasets.dataset_collections.fuel_prices import FuelPrices


class ImportedFuel(Carrier):
    """A fuel bought at a fixed price without a volume limit."""

    name: str = "imported_fuel"
    # Empty so the fuels are written to set_carriers/<name>.
    subpath: ClassVar[str] = ""

    def _set_availability_import(self) -> Attribute:
        return FuelPrices(self.source_path).get_availability_import(self)

    def _set_price_import(self) -> Attribute:
        return FuelPrices(self.source_path).get_price_import(self)
