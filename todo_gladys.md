## Setup
- Zen creator 2.1.0 or newer: `pip install --upgrade zen-creator`, check with `pip show zen-creator`.

## Model in short
Details and sources are in `data/raw_data/README.md`.

- **2023 calibration:** the 2023 fleet over 8,760 hours (solved on 1,000 aggregated time steps), no investment, cost-driven dispatch.
- **2030/2040 planning:** the model builds what is cheapest to meet demand in 2030 and 2040 (250 time steps).
- **Nodes:** Namibia in four regions (North, Central, Coast, South), plus four island nodes for off-grid hydrogen. South Africa, Zambia and Zimbabwe are trade only. Angola and Botswana are not modelled.
- **Trade:** SAPP transfer limits (575 MW South Africa, 180 MW Zambia, 428 MW Kariba). Imports from South Africa at the hourly SAPP price; from Zambia and Zimbabwe at NamPower's average import price (€95/MWh).
- **Fuel, O&M, exchange rates:** coal N$2,227/t, HFO about N$306.5/GJ; NIRP 2022 and IRENA O&M; 19.95 N$/EUR (2023).
- **First 2023 run (before losses):** Van Eck 38 GWh (NamPower 44), Anixas 0 GWh (5–6). Imports lean on SAPP rather than the Zambian contracts, because SAPP is cheaper in most months and contract volumes are not modelled.

## NEW (22 Dec 2026)

### Line losses
- Power lines lose 2.3e-4 per km (2.3% per 100 km) based on the NamPower reports. Hydrogen pipelines lose 1.8e-5 per km (compression).
- **Losses are counted once.** Demand is at sales level (what customers are billed), and the lines carry the losses on top. In 2023: demand 3,530 GWh + losses 522 GWh = 4,052 GWh, against 4,055 GWh fed in.
- **Household:** household demand is grossed up for losses, then taken down by ×0.845 (the lines add the losses). Before: 1.149 × 0.845 = 0.97, so 3% too low (39 GWh in 2030, 71 GWh in 2040). Now: 1.184 × 0.845 = 1, so exact.

### Other model changes
- **Exports:** from 2030, exports earn a token €1/MWh, so the model only exports surplus that would otherwise be curtailed; the old 539 GWh cap is gone. 2023 keeps the SAPP price, capped at €95/MWh. In the charts, surplus exports are credited at the 2023 SAPP price.
- **Import cap sensitivity:** 20% of demand, NamPower's 80% self-sufficiency target (was 10%).
- **PV, wind and battery cost year:** their project costs (Sores Gaib PV 2025, Lüderitz wind 2023, Omburu battery 2025) were held flat to 2030, while electrolysers used the IEA's 2030 cost. Now brought to 2030 with the IEA's change: PV x0.702 (€812k → €570k/MW), wind x0.951 (€1.40m → €1.33m/MW), battery x0.766. All 20 runs re-solved.


### The 20 planning runs and why

| Group | Runs | Why |
|---|---|---|
| Demand | constant / universal access × constant / rising use (4) | What access and use per household cost. Universal: 70% in 2030, 100% in 2040. |
| Hydrogen, fixed amount | 10%, 25%, **50%** of electricity demand, each on the grid or on an island (6) | Cost of hydrogen by scale; grid (shared) vs island (own plants). |
| Hydrogen export price | island at €3, 4, 5, 6/kg (4) | How much hydrogen is made at each price. Capped at the 25% output. |
| **Grid hydrogen export** | grid at €4 and €5/kg (2) | Hydrogen vs electricity exports (at SAPP price): which wins. |
| Sensitivity: SAPP rising | lowest and highest demand case (2) | Import prices +2%/yr: more built at home? |
| Sensitivity: **imports ≤ 20%** | lowest and highest demand case (2) | Cost of NamPower's 80% self-sufficiency target. |

All hydrogen runs use universal access with rising use. They may not import more electricity than the no-hydrogen run, nor build new biomass, so neither is used to make hydrogen.

### Main results (20 runs, with PV, wind and battery at 2030 cost)
- **Self-sufficiency 2040:** about 73%; 80–81% with the import cap (2023: 46%, NamPower 42%).
- **Import cap:** +€9m/yr and about 200 MW more wind. The charts show it €5–7m *cheaper*, because they credit the extra surplus exports at the SAPP price.
- **Surplus exports:** 435 GWh (2030), 584 GWh (2040).
- **Universal access:** +€20m/yr (2030), +€95m/yr (2040).
- **25% hydrogen:** +€116–149m/yr (2030), +€139–186m/yr (2040); €2.5–2.9/kg grid, €3.3–3.6/kg island.
- **Hydrogen exports (2030 / 2040):** at €3/kg island 17 / 45 kt; at €4/kg island 35 / 48 kt, grid 36 / 51 kt; from €5/kg close to the cap (~39 / 53 kt).

### Charts (local only: `ZEN_Namibia_reconciled/outputs/scenarios/`)
- `cost_waterfall.png`, `cost_waterfall_2040.png`, `cost_additions.png`: what access and hydrogen add to the yearly cost.
- `hydrogen_budget_lines.png`, `hydrogen_budget_curve.png`: what a hydrogen budget buys, and what it pays for.
- `hydrogen_radar_2040.png`: island, grid and €4/kg export compared on seven criteria.
- `hydrogen_export.png`: hydrogen sold at each export price, island and grid.
- The map and regional charts show line losses.

## Next steps
1. **Costs:** check the NIRP plant O&M against NamPower data, and NamPower's IPP contract prices for solar and wind.
2. **Trade:** find per-contract import prices and volumes (Eskom, ZESCO, ZPC); confirm the SAPP limits. 2023 imports via Zambia (1,808 GWh) exceed what the 180 MW limit allows (1,577 GWh): check wheeling via South Africa or the Caprivi Link. Add Angola and Botswana if they become relevant.
3. **Fuel:** NamPower's actual HFO price, and whether Anixas I burns HFO or VLSFO.
4. **Calibration:** compare calendar-year 2023 generation and trade with observed values; label fiscal-year figures as proxies.
5. **NEW** Growth limits: cap how fast solar, wind and electrolysers can be built each year (`max_diffusion_rate`).
6. **NEW** Low-cost electrolyser sensitivity (electrolysers are 40–45% of the hydrogen budget).
7. **NEW** Flexible domestic hydrogen demand (hydrogen made in cheap hours, as in the export runs).
8. **NEW (review)** Hydrogen pipelines are priced as a 48-inch EU backbone (€382/MW/km) but carry ~120 MW; use a small-pipeline cost.
9. **NEW (review)** New households reach 2,751 kWh/yr in 5 years; new rural connections typically use 500–1,200 kWh.
10. **NEW (review)** "25% hydrogen" is 25% of demand incl. losses (29% of the demand the model meets): fix the label or the formula.
11. **NEW (review)** Time zones: PV and wind are UTC, SAPP prices local (UTC+2); check the demand profile.
12. **NEW (review)** Import contract end dates are ignored: ZPC (80 MW) should end in 2030.
13. **NEW (review)** Line losses are per km over node distances, longer than the real lines (Auas–Gerus 687 vs 287 km).
14. **NEW (review)** South wind is capped at 70% output (profile squeezed to a P50 from a cancelled project).
15. **NEW (review)** IEA table: EU onshore wind 2050 is $780/kW, likely a typo (others ~$1,400); makes 2040 wind ~5% too cheap.
16. **NEW (review)** Smaller: Angola link 300 MW firm without a contract; electrolyser stack replacement not in O&M; constant-use runs' 2025 base uses rising use; hydro season from local rainfall.
