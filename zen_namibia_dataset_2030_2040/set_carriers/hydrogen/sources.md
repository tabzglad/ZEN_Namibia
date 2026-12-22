hydrogen
========

demand
------

Step 1
Flat demand: hydrogen energy (LHV) of 10% or 25% or 50% of the year's national electricity demand (universal access, rising use). 10%: 16 kt in 2030, 21 kt in 2040; 25%: 39 kt in 2030, 53 kt in 2040; 50%: 79 kt in 2030, 106 kt in 2040; no_hydrogen: none. Grid-connected: delivered at NAM_COAST, produced from the grid regions; island: delivered at ISL_COAST, produced by the island system (mirror nodes without demand, trade, existing plants or power lines).

**Citations**

- **electricity_demand**:
  - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
  - **pypsa**: PyPSA (2023). Hourly electricity demand for Namibia. PyPSA.. Note: exact PyPSA model and version still to be documented
  - **regional_shares**:
    - **ecb_distribution_sales**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Appendix Tables 6-8, pp. 42-43: domestic, commercial and large power user sales per licensee; rows matched to licensees with Tables 3-5 and 9-11
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
  - **electricity_access**:
    - **national_energy_compact**: Ministry of Mines and Energy, Namibia (2025). Namibia National Energy Compact (Mission 300). Mission 300 Africa Energy Summit, Dar es Salaam (World Bank and African Development Bank). https://thedocs.worldbank.org/en/doc/8b7f99a2b9e318450063dc9d1009c669-0010012025/original/Namibia-National-Energy-Compact-Mission-300.pdf. Note: 2030 target confirmed by New Era (16 June 2025); 2040 deadline by The Brief (21 January 2025)
    - **un_world_population_prospects**: United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024. United Nations, DESA, Population Division. https://population.un.org/wpp/. Note: Namibia, total population on 1 July, estimates to 2023 and medium-variant projection after; values as republished by statisticstimes.com and worldometers.info
    - **ecb_domestic_consumption**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Table 6 (domestic consumption) and Table 3 (domestic customers)
    - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **glcep**: Ministry of Mines and Energy, Namibia (2025). Geospatial Least-Cost Electrification Plan: cost of universal access. The Brief, 14 April 2025. https://thebrief.com.na/2025/04/namibia-electrifies-2634-households-in-two-years/. Note: Figures of the 2022 plan as reported by The Brief; the plan itself not checked
    - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
    - **nsa_census**: Namibia Statistics Agency (2024). Namibia 2023 Population and Housing Census Main Report. Namibia Statistics Agency, Windhoek. https://census.nsanamibia.com/wp-content/uploads/2024/10/2023-Population-and-Housing-Census-Main-Report-28-Oct-2024.pdf. Note: Table 2.1 (population 2011 and 2023), Table 7.8 (households and main source of lighting: electricity from mains, solar energy); node: the region's model node (nodes.csv)
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
  - **manual_real_gdp_growth**: ZEN Namibia (2026). Namibia real GDP growth. ZEN Namibia, data/raw_data/02-carrier/manual_gdp/real_gdp_growth.csv.. Note: Compiled from the Namibia Statistics Agency, World Bank and IMF (source column)
  - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
  - **nirp**: Ministry of Mines and Energy, Namibia (2022). NIRP Review and Update 2022: load forecast. National Integrated Resource Plan (NIRP) 2022, as cited in the TMP (2023) least-cost study for Namibia. https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf. Note: 2.7% per year average growth of electricity demand 2021-2040
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

availability_export
-------------------

Step 1
Export runs only: hydrogen export at the port up to the flat output of the 25% island case; none otherwise.

**Citations**

- **electricity_demand**:
  - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
  - **pypsa**: PyPSA (2023). Hourly electricity demand for Namibia. PyPSA.. Note: exact PyPSA model and version still to be documented
  - **regional_shares**:
    - **ecb_distribution_sales**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Appendix Tables 6-8, pp. 42-43: domestic, commercial and large power user sales per licensee; rows matched to licensees with Tables 3-5 and 9-11
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
  - **electricity_access**:
    - **national_energy_compact**: Ministry of Mines and Energy, Namibia (2025). Namibia National Energy Compact (Mission 300). Mission 300 Africa Energy Summit, Dar es Salaam (World Bank and African Development Bank). https://thedocs.worldbank.org/en/doc/8b7f99a2b9e318450063dc9d1009c669-0010012025/original/Namibia-National-Energy-Compact-Mission-300.pdf. Note: 2030 target confirmed by New Era (16 June 2025); 2040 deadline by The Brief (21 January 2025)
    - **un_world_population_prospects**: United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024. United Nations, DESA, Population Division. https://population.un.org/wpp/. Note: Namibia, total population on 1 July, estimates to 2023 and medium-variant projection after; values as republished by statisticstimes.com and worldometers.info
    - **ecb_domestic_consumption**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Table 6 (domestic consumption) and Table 3 (domestic customers)
    - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **glcep**: Ministry of Mines and Energy, Namibia (2025). Geospatial Least-Cost Electrification Plan: cost of universal access. The Brief, 14 April 2025. https://thebrief.com.na/2025/04/namibia-electrifies-2634-households-in-two-years/. Note: Figures of the 2022 plan as reported by The Brief; the plan itself not checked
    - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
    - **nsa_census**: Namibia Statistics Agency (2024). Namibia 2023 Population and Housing Census Main Report. Namibia Statistics Agency, Windhoek. https://census.nsanamibia.com/wp-content/uploads/2024/10/2023-Population-and-Housing-Census-Main-Report-28-Oct-2024.pdf. Note: Table 2.1 (population 2011 and 2023), Table 7.8 (households and main source of lighting: electricity from mains, solar energy); node: the region's model node (nodes.csv)
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
  - **manual_real_gdp_growth**: ZEN Namibia (2026). Namibia real GDP growth. ZEN Namibia, data/raw_data/02-carrier/manual_gdp/real_gdp_growth.csv.. Note: Compiled from the Namibia Statistics Agency, World Bank and IMF (source column)
  - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
  - **nirp**: Ministry of Mines and Energy, Namibia (2022). NIRP Review and Update 2022: load forecast. National Integrated Resource Plan (NIRP) 2022, as cited in the TMP (2023) least-cost study for Namibia. https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf. Note: 2.7% per year average growth of electricity demand 2021-2040
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

availability_export_yearly
--------------------------

Step 1
No yearly cap; export is limited hourly.

**Citations**

- **electricity_demand**:
  - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
  - **pypsa**: PyPSA (2023). Hourly electricity demand for Namibia. PyPSA.. Note: exact PyPSA model and version still to be documented
  - **regional_shares**:
    - **ecb_distribution_sales**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Appendix Tables 6-8, pp. 42-43: domestic, commercial and large power user sales per licensee; rows matched to licensees with Tables 3-5 and 9-11
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
  - **electricity_access**:
    - **national_energy_compact**: Ministry of Mines and Energy, Namibia (2025). Namibia National Energy Compact (Mission 300). Mission 300 Africa Energy Summit, Dar es Salaam (World Bank and African Development Bank). https://thedocs.worldbank.org/en/doc/8b7f99a2b9e318450063dc9d1009c669-0010012025/original/Namibia-National-Energy-Compact-Mission-300.pdf. Note: 2030 target confirmed by New Era (16 June 2025); 2040 deadline by The Brief (21 January 2025)
    - **un_world_population_prospects**: United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024. United Nations, DESA, Population Division. https://population.un.org/wpp/. Note: Namibia, total population on 1 July, estimates to 2023 and medium-variant projection after; values as republished by statisticstimes.com and worldometers.info
    - **ecb_domestic_consumption**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Table 6 (domestic consumption) and Table 3 (domestic customers)
    - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **glcep**: Ministry of Mines and Energy, Namibia (2025). Geospatial Least-Cost Electrification Plan: cost of universal access. The Brief, 14 April 2025. https://thebrief.com.na/2025/04/namibia-electrifies-2634-households-in-two-years/. Note: Figures of the 2022 plan as reported by The Brief; the plan itself not checked
    - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
    - **nsa_census**: Namibia Statistics Agency (2024). Namibia 2023 Population and Housing Census Main Report. Namibia Statistics Agency, Windhoek. https://census.nsanamibia.com/wp-content/uploads/2024/10/2023-Population-and-Housing-Census-Main-Report-28-Oct-2024.pdf. Note: Table 2.1 (population 2011 and 2023), Table 7.8 (households and main source of lighting: electricity from mains, solar energy); node: the region's model node (nodes.csv)
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
  - **manual_real_gdp_growth**: ZEN Namibia (2026). Namibia real GDP growth. ZEN Namibia, data/raw_data/02-carrier/manual_gdp/real_gdp_growth.csv.. Note: Compiled from the Namibia Statistics Agency, World Bank and IMF (source column)
  - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
  - **nirp**: Ministry of Mines and Energy, Namibia (2022). NIRP Review and Update 2022: load forecast. National Integrated Resource Plan (NIRP) 2022, as cited in the TMP (2023) least-cost study for Namibia. https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf. Note: 2.7% per year average growth of electricity demand 2021-2040
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town

price_export
------------

Step 1
Export runs: assumed export price at the port, EUR 3/kg, EUR 4/kg, EUR 5/kg, EUR 6/kg, EUR 4/kg, EUR 5/kg (EUR 30/MWh per EUR/kg at the LHV).

**Citations**

- **electricity_demand**:
  - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
  - **pypsa**: PyPSA (2023). Hourly electricity demand for Namibia. PyPSA.. Note: exact PyPSA model and version still to be documented
  - **regional_shares**:
    - **ecb_distribution_sales**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Appendix Tables 6-8, pp. 42-43: domestic, commercial and large power user sales per licensee; rows matched to licensees with Tables 3-5 and 9-11
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town
  - **electricity_access**:
    - **national_energy_compact**: Ministry of Mines and Energy, Namibia (2025). Namibia National Energy Compact (Mission 300). Mission 300 Africa Energy Summit, Dar es Salaam (World Bank and African Development Bank). https://thedocs.worldbank.org/en/doc/8b7f99a2b9e318450063dc9d1009c669-0010012025/original/Namibia-National-Energy-Compact-Mission-300.pdf. Note: 2030 target confirmed by New Era (16 June 2025); 2040 deadline by The Brief (21 January 2025)
    - **un_world_population_prospects**: United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024. United Nations, DESA, Population Division. https://population.un.org/wpp/. Note: Namibia, total population on 1 July, estimates to 2023 and medium-variant projection after; values as republished by statisticstimes.com and worldometers.info
    - **ecb_domestic_consumption**: Electricity Control Board (2024). Electricity Supply Industry Statistical Bulletin 2022. Electricity Control Board, Namibia. https://www.ecb.org.na/wp-content/uploads/2024/02/ECB-Statistical-Bulletin-2022-draft-3.pdf. Note: Table 6 (domestic consumption) and Table 3 (domestic customers)
    - **nampower_demand**: NamPower (2025). NamPower annual reports and statistics 2019-2025. NamPower Integrated Annual Reports.. Note: compiled in the ZEN Namibia baseline workbook
    - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
    - **glcep**: Ministry of Mines and Energy, Namibia (2025). Geospatial Least-Cost Electrification Plan: cost of universal access. The Brief, 14 April 2025. https://thebrief.com.na/2025/04/namibia-electrifies-2634-households-in-two-years/. Note: Figures of the 2022 plan as reported by The Brief; the plan itself not checked
    - **bank_of_namibia**: Bank of Namibia (2026). Quarterly Bulletin: foreign exchange rates and consumer price index. Bank of Namibia Quarterly Bulletin (December 2024, March 2026). https://www.bon.com.na. Note: Annual averages computed from the monthly period averages; 2023 N$/EUR from the December 2024 bulletin, Table IV.J, p. 147; CPI from the March 2026 bulletin
    - **nsa_census**: Namibia Statistics Agency (2024). Namibia 2023 Population and Housing Census Main Report. Namibia Statistics Agency, Windhoek. https://census.nsanamibia.com/wp-content/uploads/2024/10/2023-Population-and-Housing-Census-Main-Report-28-Oct-2024.pdf. Note: Table 2.1 (population 2011 and 2023), Table 7.8 (households and main source of lighting: electricity from mains, solar energy); node: the region's model node (nodes.csv)
    - **manual_large_customers**: ZEN Namibia (2026). Electricity use of Namibia's largest mines. ZEN Namibia, data/raw_data/02-carrier/manual_large_customers/large_customers.csv.. Note: Compiled from Swakop Uranium (2024), Rossing (2023), Dundee Precious Metals (2022) and pv magazine (2024); some values derived or estimated (basis column)
  - **manual_real_gdp_growth**: ZEN Namibia (2026). Namibia real GDP growth. ZEN Namibia, data/raw_data/02-carrier/manual_gdp/real_gdp_growth.csv.. Note: Compiled from the Namibia Statistics Agency, World Bank and IMF (source column)
  - **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
  - **nirp**: Ministry of Mines and Energy, Namibia (2022). NIRP Review and Update 2022: load forecast. National Integrated Resource Plan (NIRP) 2022, as cited in the TMP (2023) least-cost study for Namibia. https://www.internationalrivers.org/wp-content/uploads/sites/86/2023/07/TMP-report-Namibia-2023.pdf. Note: 2.7% per year average growth of electricity demand 2021-2040
- **assumptions**: ZEN Namibia (2026). ZEN Namibia modelling assumptions. ZEN Namibia, data/raw_data/05-assumptions/zen_namibia_assumptions.csv.
- **manual_nodes**: ZEN Namibia (2026). ZEN Namibia nodes. ZEN Namibia, data/raw_data/01-energy_system/manual_nodes/nodes.csv.. Note: Namibian nodes group the administrative regions; coordinates of a main town