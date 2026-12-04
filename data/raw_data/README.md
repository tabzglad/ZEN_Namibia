# Namibia energy model data

Raw data and assumptions of ZEN Namibia.

## Input files

The folders follow ZEN-europe: `<category>/<source>/`. Each source has its own
dataset class in `zen_namibia/datasets/datasets/`; dataset collections combine
them. All own modelling assumptions are in
`05-assumptions/zen_namibia_assumptions.csv`.

| Folder | Files | Content |
| --- | --- | --- |
| `01-energy_system/manual_nodes/` | `nodes.csv` | model nodes: four Namibian regions (North, Central, Coast, South), Hyphen's hydrogen site (`NAM_HYPHEN`, near Lüderitz) and the neighbours; role (domestic, hydrogen export, SAPP market, contract), the node whose wind and solar profiles a node without plants borrows (`profiles_from`), coordinates of a main town |
| | `plant_locations.csv` | node of NamPower's existing plants (Van Eck, Anixas I, Ruacana, Omburu PV), of the Rosh Pinah wind reference site and of HyIron's Oshivela plant |
| `02-carrier/mission_300/` | `national_energy_compact.csv` | electricity access 59.5% in 2023, 70% target for 2030, universal access by 2040 (Mission 300 national energy compact, 2025) |
| `02-carrier/hyiron/` | `oshivela.csv` | HyIron Oshivela green iron: 200,000 t/yr from 2028 (integrated hydrogen scenarios only) |
| `02-carrier/nampower/` | `demand.csv` | annual energy use, average and peak demand, sales |
| | `imports_exports.csv` | observed annual imports by origin and exports (GWh), and imports over the Zambezi Link Interconnector (`imports_zli_gwh`, FY2022/23 only: 1,396.2 GWh, NamPower IAR 2023 p. 84), retained for comparison |
| | `import_contracts.csv` | NamPower's import contracts (ZESCO 180 MW, ZPC 80 MW, Eskom 100 MW firm + 300 MW non-firm) with 2023 imports and sources |
| | `prices.csv` | NamPower average import price and Van Eck coal price (FY2022/23) |
| `02-carrier/ecb/` | `distribution_sales_2022.csv` | ECB Statistical Bulletin 2022: end-user sales per distribution licensee (GWh), with the node of its supply area |
| `02-carrier/ecb/` | `domestic_consumption.csv` | ECB Statistical Bulletin 2022, Tables 6 and 3: household (domestic) electricity use (MWh) and domestic customers, 2011-2022; used only for the household demand chart |
| `02-carrier/manual_large_customers/` | `large_customers.csv` | electricity use of the largest mines (Husab, Rossing, Tsumeb smelter, Otjikoto), with node and source per row |
| `02-carrier/sapp/` | `dam_prices_2023.csv` | SAPP day-ahead market prices 2023 (USc/kWh): monthly average and monthly off-peak, standard and peak averages |
| `02-carrier/insee/` | `hfo_prices.csv` | HFO NW Europe 380 cst FOB market price, 2020 and 2023 (EUR/t) |
| `02-carrier/hyphen/` | `hydrogen_project.csv` | Hyphen Phase 1: 175 kt/yr hydrogen from 2028, 1.5 GW electrolysers (for comparison) |
| `02-carrier/gh2_namibia/` | `project_pipeline.csv` | Namibia's green hydrogen project pipeline (national reference pipeline, November 2026): hydrogen output, renewables, electrolysers, stage, first year and node of the eight hydrogen-producing projects; the rows marked `in_hydrogen_scenarios` (Zhero, HopHydro) add hydrogen demand in the hydrogen scenarios (see Green hydrogen future investments and Scenarios) |
| `02-carrier/nirp/` | `demand_growth.csv` | NIRP 2022 average annual demand growth 2021–2040 (2.7%) |
| `02-carrier/pypsa/` | `hourly_demand_2023.csv` | hourly 2023 demand shape |
| `03-technology/nampower/` | `capacities.csv` | installed plant capacities per year (MW) |
| | `plant_performance.csv` | Rosh Pinah wind P50 capacity factor (34.8%), Ruacana generation FY2022/23 (1,323 GWh) |
| `03-technology/nampower_projects/` | `investment_costs.csv` | capex of NamPower's recent projects (N$/kW, N$/kWh) and design lifetimes |
| | `committed_projects.csv` | projects commissioned after 2023 or under construction |
| | `planned_projects.csv` | renewables of the green hydrogen projects in the model (Hyphen Phase 1, Zhero and HopHydro: 8.85 GW solar and wind; from `02-carrier/gh2_namibia/project_pipeline.csv`), with deployment year and node; minimum capacities in the hydrogen scenarios. The pipeline's other projects are not modelled and not listed here |
| `03-technology/nampower_otjikoto/` | `fact_sheet.csv` | Otjikoto biomass plant efficiency, wood-chip energy content and price |
| `03-technology/nirp/` | `nirp_2022.csv` | NIRP 2022: Van Eck and Anixas heat rates, Anixas net capacity, Van Eck/Anixas/Ruacana O&M, 2020 delivered HFO price |
| `03-technology/irena/` | `renewable_power_generation_costs_2023.csv` | utility PV fixed O&M (IRENA 2024) |
| | `planning_and_prospects_africa_2021.csv` | onshore wind fixed O&M (IRENA 2021) |
| `03-technology/iea/` | `global_hydrogen_review_2024.csv` | 2030 electrolyser capex |
| | `future_of_hydrogen_2019.csv` | electrolyser efficiency and fixed O&M share |
| `03-technology/us_doe/` | `hydrogen_storage_targets.csv` | compressed hydrogen tank capex target |
| `03-technology/rozzi_2024/` | `compressor_costs.csv` | hydrogen compressor capex |
| `03-technology/renewables_ninja/` | `pv_<site>.csv`, `wind_<site>.csv` | hourly 2023 output of each wind and solar site |
| | `weather_ruacana_2023.csv` | hourly 2023 weather near Ruacana, for hydro availability |
| `03-technology/manual_transmission/` | `corridors.csv` | NamPower lines between the Namibian nodes: voltage, circuits, commissioning year (Auas-Gerus 2024, second Auas-Kokerboom 2028), source per line |
| | `candidate_lines.csv` | lines the model may build: Hyphen's site to Kokerboom (310 km, along the Kokerboom–Namib route) |
| | `line_costs.csv` | reported cost of the second Auas-Kokerboom 400 kV line (N$2 bn, 460 km), which prices the candidate lines |
| `03-technology/sapp/` | `interconnectors.csv` | SAPP transfer limits of the cross-border lines in the model, including Zambia–Zimbabwe (Kariba) (MW); also lists the planned Angola link and the Botswana distribution links with `in_model` = no |
| `03-technology/manual_renewable_plants/` | `renewable_plants.csv` | active 2023 wind and solar roster, capacities, profiles, and project categories |
| `04-monetary/bank_of_namibia/` | `bank_of_namibia.csv` | N$/EUR 2020 and 2023, all-items CPI 2020 and 2023 |
| `04-monetary/ecb/` | `usd_per_eur_annual.csv`, `usd_per_eur_monthly.csv` | ECB USD/EUR reference rates: 2020 and 2023 averages, 2023 monthly |
| `05-assumptions/` | `zen_namibia_assumptions.csv` | all own modelling assumptions, each with a reason: discount rate, value of lost load, O&M shares, lifetimes, battery and hydrogen storage efficiency, HFO and hydrogen energy content, hydro smoothing, line capacity per voltage, wheeling cost, NamPower Distribution's Central share, 2040 access target of the 80% scenario, hydrogen per tonne of iron, Hyphen Phase 1 solar share, and household figures for the demand chart only |

## Scenarios

Every scenario combines an electricity access level with a hydrogen setup.
Four named scenarios are run (`SELECTED` in `zen_namibia/scenarios.py`); the
unnamed base model, identical to `constant_access_islanded_hydrogen`, is not
run (`run_default_scenario: false`). `grid` and `integrated` remain available
as setups but are not run:

| Scenario | Access | Hydrogen |
| --- | --- | --- |
| `constant_access_no_hydrogen` | `const` | `none` |
| `access_80pct_by_2040_no_hydrogen` | `80` | `none` |
| `universal_access_by_2040_no_hydrogen` | `100` | `none` |
| `constant_access_islanded_hydrogen` | `const` | `island` |

The three runs without hydrogen give the cost of electricity access; the
islanded run gives the cost of hydrogen.

| Access | Electricity demand |
| --- | --- |
| `const` | access stays at 59.5% (2023); demand grows as before (NamPower actuals, then NIRP 2.7%/yr) |
| `80` | access rises linearly to 70% in 2030 (Mission 300 compact), then to 80% in 2040 (assumptions file) |
| `100` | access rises linearly to 70% in 2030, then to universal access in 2040 (Mission 300 compact) |

The NIRP forecast already includes population growth at today's access rate,
so it is the constant-access baseline. Each newly connected person uses as
much as the average connected person today, so demand is the baseline x
access(year) / 59.5%: +18% in 2030 in every rising-access scenario, +68% in
2040 with universal access. Mines and industry are in that average, so this
is an upper bound for new (mostly rural) household connections. All regions
are scaled by the same factor.

| Hydrogen | Setup |
| --- | --- |
| `none` | no hydrogen demand, and no planned hydrogen renewables |
| `island` | Hyphen Phase 1 (175 kt/yr from 2028) at `NAM_HYPHEN`, supplied only by wind, solar, batteries and storage at the site; no grid line. Plus Zhero (94 kt/yr from 2031) and HopHydro (75.7 kt/yr from 2029) at `NAM_COAST` (base model) |
| `grid` | as island, but a line from Hyphen's site to Kokerboom may be built (not run) |
| `integrated` | grid, plus HyIron's green iron near Arandis (200,000 t/yr x 0.054 t H2/t = 10.8 kt H2/yr from 2028) at `NAM_COAST` (not run) |

In every scenario with hydrogen, the projects' planned renewables
(`planned_projects.csv`) are minimum capacities from their first year:
Hyphen Phase 1's 3,750 MW at `NAM_HYPHEN` from 2030, half solar and half wind
(`hyphen_phase1_solar_share`; the split is not published), HopHydro's
2,500 MW solar at `NAM_COAST` from 2029 and Zhero's 2,600 MW solar there from
2031. The model can build more. Electrolysers and
hydrogen storage may be built at `NAM_HYPHEN` and `NAM_COAST`. Zhero and
HopHydro sit at the coast grid node, so their solar can also supply the grid,
and their electrolysers can use grid power: even in `island` only Hyphen is
off the grid. Zhero's 2 GWh battery is not forced, because the model's
batteries have a fixed one-hour duration. Hyphen Phase 2, GreenGo and Invicta
have no date and are not modelled.

The Hyphen site has no plants of its own, so it uses the South's wind
(Ombepo at Lüderitz, scaled to 34.8%) and solar profiles. The candidate line
costs N$2 bn / (550 MW x 460 km), the second Auas-Kokerboom line, split
equally between the two directions because ZEN-garden sizes each direction
separately (about 198 EUR/MW/km per direction, 61,000 EUR/MW per direction
for 310 km).

## Green hydrogen future investments

`02-carrier/gh2_namibia/project_pipeline.csv` lists the hydrogen projects of
the Namibia Green Industries Reference Pipeline (GH2 Namibia, November 2026):
18 projects, eight producing hydrogen. The model reads only the rows marked
`in_hydrogen_scenarios` (Zhero, HopHydro); the rest is reference. Ammonia or
iron output is converted to hydrogen: ammonia is 17.6% hydrogen by mass, green
iron uses 58 kg of hydrogen per tonne.

| Project | Hydrogen (kt/yr) | Capacity | Stage | Online |
| --- | --- | --- | --- | --- |
| Hyphen | 176 (phase 1), 350 (full) | ~7.5 GW renewables | FEED | 2030 (first ammonia); investment decision moved to end-2027, so 2031 more likely |
| GreenGo Megaton Dune | 176 | 3.6 GW solar and wind, 1.9 GW electrolysis | Pre-feasibility | not announced; not before 2031 (its Mauritania sister project targets mid-2031) |
| Invicta (Kunene) | 106 | 1.0 GW solar | Pre-feasibility | not announced |
| Zhero | 94 | 2.6 GW solar, 2 GWh batteries | FEED | 2031 (earlier: 2029) |
| HyIron | 12 (phase 2) | 12 MW electrolysis | Operating / FEED | phase 1 operating |
| Cleanergy, Dâures | about 4 each | 50 MW electrolysis (Cleanergy) | Demo or pilot operating | operating |
| HopHydro | 75.7 (from 430,000 t/yr ammonia; not in the pipeline) | ~2.5 GW solar | FEED | 2029 (company target from 2023, not confirmed) |

`03-technology/nampower_projects/planned_projects.csv` holds only the three
modelled projects, with deployment years from this table and the reason in
`cod_basis` (see Scenarios). Hyphen Phase 2, GreenGo and Invicta have no date
or site, and Zhero's battery cannot be represented, so they are left out.

Totals (own sums; the pipeline gives no totals). The pipeline alone gives
about 0.57 Mt; HopHydro's 75.7 kt is added from Elof Hansson's figure:

- All projects together: about 0.65 Mt of hydrogen a year by 2030–2031, or
  0.82 Mt with Hyphen at full scale.
- Electricity for electrolysis: 34–43 TWh a year, about 8–11 times Namibia's
  2023 demand (4,055 GWh).
- New renewables: about 17 GW, roughly 25 times Namibia's 2023 installed
  capacity (676 MW).
- Only about 0.37 Mt comes from projects already operating or at FEED. The
  pipeline covers 37–82% of the national low pathway's 1 Mt in 2030 and
  18–41% of the high pathway's 2 Mt, so the 2030 target depends on projects
  not yet announced.

Data gaps:

- The pipeline states electrolyser capacity for only two projects (GreenGo
  and Cleanergy).
- Superseded figures: Dâures's older project page claimed 180 kt/yr and
  2.5 GW, and Zhero earlier announced 500,000 t/yr of ammonia from 2029. The
  November 2026 figures are used: lower for Dâures, later for Zhero.
- Cleanergy's about 4 kt/yr is an own estimate (50 MW at 4,000 full-load
  hours).
- HopHydro's output and its 2.5 GW solar come from its predecessor, Elof
  Hansson (430,000 t/yr ammonia; MarketWatch calls the project "HopHydro
  (previously Elof Hansson)"). Another report gives 2.1 GW solar.
- Hyphen Phase 1's split between wind and solar is not published.

Relation to the model: Hyphen comes from `hyphen/hydrogen_project.csv`
(175 kt/yr from 2028) and HyIron from `hyiron/oshivela.csv` (10.8 kt/yr at
54 kg/t); the pipeline gives 176 kt/yr from 2030 and 12 kt/yr at 58 kg/t.
Both differences are small, and the 2030 model year falls after either
start date.

Sources: [Namibia Green Industries Reference Pipeline, November 2026](https://gh2namibia.com/wp-content/uploads/2026/11/Namibia-Green-Industries-reference-pipeline_November-2026.pdf);
[GH2 Namibia project pages](https://gh2namibia.com/h2-projects/);
[The Namibian, "Updates on Namibia's hydrogen projects"](https://www.namibian.com.na/updates-on-namibias-hydrogen-projects/);
[MarketWatch, "Namibia's green hydrogen vision"](https://www.marketwatch.com.na/business/namibias-green-hydrogen-vision-progress-amid-transition2025-10-31175448);
[Traction II (GH2 Namibia)](https://gh2namibia.com/wp-content/uploads/2025/08/Traction-2.pdf).

## How the model is set up

The demand profile has 8,760 hourly values. The two missing year-end values were filled, then the profile was scaled to NamPower's 2023 figures: 4,055 GWh and a 632 MW peak. Each later year multiplies the whole profile by its annual energy relative to 2023, so energy and peak grow together: NamPower's reported energy up to 2025 (`demand.csv`), then the 2025 value (4,322 GWh) grown at 2.7% per year, the average 2021–2040 growth of the draft NIRP 2022 load forecast (as used in the TMP 2023 study, p. 32: 4,989 GWh in 2030, 6,511 GWh in 2040). This gives 4,938 GWh in 2030 and 6,445 GWh in 2040 at constant access; the NIRP's peak grows slightly faster (about 2.8% per year). Green hydrogen is a separate carrier, not part of this demand. The NIRP report itself could not be accessed (mme.gov.na unreachable), so the rate should be checked against its Chapter 3 and Appendix A2.

The model uses the supplied 2023 roster: 347 MW hydro, 120 MW coal nameplate (96 MW available at Van Eck), 22.5 MW installed Anixas I (21.5 MW net output limit), 6.22 MW wind, and 193.339 MW solar including NamPower's 20 MW Omburu plant. The 23 rows in `renewable_plants.csv` are the active 2023 roster; project categories are retained where supplied. Solar plants outside that roster remain in `renewable_plants_future_expansion.csv` and are not included in the model. Wind and solar availability changes hourly using the supplied Renewables.ninja profiles. Profiles are normalized by their simulated capacity, scaled to listed plant capacity, and combined into technology-wide availability. The capacity factors in the roster are the means of the hourly profiles.

The model has eight nodes (`nodes.csv`): Namibia in four regions (`NAM_NORTH`, `NAM_CENTRAL`, `NAM_COAST`, `NAM_SOUTH`), Hyphen's site (`NAM_HYPHEN`), South Africa (`ZAF`), Zambia (`ZMB`) and Zimbabwe (`ZWE`). The four regions hold all electricity demand and existing plants; demand is split by each region's share of annual use (ECB Statistical Bulletin 2022 end-user sales per distributor, plus the largest mines from their own reports; NamPower Distribution's 191 GWh split equally between Central and South by assumption), with the same hourly shape at every node, because no regional load shapes are published. The sources cover about 85% of NamPower's sales; the rest (distribution losses, and direct customers without published use such as Rosh Pinah, Namdeb and NamWater) is assumed to follow the same split, so the South share (8.5%) is probably a lower bound. NamPower's corridors between the regions (`manual_transmission/corridors.csv`) are North–Coast (Ruacana–Omburu 330 kV, Gerus–Omburu 220 kV: 490 MW), Central–Coast (three 220 kV lines from Van Eck: 390 MW), Central–South (Auas–Kokerboom 400 kV and Auas–Hardap 2 x 220 kV: 810 MW; a second Auas–Kokerboom 400 kV from 2028: 1,360 MW) and North–Central (Auas–Gerus 400 kV, in service from April 2024: 550 MW). NamPower does not publish transfer limits, so each circuit carries its surge impedance loading (400 kV 550 MW, 330 kV 360 MW, 220 kV 130 MW; assumptions file). The two 132 kV lines to Lüderitz lie inside the South node and are not modelled. Hyphen's site is a node of its own (`NAM_HYPHEN`) with no grid connection today; in the grid-connected hydrogen scenarios the model may build a line from it to Kokerboom (see Scenarios). Electricity is bought only at the three neighbour nodes, sold only at South Africa (NamPower's exports are SAPP sales), and flows to and from Namibia over the `power_line` transport technology: South Africa connects to `NAM_SOUTH` (Kokerboom) and Zambia to `NAM_NORTH` (Gerus). Its capacity per direction is the SAPP applicable transfer limit, the lowest of the thermal, voltage and stability limits: 575 MW from South Africa (Aggeneis–Kokerboom 220 kV, 195 MW, plus Aries–Kokerboom 400 kV, 380 MW). For Zambia (Livingstone–Sesheke–Zambezi–Gerus; SAPP lists two rows for this path in series, counted once) SAPP gives 180 MW, but the model uses the 300 MW installed transmission capacity of the Zambezi Link Interconnector (ZLI, the Caprivi Link HVDC; NamPower Integrated Annual Report 2023, key statistics p. 22; `model_limit_mw` in `interconnectors.csv`). The ZLI carried 1,396 GWh in FY2022/23 (159.4 MW on average, availability 99.69%; IAR 2023 p. 84), less than the ZESCO (1,478 GWh) and ZPC (330 GWh) deliveries combined, so about 412 GWh of contract energy reached Namibia by another route, most likely wheeled through South Africa. In the 2023 run the model imports only 603 GWh via Zambia (ZESCO 460 GWh, ZPC 143 GWh) and routes correspondingly more through South Africa, because the contracts have no minimum volumes and cost more than off-peak SAPP power. Zimbabwe has no direct line to Namibia: ZPC supply reaches it through Zambia over the Kariba North–Kariba South 330 kV link (two lines, 428 MW), so it shares the Zambia–Namibia link. SAPP lists each line in one direction only, so the same limits are assumed for the reverse direction. SAPP market trade reaches Namibia through South Africa and Zambia. Angola and Botswana are not modeled: they have only small distribution-level links with Namibia (BPC supplied 0.4 GWh in 2023), and the 400 kV Angola link (Kunene–Cahama) is planned but not built. Line losses are not modeled, and existing lines have no cost (only the candidate line to Hyphen's site does); a negligible €0.01/MWh wheeling cost only stops the solver from routing power in loops. South Africa represents the SAPP market and Eskom: imports there cost the 2023 SAPP day-ahead market price by time of use. Hourly SAPP prices are not public (only to SAPP members or by paid subscription), so each hour gets its month's average off-peak, standard or peak price from the SAPP monthly reports, from €20.30/MWh (June off-peak) to €228.53/MWh (November peak); USc/kWh is converted with the ECB monthly USD/EUR rate. January's peak price (9.6 USc/kWh) is quoted in the February report. SAPP does not define the time-of-use hours, so Eskom's Megaflex periods in force in 2023 are assumed: on weekdays, peak 07–10 and 18–20 and standard 06–07, 10–18 and 20–22 from September to May, and peak 06–09 and 17–19 and standard 09–17 and 19–22 from June to August; on Saturdays, standard 07–12 and 18–20; all other hours, Sundays and public holidays (treated as normal days) are off-peak. With these hours the monthly means fall within 3% of SAPP's published monthly average prices (yearly mean €86.56/MWh vs €86.16/MWh). The May and June reports note evening peaks of 16 and 14.2 USc/kWh, above the monthly peak average; these are not modeled. Zambia and Zimbabwe represent the ZESCO and ZPC contracts and cost NamPower's average import price (N$1,895/MWh, €94.97/MWh), because per-contract prices are not published. Exports earn the hourly SAPP price, capped at that contract import price: ZEN-garden has no standard constraint limiting exports to Namibia's own surplus, and the cap stops the model from buying contract power and reselling it into SAPP in hours when the market price is higher. The average export price in `prices.csv` (N$859.25/MWh) is kept for comparison only. The model therefore exports only Namibia's own surplus (11.6 GWh in 2023, from Ruacana and solar at midday in the wet months). NamPower's reported exports (198 GWh in FY2022/23, 540 GWh in FY2023/24) are mostly contract imports it could not use, which it sold "on a portfolio basis" because of lower than expected demand (NamPower Integrated Annual Report 2023, p. 142); this resale, driven by minimum volumes in the ZESCO contracts that are not published, is not modeled. Imports at Zambia and Zimbabwe are capped per hour at the contract sizes in `import_contracts.csv`: ZESCO 180 MW firm (100 MW from 2020 plus 80 MW from 2022) and ZPC 80 MW (15-year PPA from 2015). Eskom's 100 MW firm plus 300 MW non-firm contract is not capped separately, because Eskom and SAPP market trade share the South Africa node, limited by the 575 MW interconnector. Contracts are dispatchable within these caps at a flat price, with no take-or-pay volumes, so they are used only when SAPP is dearer. In 2023 ZESCO actually ran at 94% of its contract and ZPC at 47%. Contract sizes come from press reports (Lusaka Times and The Brief 2023; NewsDay 2014; Republikein 2024); contract prices are not published.

Hydro availability follows a seasonal profile based on precipitation near Ruacana. The weather point does not measure river flow. The profile is calibrated to a 1,323 GWh annual upper limit from NamPower's fiscal-year 2023 report, so treat it as an assumption for calendar 2023, not measured monthly generation.

Renewable plants have fixed O&M only; their variable O&M is taken as zero. Ruacana uses the NIRP 2022 Table 5 fixed cost of N$1,020/kW-year (2020–2021 data), scaled to 2023 with CPI: N$1,213,698/MW-year, €60,827/MW-year. As a cross-check, N$1,020/kW-year is about US$62.1/kW-year at the 2020 rate of 16.43 N$/USD, close to IRENA's Africa planning value for large hydropower (>100 MW) of US$65/kW-year; both are about 3% a year of IRENA's US$2,167/kW installed cost. PV and onshore wind fixed O&M are technology costs in USD and are not scaled with Namibian CPI, because they have fallen over time (IRENA: utility PV O&M median −5% in 2023; onshore wind full-service contract prices −74% from 2010 to 2023). PV uses IRENA's *Renewable Power Generation Costs in 2023* average all-in O&M cost for utility-scale PV of US$6.2/kW-year (global survey, 2023 USD). Onshore wind uses IRENA's *Planning and Prospects for Renewable Power: Africa* (2021) value of US$68/kW-year (2020 USD, as used in the TMP (2023) least-cost study for Namibia), unscaled as a 2023 value; it lies within IRENA's 2023 country range of US$20/kW-year (Brazil) to US$100/kW-year (Japan), with Germany at US$53.1/kW-year, and the 2023 report has no African value. Both are converted at the ECB 2023 average of 1.0813 USD/EUR: €5,734/MW-year (PV) and €62,889/MW-year (wind). Fixed O&M does not change dispatch, because the fleet is fixed; it adds about €22.6M a year to total cost. Most PV and wind plants are IPPs, so NamPower actually pays them a contract price per kWh, which is not public; the IRENA O&M values are a technology benchmark, not that payment.

## Important limitations

Van Eck is modeled with 120 MW nameplate and 96 MW available capacity. Its annual generation is not capped at the 44.3 GWh reported for FY2023/24 because that is not a calendar-2023 value. The 2023 baseline uses NamPower's FY2022/23 coal price of N$2,227/t; the FY2023/24 value of N$2,246/t is retained in `prices.csv` for comparison and is not used for calendar 2023. Fuel and O&M are separate: coal consumption is represented by the 15.81 GJ/MWh heat rate (equivalent to about 0.58 t/MWh), while Van Eck variable and fixed O&M use the NIRP 2022 values, based on 2020–2021 data, of N$1.445/kWh (N$1,445/MWh) and N$1,692/kW-year (N$1,692,000/MW-year). The model scales these and the Anixas O&M values from 2020 to 2023 prices with the Bank of Namibia all-items CPI (167.3/140.6 = 1.1899; Quarterly Bulletin, March 2026, file `march 2026.indb`), giving N$1,719/MWh and N$2,013,312/MW-year for Van Eck, then converts them to euros at the 2023 average rate of 19.9534 N$/EUR, calculated from the twelve monthly period-average exchange rates published by the Bank of Namibia in its December 2024 Quarterly Bulletin, Table IV.J, page 147. At N$2,227/t, fuel is approximately N$1,292/MWh; adding 2023-price variable O&M gives approximately N$3,011/MWh before fixed O&M. Fixed O&M is a fleet-year cost and variable O&M is charged per generated MWh. These NIRP values reflect 2020–2021 data, not calendar 2023, and are not verified actual Van Eck expenditure.

Anixas I is represented separately as an HFO plant: the model retains NamPower's 22.5 MW installed capacity and caps net output at the NIRP's 21.5 MW. Its 8.03 GJ/MWh full-load heat rate is paired with an estimated 2023 delivered HFO price of about N$306.5/GJ. The NIRP 2020 delivered price (N$173.10/GJ) is split into the 2020 NW Europe HFO 380 cst FOB market price (EUR 188.89/t, INSEE series 010751333; N$87.32/GJ at 40.6 GJ/t and the Bank of Namibia 2020 average rate of 18.7695 N$/EUR, the mean of the 12 monthly averages) and a delivery cost of N$85.78/GJ. The 2023 price is the 2023 FOB price (EUR 416.05/t, N$204.47/GJ) plus the delivery cost scaled to 2023 with CPI (N$102.06/GJ). This is an estimate, not NamPower's actual 2023 procurement price. Anixas fixed O&M of N$1,517/kW-year (N$1,805,079/MW-year at 2023 prices) is included. Anixas variable O&M is the NIRP entry “3 x N$1.55/kWh”, applied as N$4.65/kWh (N$4,650/MWh; N$5,533/MWh at 2023 prices) per generated MWh; it excludes fuel. NamPower reports Anixas generation of 6.350 GWh in FY2022/23 and 5.237 GWh in FY2023/24; these fiscal-year totals are comparison points, not calendar-2023 dispatch. Combined fuel subsidies are not used as Anixas fuel costs. The hourly generation mix is a model result, not recorded plant dispatch.

## Sources

Demand, capacities, imports, exports, and Anixas generation are based on the baseline workbook, PyPSA demand data, and NamPower reports and statistics for 2019–2025. Van Eck and Anixas technical and O&M values (based on 2020–2021 data) and the 2020 delivered HFO price are from the [Namibia NIRP Review and Update (2022)](https://www.mme.gov.na/files/publications/611_NIRP_2022for_theElectricitySupplyIndustry_NamibiaSigned.pdf). SAPP market prices are from the monthly [SAPP Market Performance Reports](https://www.sapp.co.zw/market-reports) for January to December 2023, and USD/EUR rates from the ECB euro reference rates (series EXR.M.USD.EUR.SP00.A). Interconnector transfer limits are from the [SAPP Transfer Limits table](https://www.sapp.co.zw/transfer-limits) (undated). Renewable fixed O&M benchmarks are from IRENA, *Planning and Prospects for Renewable Power: Africa* (2021), as tabulated in the [TMP (2023) least-cost study for Namibia](https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf), Table 2. HFO market prices are from INSEE series 010751333 (heavy fuel oil NW Europe 380 cst FOB). The 2020 and 2023 N$/EUR rates (means of monthly averages) are from the Bank of Namibia (bon.com.na; 2023 from the December 2024 Quarterly Bulletin, Table IV.J, page 147). The CPI used to scale NIRP costs to 2023 is from the Bank of Namibia Quarterly Bulletin, March 2026 (file `march 2026.indb`). Anixas FY2022/23 and FY2023/24 sent-out energy is reported in NamPower's Integrated Annual Report 2024 (the earlier nampower.com.na link to the PDF no longer works). Wind and solar profiles are from Renewables.ninja under the CC BY 4.0 license; files were renamed to `pv_<site>.csv` and `wind_<site>.csv`, retaining their original attribution headers. Hydro weather is from Renewables.ninja. The source PDFs are not stored in this repository.
