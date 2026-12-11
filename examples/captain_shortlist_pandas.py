"""Captain shortlist with pandas: the next gameweek's projections as a DataFrame, ranked by projected points and
by haul chance, plus value per £m. Free, no key.

Run: pip install pandas && python examples/captain_shortlist_pandas.py
"""
import pandas as pd

# The CSV endpoint loads straight into pandas: one row per player, FPL's element id in `id`.
df = pd.read_csv("https://fplcat.com/api/v1/projections?format=csv")

likely = df[df["start_chance"].fillna(0) >= 0.8]
print("Captain shortlist (likely starters, by projected points):")
print(likely.nlargest(10, "xp")[["name", "team", "price", "xp", "p_haul", "p_blank"]].to_string(index=False))

print("\nMost likely to haul (10+ points):")
print(likely.nlargest(10, "p_haul")[["name", "team", "xp", "p_haul"]].to_string(index=False))

df["xp_per_m"] = df["xp"] / df["price"]
print("\nBest value under £6.0m:")
print(df[df["price"] < 6.0].nlargest(10, "xp_per_m")[["name", "team", "position", "price", "xp"]].to_string(index=False))
