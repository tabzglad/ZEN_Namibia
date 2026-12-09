from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from zen_creator import Attribute, Dataset, DatasetCollection, Element
from zen_creator.utils.attribute import SourceInformation
from zen_creator.utils.scenario import Scenario

from zen_namibia.datasets.datasets.carrier.nampower import NamPowerDemand
from zen_namibia.datasets.datasets.carrier.nirp import NIRPDemandGrowth
from zen_namibia.datasets.datasets.carrier.pypsa import STEPS_PER_YEAR, PyPSA
from zen_namibia.datasets.dataset_collections.electricity_access import ElectricityAccess
from zen_namibia.datasets.dataset_collections.regional_demand_shares import RegionalDemandShares
from zen_namibia.scenarios import ACCESS_NAMES, scenarios
from zen_namibia.utils import DATA_YEAR, model_years


class ElectricityDemand(DatasetCollection):
    """Hourly demand: the PyPSA shape scaled to NamPower's annual energy and
    peak. Later years scale it by non-household demand (NamPower, then NIRP
    growth) plus the access scenario's household demand (ElectricityAccess)."""

    name = "electricity_demand"

    def __init__(self, source_path: Path | str):
        super().__init__(source_path=source_path)

    def _get_data(self) -> dict[str, Dataset[Any] | DatasetCollection]:
        return {
            "nampower_demand": NamPowerDemand(self.source_path),
            "pypsa": PyPSA(self.source_path),
            "nirp_growth": NIRPDemandGrowth(self.source_path),
            "regional_shares": RegionalDemandShares(self.source_path),
            "electricity_access": ElectricityAccess(self.source_path),
        }

    def energy_gwh(self, year: int, access: str = "const") -> float:
        """Annual demand (GWh) = non-household + household demand. Non-household:
        NamPower's reported energy minus constant-access household demand, then NIRP
        growth after the last reported year. Household: ElectricityAccess."""
        reported = self.data["nampower_demand"].data.set_index("year")[
            "energy_consumption_gwh"
        ]
        if year < reported.index.min():
            raise ValueError(f"No demand data or projection before {reported.index.min()}")
        households = self.data["electricity_access"].household_gwh
        last = min(year, int(reported.index.max()))
        rate = self.data["nirp_growth"].annual_growth_rate()
        other = (float(reported[last]) - households(last, "const")) * (1.0 + rate) ** (year - last)
        return other + households(year, access)

    def yearly_variation(self, element: Element, access: str = "const") -> pd.DataFrame:
        """Demand of each model year relative to the data year, for an access scenario."""
        years = model_years(element)
        base = self.energy_gwh(DATA_YEAR)
        factors = [self.energy_gwh(year, access) / base for year in years]
        return pd.DataFrame(
            {node: factors for node in self.data["regional_shares"].shares().index},
            index=pd.Index(years, name="year"),
        )

    def _profile_for_year(self, year: int) -> pd.Series:
        """PyPSA profile scaled to NamPower's energy and peak (flat in other years)."""
        row = self.data["nampower_demand"].demand_in(year)
        average_demand_mw = float(row["demand_mw"])
        energy_consumption_gwh = float(row["energy_consumption_gwh"])
        peak_demand_mw = float(row["peak_demand_mw"])

        pypsa = self.data["pypsa"]
        if year != pypsa.profile_year:
            return pd.Series(np.full(STEPS_PER_YEAR, average_demand_mw),
                             index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))

        demand = pypsa.data["demand_mw"].astype(float).copy()
        # The last two hours are zero: interpolate across the year boundary.
        if demand.iloc[-2:].eq(0).all():
            last_valid, first = demand.iloc[-3], demand.iloc[0]
            demand.iloc[-2] = last_valid + (first - last_valid) / 3
            demand.iloc[-1] = last_valid + 2 * (first - last_valid) / 3
        source_mean = float(demand.mean())
        source_peak = float(demand.max())
        target_mean = energy_consumption_gwh * 1000 / STEPS_PER_YEAR
        if source_peak <= source_mean:
            raise ValueError(f"{year} demand peak must exceed its mean")
        spread_scale = (peak_demand_mw - target_mean) / (source_peak - source_mean)
        demand = (demand - source_mean) * spread_scale + target_mean
        if (demand < 0).any():
            raise ValueError(f"Calibrated {year} demand has negative values")
        return pd.Series(demand.to_numpy(), index=pd.RangeIndex(STEPS_PER_YEAR, name="time"))

    def regional_profiles(self, year: int) -> pd.DataFrame:
        """National profile split over the Namibian nodes by demand share (same
        shape everywhere: no regional load shapes are published)."""
        national = self._profile_for_year(year)
        shares = self.data["regional_shares"].shares()
        return pd.DataFrame({node: national.to_numpy() * share for node, share in shares.items()},
                            index=national.index)

    def get_demand(self, element: Element) -> Attribute:
        """Hourly demand per node in the data year, with yearly and access scaling."""
        profile_year = self.data["pypsa"].profile_year
        rate = self.data["nirp_growth"].annual_growth_rate()
        access_data = self.data["electricity_access"]
        access_scenarios = [
            Scenario(name, yearly_variations_df=self.yearly_variation(element, access))
            for name, access, _ in scenarios(element) if access != "const"
        ]
        return element.demand.set_data(
            default_value=0.0,
            unit=element.power_unit,
            df=self.regional_profiles(DATA_YEAR),
            yearly_variations_df=self.yearly_variation(element),
            scenarios=access_scenarios,
            source=SourceInformation(
                description=(
                    f"Hourly demand in {DATA_YEAR}: PyPSA shape calibrated to NamPower's "
                    f"annual energy and peak ({profile_year}). Later years: non-household "
                    f"demand (NamPower reported energy minus household demand) grows with the "
                    f"NIRP 2022 rate of {rate:.1%}/yr after the last reported year; household "
                    "demand follows the access scenario. " + access_data.describe_households()
                    + " Node shares of annual use, from ECB 2022 distributor sales plus the "
                    "largest mines ("
                    + ", ".join(f"{n} {v:.1%}" for n, v in
                                self.data["regional_shares"].shares().items()) + "). "
                    "constant_access: " + access_data.describe("const")
                    + ". Access scenarios: " + "; ".join(
                        f"{ACCESS_NAMES[a]}: " + access_data.describe(a)
                        for a in ("80", "90", "100"))
                    + " (Mission 300 national energy compact)."
                ),
                metadata=self.metadata,
            ),
        )
