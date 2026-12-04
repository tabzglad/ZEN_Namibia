power_line
==========

lifetime
--------

Step 1
Assumption: power_line_lifetime = 40 year: placeholder lifetime of the cross-border lines; irrelevant while lines cannot be expanded

capacity_existing
-----------------

Step 1
Lines in service in 2023: cross-border lines at the SAPP transfer limit per direction; NamPower's corridors at circuits in service x assumed capacity per circuit by voltage (surge impedance loading).

**Citations**

- **sapp_transfer_limits**: Southern African Power Pool (2023). SAPP interconnector transfer limits. SAPP Transfer Limits table (sapp.co.zw/transfer-limits). https://www.sapp.co.zw/transfer-limits. Note: Table is undated; applicable limit = lowest of thermal, voltage and stability limits
- **manual_transmission**: ZEN Namibia (2026). NamPower transmission lines between the model's Namibian nodes. ZEN Namibia, data/raw_data/03-technology/manual_transmission/corridors.csv.. Note: Compiled from NamPower ECC renewal applications (MEFT EIA portal, 2020-2025), World Bank P177328 appraisal (2023), Windhoek Express (2024) and Windhoek Observer (2026)
- **manual_candidate_lines**: ZEN Namibia (2026). Candidate transmission lines of ZEN Namibia. ZEN Namibia, data/raw_data/03-technology/manual_transmission/candidate_lines.csv.. Note: Route length from NamPower's Kokerboom-Namib ECC renewal (MEFT EIA portal)
- **manual_line_costs**: The Namibian, Mining & Energy, World Bank (2025). Cost of NamPower's second Auas-Kokerboom 400 kV line. The Namibian, 'NamPower wants N$2 billion from World Bank'; Mining & Energy (July 2025); World Bank P177328 Appraisal ESRS (2023).
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

capacity_limit
--------------

Step 1
Lines in service in each year, not expandable beyond them: cross-border lines at the SAPP transfer limit per direction; NamPower's corridors at circuits in service x assumed capacity per circuit by voltage (surge impedance loading). Candidate lines (hyphen_grid_link): zero; unlimited from their first year in grid_connected_hydrogen and integrated_hydrogen.

**Citations**

- **sapp_transfer_limits**: Southern African Power Pool (2023). SAPP interconnector transfer limits. SAPP Transfer Limits table (sapp.co.zw/transfer-limits). https://www.sapp.co.zw/transfer-limits. Note: Table is undated; applicable limit = lowest of thermal, voltage and stability limits
- **manual_transmission**: ZEN Namibia (2026). NamPower transmission lines between the model's Namibian nodes. ZEN Namibia, data/raw_data/03-technology/manual_transmission/corridors.csv.. Note: Compiled from NamPower ECC renewal applications (MEFT EIA portal, 2020-2025), World Bank P177328 appraisal (2023), Windhoek Express (2024) and Windhoek Observer (2026)
- **manual_candidate_lines**: ZEN Namibia (2026). Candidate transmission lines of ZEN Namibia. ZEN Namibia, data/raw_data/03-technology/manual_transmission/candidate_lines.csv.. Note: Route length from NamPower's Kokerboom-Namib ECC renewal (MEFT EIA portal)
- **manual_line_costs**: The Namibian, Mining & Energy, World Bank (2025). Cost of NamPower's second Auas-Kokerboom 400 kV line. The Namibian, 'NamPower wants N$2 billion from World Bank'; Mining & Energy (July 2025); World Bank P177328 Appraisal ESRS (2023).
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

opex_specific_variable
----------------------

Step 1
Assumption: power_line_wheeling_cost = 0.01 EUR/MWh: numerical tie-breaker, not a tariff: without it, flows in both directions or wheeling through Namibia cost nothing and the reported line flows are arbitrary

capex_per_distance_transport
----------------------------

Step 1
Candidate lines: N$2.0 bn (2025) for the second Auas-Kokerboom line (460 km, 1 x 400 kV at the assumed capacity per circuit) per MW-km, halved per direction, 2023 N$/EUR rate: 198 EUR/MW/km per direction. Other lines: zero (built anyway).

**Citations**

- **manual_line_costs**: The Namibian, Mining & Energy, World Bank (2025). Cost of NamPower's second Auas-Kokerboom 400 kV line. The Namibian, 'NamPower wants N$2 billion from World Bank'; Mining & Energy (July 2025); World Bank P177328 Appraisal ESRS (2023).
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **monetary_conversion**:
  - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
  - **ecb**: European Central Bank (2024). Euro foreign exchange reference rates, US dollar. ECB Data Portal, series EXR.A.USD.EUR.SP00.A and EXR.M.USD.EUR.SP00.A. https://data.ecb.europa.eu/data/datasets/EXR

distance
--------

Step 1
Candidate lines: route length (candidate_lines.csv), which sets their cost. Other lines: great-circle distance between the nodes (informative only: no losses or costs).

**Citations**

- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
- **manual_candidate_lines**: ZEN Namibia (2026). Candidate transmission lines of ZEN Namibia. ZEN Namibia, data/raw_data/03-technology/manual_transmission/candidate_lines.csv.. Note: Route length from NamPower's Kokerboom-Namib ECC renewal (MEFT EIA portal)