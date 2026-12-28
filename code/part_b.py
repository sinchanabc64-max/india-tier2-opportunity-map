import os
import sys
import pandas as pd

sys.path.insert(0, ".")

from helpers import load_csv, drop_exact_duplicates, fmt

os.makedirs("outputs", exist_ok=True)

# Load raw data
demo = load_csv("data/demographics_raw.csv")
econ = load_csv("data/digital_economy_raw.csv")

# Clean demographic data
demo = drop_exact_duplicates(demo)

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

median_valid_literacy = demo.loc[
    demo["literacy_pct"] <= 100, "literacy_pct"
].median()

demo.loc[demo["literacy_pct"] > 100, "literacy_pct"] = median_valid_literacy

# Fill missing economy indicators using original observed means
mean_internet = econ["internet_users_pct"].mean()
mean_smartphone = econ["smartphone_users_pct"].mean()

econ["internet_users_pct"] = econ["internet_users_pct"].fillna(mean_internet)
econ["smartphone_users_pct"] = econ["smartphone_users_pct"].fillna(mean_smartphone)

# Join and create cleaned Tier-2 pool
df = pd.merge(demo, econ, on="district_id", how="inner")
df = df[df["population_2021"] > 0].copy()

df["growth_pct"] = (
    (df["population_2021"] - df["population_2011"])
    / df["population_2011"] * 100
)

tier2 = df[df["city_tier"] == "Tier-2"].copy()

# B.1 State-level table
state_table = tier2.groupby("state").agg(
    districts=("district_id", "count"),
    mean_growth_pct=("growth_pct", "mean"),
    mean_literacy_pct=("literacy_pct", "mean"),
    mean_internet_pct=("internet_users_pct", "mean")
).reset_index()

state_table = state_table.sort_values(
    "mean_growth_pct", ascending=False
)

state_table.to_csv("outputs/part_b_state_table.csv", index=False)

top_growth = state_table.loc[state_table["mean_growth_pct"].idxmax()]
top_literacy = state_table.loc[state_table["mean_literacy_pct"].idxmax()]
top_internet = state_table.loc[state_table["mean_internet_pct"].idxmax()]

# B.2 Correlation analysis
indicators = [
    "growth_pct",
    "literacy_pct",
    "internet_users_pct",
    "per_capita_income_inr"
]

corr = tier2[indicators].corr()

corr.to_csv("outputs/part_b_correlation.csv", index_label="indicator")

pairs = []
for i in range(len(indicators)):
    for j in range(i + 1, len(indicators)):
        value = corr.iloc[i, j]
        if abs(value) > 0.70:
            pairs.append(indicators[i] + " & " + indicators[j])

pairs_text = "; ".join(pairs) if pairs else "none"

# Required results in exact order
results = [
    ("state_count_tier2", len(state_table)),
    ("top_state_by_growth", top_growth["state"]),
    ("top_state_growth_pct", top_growth["mean_growth_pct"]),
    ("top_state_by_literacy", top_literacy["state"]),
    ("top_state_literacy_pct", top_literacy["mean_literacy_pct"]),
    ("top_state_by_internet", top_internet["state"]),
    ("top_state_internet_pct", top_internet["mean_internet_pct"]),
    ("corr_growth_literacy", corr.loc["growth_pct", "literacy_pct"]),
    ("corr_growth_internet", corr.loc["growth_pct", "internet_users_pct"]),
    ("corr_literacy_internet", corr.loc["literacy_pct", "internet_users_pct"]),
    ("corr_internet_income", corr.loc["internet_users_pct", "per_capita_income_inr"]),
    ("corr_literacy_income", corr.loc["literacy_pct", "per_capita_income_inr"]),
    ("pairs_above_0_70", pairs_text),
    ("pairs_above_0_70_count", len(pairs))
]

with open("outputs/part_b_results.txt", "w") as f:
    for key, value in results:
        f.write(f"{key}={fmt(value)}\n")

print("Part B completed successfully!")
