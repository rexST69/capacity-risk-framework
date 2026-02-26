df = pd.read_csv("region_capacity_stress_scores.csv")

tier_counts = (
    df["stress_tier"]
    .value_counts()
    .rename_axis("Stress Tier")
    .reset_index(name="Number of Regions")
)

total = tier_counts["Number of Regions"].sum()

tier_counts["Share of Total (%)"] = (
    tier_counts["Number of Regions"] / total * 100
).round(1)

# Ensure logical order
order = ["Low Stress", "Moderate Stress", "High Stress"]
tier_counts = tier_counts.set_index("Stress Tier").loc[order].reset_index()

tier_counts
