import os
import sys
import pandas as pd

sys.path.insert(0, ".")

from helpers import load_csv, drop_exact_duplicates, count_distinct, fmt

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

# Fill missing economy indicators
mean_internet = econ["internet_users_pct"].mean()
mean_smartphone = econ["smartphone_users_pct"].mean()

econ["internet_users_pct"] = econ["internet_users_pct"].fillna(mean_internet)
econ["smartphone_users_pct"] = econ["smartphone_users_pct"].fillna(mean_smartphone)

# Merge datasets
df = pd.merge(demo, econ, on="district_id", how="inner")
df = df[df["population_2021"] > 0].copy()

df["growth_pct"] = (
    (df["population_2021"] - df["population_2011"])
    / df["population_2011"] * 100
)

tier2 = df[df["city_tier"] == "Tier-2"].copy()

# Standardise the three scoring criteria
criteria = ["growth_pct", "literacy_pct", "internet_users_pct"]

for col in criteria:
    tier2[col.replace("_pct", "").replace("internet_users", "internet")] = 
        (tier2[col] - tier2[col].mean()) / tier2[col].std()
    )

tier2["score"] = (
    0.40 * tier2["z_growth"]
    + 0.30 * tier2["z_literacy"]
    + 0.30 * tier2["z_internet"]
)

# Base top ten
tier2 = tier2.sort_values("score", ascending=False)

base_top10 = tier2.head(10).copy()
base_ids = set(base_top10["district_id"])

base_top10[
    ["district_id", "state", "district",
     "z_growth", "z_literacy", "z_internet", "score"]
].to_csv(
    "outputs/part_c_top10.csv",
    index=False,
    float_format="%.4f"
)

# Alternative weight sets
weight_sets = {
    "growth": (0.60, 0.20, 0.20),
    "literacy": (0.20, 0.50, 0.30),
    "digital": (0.25, 0.25, 0.50)
}

overlaps = {}
alternative_top10_ids = {}

for name, weights in weight_sets.items():
    alt_score = (
        weights[0] * tier2["z_growth"]
        + weights[1] * tier2["z_literacy"]
        + weights[2] * tier2["z_internet"]
    )

    alt_top10 = tier2.loc[alt_score.sort_values(ascending=False).index].head(10)
    alt_ids = set(alt_top10["district_id"])

    alternative_top10_ids[name] = alt_ids
    overlaps[name] = len(base_ids.intersection(alt_ids))

# Stable districts appear in all four top tens
stable_ids = base_ids.intersection(
    alternative_top10_ids["growth"],
    alternative_top10_ids["literacy"],
    alternative_top10_ids["digital"]
)

stable_ids = sorted(stable_ids)

# Results
rank1 = base_top10.iloc[0]
rank2 = base_top10.iloc[1]
rank3 = base_top10.iloc[2]
rank10 = base_top10.iloc[9]
rank11 = tier2.iloc[10]

results = [
    ("rank_1_district_id", rank1["district_id"]),
    ("rank_1_score", rank1["score"]),
    ("rank_2_district_id", rank2["district_id"]),
    ("rank_2_score", rank2["score"]),
    ("rank_3_district_id", rank3["district_id"]),
    ("rank_3_score", rank3["score"]),
    ("rank_10_district_id", rank10["district_id"]),
    ("rank_10_score", rank10["score"]),
    ("rank_11_score", rank11["score"]),
    ("overlap_with_base_growth", overlaps["growth"]),
    ("overlap_with_base_literacy", overlaps["literacy"]),
    ("overlap_with_base_digital", overlaps["digital"]),
    ("stable_in_all_four_count", len(stable_ids)),
    ("stable_in_all_four_ids", "; ".join(map(str, stable_ids)) if stable_ids else "none"),
    ("top10_states_distinct", count_distinct(base_top10["state"]))
]

with open("outputs/part_c_results.txt", "w") as f:
    for key, value in results:
        f.write(f"{key}={fmt(value)}\n")

print("Part C completed successfully!")
