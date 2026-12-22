# ZEN Namibia

ZEN-garden model of the Namibian electricity system, built with zen-creator.
Two runs: planning on 250 representative hours (same cost within 0.1% as 1,000; the
committed 2030/2040 results are still the 1,000-hour runs), calibration on 1,000:

- **planning** (default): 2030 and 2040 with investment, for sixteen named
  scenarios: a 2 x 2 of access (constant access rate / universal by 2040) and use
  per household (constant / rising) without hydrogen, and universal access with
  rising use plus hydrogen at 10%, 25% or 50% of electricity demand, made by an
  island system or from the grid, or by the island system and sold at €3–6/kg; plus three
  sensitivities (SAPP prices +2%/yr, imports at most 20% of demand, Baynes at a 5%
  discount rate) on two demand cases (`zen_namibia/scenarios.py`; see Scenarios in
  `data/raw_data/README.md`).
- **calibration**: 2023 only, the existing fleet, dispatch only; to compare
  with NamPower's 2023 figures.

All hourly data (demand shape, SAPP prices, weather, wind and solar) and the
existing fleet are for 2023 (`DATA_YEAR` in `zen_namibia/utils.py`); later
years scale the demand. ZEN-garden counts each model year until the next, so
2030 stands for 2030–2039 and 2040 counts once; growth within the decade is
not costed year by year. Solving every year 2023–2040 needs about 20 million
constraints per scenario (Euler, not a 16 GB PC).

Nodes: Namibia in four grid regions (`NAM_NORTH`, `NAM_CENTRAL`, `NAM_COAST`,
`NAM_SOUTH`) joined by NamPower's corridors, and their island mirrors
(`ISL_*`) for the off-grid hydrogen system. No neighbour nodes:
imports arrive at `NAM_SOUTH` (South Africa) and `NAM_NORTH` (Zambia, Zimbabwe;
Angola from 2029).

## Setup

- Install conda and create the `ZEN-garden` environment
- Install zen-creator 2.1 or newer and ZEN-garden 3.1 or newer into it
- Install Gurobi (an academic licence is available)

## Workflow

Run from this folder (`ZEN_Namibia/`):

1. `python create_model.py [planning|calibration]` builds the dataset:
   planning into `zen_namibia_dataset_2030_2040/` from
   `data/zen_namibia_config.yaml`, calibration into
   `zen_namibia_dataset_dispatch_2023/` from
   `data/zen_namibia_config_calibration_2023.yaml`.
2. `python run_zen_garden.py [planning|calibration]` solves it into
   `outputs_2030_2040/` or `outputs_dispatch_2023/`.
3. After a change that moves the no-hydrogen imports, run
   `python cap_hydrogen_imports.py`, then rebuild and re-solve the hydrogen
   scenarios: it writes their import caps
   (`data/raw_data/05-assumptions/no_hydrogen_imports.csv`).

Configs, dataset and output folders are set in `global_vars.py`.

## Code structure

The code follows the ZEN-europe conventions
([extending guide](https://zen-europe.readthedocs.io/en/latest/files/developer_guide/extending.html)):
raw file → dataset (one source) → dataset collection (combines sources) →
element. Every attribute is set with `set_data(..., source=...)`, so each
element folder of the built dataset has a `sources.md`.

- `data/raw_data/`: raw inputs in `<category>/<source>/` folders; files,
  sources and assumptions are described in `data/raw_data/README.md`.
- `zen_namibia/datasets/datasets/`: one class per source, in
  `energy_system/`, `carrier/`, `technology/`, `financial/` and
  `assumptions/` (all own assumptions, from
  `05-assumptions/zen_namibia_assumptions.csv`).
- `zen_namibia/datasets/dataset_collections/`: combine sources for electricity
  demand, access and trade, regional demand shares, fuel prices, technology
  costs, hydrogen demand and technology costs, the renewable and thermal
  fleets, hydro availability, interconnectors and currency conversion.
- `zen_namibia/elements/`: carriers, technologies and the energy system. Each
  `_set_<attribute>()` only chooses a dataset, collection or assumption.
- `zen_namibia/scenarios.py`: scenario names and the selected runs;
  `zen_namibia/utils.py`: model years and capacity tables.
- `create_model.py` builds the dataset, `run_zen_garden.py` solves it,
  `cap_hydrogen_imports.py` writes the hydrogen runs' import caps,
  `global_vars.py` holds the shared paths.

## Model in brief

Details and sources are in `data/raw_data/README.md`.

- The 2023 fleet is existing capacity, in service until 2050 (no retirement
  dates are published; entered as built in 2050 minus its lifetime, since
  ZEN-garden drops a plant from a 10-year step it does not last). Van Eck
  retires in the 2030s (licence extended about 10 years in 2021): it runs in
  2030 and is gone, not rebuilt, in 2040. Committed
  projects and new lines are minimum capacities from their first year. Later
  years allow investment.
- Demand: the 2023 hourly profile scaled to each year's total, which is
  non-household demand (NamPower's energy up to 2025; then large customers by
  their start and end years, the rest +2.7%/yr, NIRP 2022) plus household demand of the access scenario (today's grid
  households, plus new connections from the census and the UN population);
  split over the regions each year: large customers (mines, desalination) at
  their region with start and end years, new connections 70% in the North,
  the rest by distributor sales. Shares North/Central/Coast/South: 29/33/28/9%
  (2023), 28/31/33/8% (2030), 28/34/29/9% (2040); same hourly shape everywhere. A bottom-up
  projection (GDP, large customers, households: 5,055 GWh in 2040) is kept
  for comparison only.
- Network losses: counted once. Node demand is at sales level (NamPower's
  energy less its 12.9% losses in 2023, on all but large customers), and the
  lines lose 2.3%/100 km, the rate at which the 2023 calibration run loses
  NamPower's 525 GWh. Hydrogen pipelines lose 1.8%/1,000 km (compression).
- Weather: all wind, solar and hydro profiles come from ERA5 2023 hourly
  weather (Open-Meteo archive) at each existing plant, with the plant's
  settings from its Renewables.ninja file (tracking, tilt, turbine, hub
  height); hydro from ERA5 rainfall near Ruacana. 2030 and 2040 keep the 2023
  hourly pattern, scaled to the 2014–2023 mean and the CMIP6 climate change.
- New PV and wind at every Namibian node (wind at North and Central from
  ERA5 at the node, capacity factor 21% and 15%); engines and biomass at
  any grid region; batteries, electrolysers and hydrogen storage at any node.
  New Coast wind uses ERA5 wind at Walvis Bay (23%). The island nodes copy
  their grid region's wind and solar profiles and have no electricity demand,
  trade, existing plants or power lines.
- Baynes hydro (Kunene, with Angola): optional (not forced) from 2040 (commissioning 2032–2035),
  Namibia's half (440.5 MW, 805 GWh/yr) at USD 1,716/kW; Ruacana's
  seasonal shape, scaled to its energy and the CMIP6 rainfall change.
- Planned projects (`planned_projects.csv`: TeraSun Arandis PV, Hyphen, Zhero
  and HopHydro renewables) are not forced; the build checks that each lies at
  a node where its technology can expand.
- Hydrogen: flat demand of 10%, 25% or 50% of electricity demand (16–106 kt/yr;
  the strategy's 1–5 Mt/yr is no longer modelled), delivered at `NAM_COAST`
  (grid) or `ISL_COAST` (island). Pipelines (`hydrogen_link`, €382/MW/km,
  European Hydrogen Backbone) bring it from the other nodes. Hydrogen runs may
  import at most the no-hydrogen run's electricity per node and year
  (`cap_hydrogen_imports.py`, written from the no-hydrogen results).
  Export runs: no demand; hydrogen sells at `ISL_COAST` at €3, 4, 5 or 6/kg, up
  to the 25% case's flat output (150 MW in 2030, 201 MW in 2040), so the model
  chooses how much to produce. Grid export runs (€4 and €5/kg): the same from the
  grid at `NAM_COAST`, with electricity exports at the SAPP price instead of
  €1/MWh, so the model chooses between exporting hydrogen and electricity.
- Costs: capex of solar PV, onshore wind, batteries and electrolysers is
  held to 2030 and falls by 2040 with the IEA's World Energy Outlook 2024
  projections (Stated Policies): PV -16%, wind -8%, electrolysers -15%,
  batteries -16%. Batteries (1–8 h) split capex 53.5% power, 46.5% energy;
  engine variable O&M is the NIRP's less its fuel part (€9.5/MWh).
- Corridors between regions carry circuits x an assumed capacity per voltage;
  from 2030 they can be expanded at €750/MW/km (Danish Energy Agency) over
  1.25 x the great-circle distance, half the cost on each direction, so a
  line built both ways pays its cost once.
- Trade: imports at `NAM_SOUTH` (SAPP day-ahead price by time of use, up to
  575 MW) and `NAM_NORTH` (ZESCO and ZPC contracts at NamPower's average import
  price, up to 260 MW, plus 300 MW from Angola over the planned ANNA link from
  2029, at the same price); exports only at `NAM_SOUTH`, capped at that price so
  contract imports cannot be resold (2023: 14 GWh net exports). From 2030
  exports earn a token €1/MWh: only surplus is exported, so plants are built
  for demand and hydrogen, not SAPP sales. The charts credit that surplus at
  the 2023 SAPP price after solving.
- Costs: NamPower prices and coal price; Anixas I HFO price estimated from the
  NIRP 2020 price and INSEE market prices; NIRP O&M scaled to 2023 with CPI;
  PV O&M from IRENA, wind O&M from the EU Reference Scenario 2020 (21 EUR/kW/yr
  in 2030, 20 in 2040), not CPI-scaled. Fuel supply is unbounded.
- Reported costs: capex only for capacity built after 2023 (committed
  projects and the model's own build); the 2023 plants and lines pay O&M and
  fuel. ZEN-garden also charges capex on existing capacity, a constant that
  changes no decision; `scripts/scenario_plots.py` removes it.
- Natural gas is not included until sourced 2023 capacity and fuel data exist.

## Running on ETH Euler

1. On a login node, clone the repository and run `bash euler/setup_env.sh` once; it creates `~/venvs/zen_namibia`.
2. If a module in `euler/modules.sh` is missing, check `module avail python` / `module avail gurobi` and edit that file.
3. From the repository root, submit `sbatch euler/run.sbatch` (planning) or `sbatch euler/run.sbatch calibration`. The job builds and solves (8 cores, 64 GB, 24 h).
4. Follow with `squeue -u $USER`; logs are in `euler/logs/`. Copy `outputs_2030_2040/` back with `scp -r` or commit it from Euler.

## Troubleshooting

- If Python exits with Windows exception `0xc06d007f` inside `numpy.linalg`, reinstall NumPy in the `ZEN-garden` environment (`conda install --force-reinstall numpy`).
