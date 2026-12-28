import os
import sys
import pandas as pd

sys.path.insert(0, ".")

from helpers import (
    load_csv,
    drop_exact_duplicates,
    count_distinct,
    fmt
)

os.makedirs("outputs", exist_ok=True)

# 1. Load raw data
demo = load_csv("data/demographics_raw.csv")
econ = load_csv("data/digital_economy_raw.csv")

raw_demographic_rows = len(demo)
economy_rows = len(econ)

# 2. Drop exact duplicates
demo = drop_exact_duplicates(demo)

demographic_rows_after_dedupe = len(demo)
duplicate_rows = raw_demographic_rows - demographic_rows_after_dedupe

# 3. Count defects before replacement
distinct_state_spellings_before = count_distinct(demo["state"])

impossible_literacy = int((demo["literacy_pct"] > 100).sum())

zero_population_2021 = int((demo["population_2021"] == 0).sum())

blank_internet = int(econ["internet_users_pct"].isna().sum())

blank_smartphone = int(econ["smartphone_users_pct"].isna().sum())

# 4. Standardise state names
def standardise_state(value):
    value = value.strip().lower()

    synonyms = {
        "m.p.": "Madhya Pradesh",
        "u.p.": "Uttar Pradesh",
        "tamilnadu": "Tamil Nadu",
        "w. bengal": "West Bengal"
    }

    return synonyms.get(value, value.title())


demo["state"] = demo["state"].map(standardise_state)

distinct_state_after = count_distinct(demo["state"])

# 5. Replace impossible literacy values with valid median
median_valid_literacy = demo.loc[
    demo["literacy_pct"] <= 100, "literacy_pct"
].median()

demo.loc[
    demo["literacy_pct"] > 100, "literacy_pct"
] = median_valid_literacy

# 6. Fill blank digital indicators using observed means
mean_internet_observed = econ["internet_users_pct"].mean()

mean_smartphone_observed = econ["smartphone_users_pct"].mean()

econ["internet_users_pct"] = econ["internet_users_pct"].fillna(
    mean_internet_observed
)

econ["smartphone_users_pct"] = econ["smartphone_users_pct"].fillna(
    mean_smartphone_observed
)

# 7. Inner join
merged = pd.merge(
    demo,
    econ,
    on="district_id",
    how="inner"
)

inner_merge_rows = len(merged)

economy_only_rows = economy_rows - inner_merge_rows

# 8. Remove zero population records
merged = merged[merged["population_2021"] > 0].copy()

rows_after_dropping_zero_population = len(merged)

# 9. Calculate population growth
merged["growth_pct"] = (
    (merged["population_2021"] - merged["population_2011"])
    / merged["population_2011"]
) * 100

# 10. Count district tiers
districts_Tier_1 = int((merged["city_tier"] == "Tier-1").sum())

districts_Tier_2 = int((merged["city_tier"] == "Tier-2").sum())

districts_Tier_3 = int((merged["city_tier"] == "Tier-3").sum())

# 11. Tier-2 analysis
tier2 = merged[merged["city_tier"] == "Tier-2"]

tier2_mean_growth_pct = tier2["growth_pct"].mean()

tier2_mean_literacy_pct = tier2["literacy_pct"].mean()

tier2_mean_internet_pct = tier2["internet_users_pct"].mean()

tier2_mean_income_inr = tier2["per_capita_income_inr"].mean()

# 12. Save results in the exact required order
results = [
    ("raw_demographic_rows", raw_demographic_rows),
    ("duplicate_rows", duplicate_rows),
    ("demographic_rows_after_dedupe", demographic_rows_after_dedupe),
    ("distinct_state_spellings_before", distinct_state_spellings_before),
    ("distinct_state_after", distinct_state_after),
    ("impossible_literacy", impossible_literacy),
    ("zero_population_2021", zero_population_2021),
    ("median_valid_literacy", median_valid_literacy),
    ("blank_internet", blank_internet),
    ("blank_smartphone", blank_smartphone),
    ("mean_internet_observed", mean_internet_observed),
    ("mean_smartphone_observed", mean_smartphone_observed),
    ("economy_rows", economy_rows),
    ("inner_merge_rows", inner_merge_rows),
    ("economy_only_rows", economy_only_rows),
    ("rows_after_dropping_zero_population", rows_after_dropping_zero_population),
    ("districts_Tier_1", districts_Tier_1),
    ("districts_Tier_2", districts_Tier_2),
    ("districts_Tier_3", districts_Tier_3),
    ("tier2_mean_growth_pct", tier2_mean_growth_pct),
    ("tier2_mean_literacy_pct", tier2_mean_literacy_pct),
    ("tier2_mean_internet_pct", tier2_mean_internet_pct),
    ("tier2_mean_income_inr", tier2_mean_income_inr)
]

with open("outputs/part_a_results.txt", "w") as f:
    for key, value in results:
        f.write(f"{key}={fmt(value)}\n")

print("Part A completed successfully!")
print("Results saved to outputs/part_a_results.txt")
