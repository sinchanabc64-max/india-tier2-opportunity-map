# India Tier-2 Opportunity Map

## Project Overview
This project analyses Indian districts to identify promising Tier-2 markets for consumer brand expansion.

## How to Run
Run from the repository root:

python generate_data.py

python code/part_a.py

## Data Fingerprint
- Demographics rows: 248
- Digital economy rows: 246
- Population 2011 total: 375457282
- Per capita income total: 20888529

## Data Cleaning Rules
1. Remove exact duplicate demographic rows.
2. Standardise state names and spelling variations.
3. Replace impossible literacy values above 100 with the valid median.
4. Fill missing internet and smartphone values using observed means.
5. Merge datasets using district_id.
6. Remove rows with zero 2021 population.
7. Calculate population growth percentage.
8. Analyse Tier-2 districts separately.

## Statistical Treatment
Calculate medians and means before replacing missing or invalid values.

## Outputs
Part A creates outputs/part_a_results.txt.
