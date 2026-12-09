# ZEN Namibia

ZEN-garden model of the Namibian electricity system, built with zen-creator.
Two runs, both on 2,000 representative hours:

- **planning** (default): 2030 and 2040 with investment, for five named
  scenarios: four access levels without hydrogen
  (`constant_access_no_hydrogen`, `access_80pct_by_2040_no_hydrogen`,
  `access_90pct_by_2040_no_hydrogen`, `universal_access_by_2040_no_hydrogen`)
  and one off-grid hydrogen target at constant access
  (`constant_access_hydrogen_1mt_2030_5mt_2040`) (`zen_namibia/scenarios.py`; see Scenarios in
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
`NAM_SOUTH`) joined by NamPower's corridors, two off-grid hydrogen sites
(`NAM_HYPHEN` near Lüderitz, `NAM_WALVIS` at Walvis Bay), and the neighbours South Africa (`ZAF`), Zambia
(`ZMB`) and Zimbabwe (`ZWE`, reached only through Zambia).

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
  `global_vars.py` holds the shared paths.

## Model in brief

Details and sources are in `data/raw_data/README.md`.

- The 2023 fleet is existing capacity; committed projects and new lines are
  minimum capacities from their first year. Later years allow investment.
- Demand: the 2023 hourly profile scaled to each year's total, which is
  non-household demand (NamPower's energy up to 2025, then NIRP 2022 growth of
  2.7%/yr) plus household demand of the access scenario (today's grid
  households, plus new connections from the census and the UN population);
  split over the regions by their share of annual use (North 30%, Central 32%,
  Coast 30%, South 8.5%), with the same hourly shape everywhere.
- New PV and wind only at nodes with an hourly profile; engines and biomass at
  any grid region; batteries at any Namibian node; electrolysers and hydrogen
  storage only at the hydrogen sites. These have no electricity demand and
  no grid line; `NAM_HYPHEN` borrows the South's wind and solar profiles,
  `NAM_WALVIS` the Coast's.
- Hydrogen: flat demand of the national strategy's targets (1–2 Mt/yr in
  2030, 5–10 Mt/yr in 2040; modelled: 1 Mt in 2030, 5 Mt in 2040), half at each site; a free virtual
  `hydrogen_link` joins the sites, so the model chooses where to produce and
  sizes each site's wind, solar, batteries, electrolysers and storage freely.
- Corridors between regions carry circuits x an assumed capacity per voltage
  and are not expandable.
- Trade: imports only at `ZAF`, `ZMB` and `ZWE`, exports only at `ZAF`, over
  `power_line` (575 MW South Africa, 300 MW Zambia, 428 MW Zambia–Zimbabwe per
  direction). South Africa trades at the 2023 SAPP day-ahead price by time of
  use; ZESCO and ZPC contracts (capped at 180 MW and 80 MW) at NamPower's
  average import price. Exports are capped at that price, so contract imports
  cannot be resold.
- Costs: NamPower prices and coal price; Anixas I HFO price estimated from the
  NIRP 2020 price and INSEE market prices; NIRP O&M scaled to 2023 with CPI;
  PV and wind O&M from IRENA, not CPI-scaled. Fuel supply is unbounded.
- Natural gas is not included until sourced 2023 capacity and fuel data exist.

## Running on ETH Euler

1. On a login node, clone the repository and run `bash euler/setup_env.sh` once; it creates `~/venvs/zen_namibia`.
2. If a module in `euler/modules.sh` is missing, check `module avail python` / `module avail gurobi` and edit that file.
3. From the repository root, submit `sbatch euler/run.sbatch` (planning) or `sbatch euler/run.sbatch calibration`. The job builds and solves (8 cores, 64 GB, 24 h).
4. Follow with `squeue -u $USER`; logs are in `euler/logs/`. Copy `outputs_2030_2040/` back with `scp -r` or commit it from Euler.

## Troubleshooting

- If Python exits with Windows exception `0xc06d007f` inside `numpy.linalg`, reinstall NumPy in the `ZEN-garden` environment (`conda install --force-reinstall numpy`).
