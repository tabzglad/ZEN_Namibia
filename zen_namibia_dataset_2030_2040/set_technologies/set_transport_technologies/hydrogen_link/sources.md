hydrogen_link
=============

lifetime
--------

Step 1
Lifetime of the hydrogen pipeline.

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheets 1.6 el trans OH (HVAC overhead) and H2 140 (hydrogen pipeline), 2025 euros

capacity_limit
--------------

Step 1
Assumption: a hydrogen pipeline from each node to its system's port, unlimited from the first investment year.

**Citations**

- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

opex_specific_fixed
-------------------

Step 1
Fixed O&M of the hydrogen pipeline (3.6% of capex per year) x length.

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheets 1.6 el trans OH (HVAC overhead) and H2 140 (hydrogen pipeline), 2025 euros
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.

transport_loss_factor_linear
----------------------------

Step 1
Assumption: hydrogen_link_loss_per_km = 1.8e-05 1/km: compression electricity of 1.8% per 1000 km (PyPSA-Eur config: H2 pipeline compression_per_1000km 0.018), modelled as a hydrogen loss; no hydrogen leaks

capex_per_distance_transport
----------------------------

Step 1
Hydrogen pipeline: EUR 382/MW/km (2025 euros, not deflated).

**Citations**

- **dea_technology_data_transport**: Danish Energy Agency (2025). Technology Data for Energy Transport. Danish Energy Agency; values from PyPSA technology-data costs_2025.csv. https://ens.dk/en/analyses-and-statistics/technology-data-transport-energy. Note: Datasheets 1.6 el trans OH (HVAC overhead) and H2 140 (hydrogen pipeline), 2025 euros

distance
--------

Step 1
Great-circle distance between the node coordinates x 1.25 (assumption: routing detours).

**Citations**

- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.