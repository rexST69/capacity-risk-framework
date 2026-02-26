import pandas as pd
import os

print("="*60)
print("STARTING TABLE GENERATION PIPELINE")
print("="*60)

# ----------------------------------------------------------------------------
# CONFIGURATION
# ----------------------------------------------------------------------------
# Files required in the current directory:
# 1. region_capacity_stress_enhanced.csv
# 2. region_capacity_stress_scores.csv
# 3. false_stability_watchlist.csv

# ----------------------------------------------------------------------------
# TABLE 1: METRIC SUMMARY
# ----------------------------------------------------------------------------
print("\n... Generating Table 1 (Metric Summary)")

try:
    df_enhanced = pd.read_csv("region_capacity_stress_enhanced.csv")

    metrics = {
        "UPR": "mean_UPR",
        "ULI": "mean_ULI",
        "VI": "VI",
        "CSS": "CSS"
    }

    summary_rows = []

    for name, col in metrics.items():
        summary_rows.append({
            "Metric": name,
            "Minimum": df_enhanced[col].min(),
            "Median": df_enhanced[col].median(),
            "75th Percentile": df_enhanced[col].quantile(0.75),
            "90th Percentile": df_enhanced[col].quantile(0.90),
            "Maximum": df_enhanced[col].max()
        })

    table_1 = pd.DataFrame(summary_rows)
    # Rounding for cleanliness
    table_1.iloc[:, 1:] = table_1.iloc[:, 1:].round(3)

    # Save and Print
    table_1.to_csv("Table_1_Metric_Summary.csv", index=False)
    print(table_1.to_string(index=False))
    print("-> Saved: Table_1_Metric_Summary.csv")

except FileNotFoundError:
    print("ERROR: Could not find 'region_capacity_stress_enhanced.csv'")

# ----------------------------------------------------------------------------
# TABLE 2: STRESS TIER DISTRIBUTION
# ----------------------------------------------------------------------------
print("\n... Generating Table 2 (Stress Tiers)")

try:
    # Using 'scores' file as per original script, though 'enhanced' would also work
    df_scores = pd.read_csv("region_capacity_stress_scores.csv")

    tier_counts = (
        df_scores["stress_tier"]
        .value_counts()
        .rename_axis("Stress Tier")
        .reset_index(name="Number of Regions")
    )

    total_regions = tier_counts["Number of Regions"].sum()

    tier_counts["Share of Total (%)"] = (
        tier_counts["Number of Regions"] / total_regions * 100
    ).round(1)

    # FIX: Correct names to match the pipeline output
    tier_order = [
        "Low Stress",
        "Moderate Stress (Watchlist)",
        "High Stress (Priority Attention)"
    ]

    # FIX: Reindex to ensure order and handle missing tiers gracefully
    table_2 = (
        tier_counts
        .set_index("Stress Tier")
        .reindex(tier_order)
        .fillna(0)
        .reset_index()
    )

    # Save and Print
    table_2.to_csv("Table_2_Stress_Tiers.csv", index=False)
    print(table_2.to_string(index=False))
    print("-> Saved: Table_2_Stress_Tiers.csv")

except FileNotFoundError:
    print("ERROR: Could not find 'region_capacity_stress_scores.csv'")

# ----------------------------------------------------------------------------
# TABLE 3: TYPOLOGY DISTRIBUTION
# ----------------------------------------------------------------------------
print("\n... Generating Table 3 (Typologies)")

try:
    # df_enhanced is already loaded from Table 1 block
    typology_counts = (
        df_enhanced["stress_typology"]
        .value_counts()
        .rename_axis("Stress Typology")
        .reset_index(name="Number of Regions")
    )

    total_regions = typology_counts["Number of Regions"].sum()

    typology_counts["Share of Total (%)"] = (
        typology_counts["Number of Regions"] / total_regions * 100
    ).round(1)

    typology_order = [
        "Baseline Stable",
        "Chronic Load",
        "Volatile Shock",
        "Compound Stress",
        "Transitional"
    ]

    # FIX: Reindex to prevent crash if a specific typology count is 0
    table_3 = (
        typology_counts
        .set_index("Stress Typology")
        .reindex(typology_order)
        .fillna(0)
        .reset_index()
    )

    # Save and Print
    table_3.to_csv("Table_3_Typologies.csv", index=False)
    print(table_3.to_string(index=False))
    print("-> Saved: Table_3_Typologies.csv")

except Exception as e:
    print(f"ERROR generating Table 3: {e}")

# ----------------------------------------------------------------------------
# TABLE 4: OVERALL RISK SUMMARY
# ----------------------------------------------------------------------------
print("\n... Generating Table 4 (Risk Summary)")

try:
    df_watchlist = pd.read_csv("false_stability_watchlist.csv")

    # FIX: Calculate High Stress from the full dataset, not the watchlist
    # This prevents double counting or inflating the 'High Stress' numbers
    high_stress_count = df_enhanced[
        df_enhanced["stress_tier"] == "High Stress (Priority Attention)"
    ].shape[0]

    false_stable_count = df_watchlist["region"].nunique()

    table_4 = pd.DataFrame({
        "Category": [
            "High Stress Regions",
            "False-Stable Regions (Hidden Risk)",
            "Total Regions Requiring Attention"
        ],
        "Number of Regions": [
            high_stress_count,
            false_stable_count,
            high_stress_count + false_stable_count
        ]
    })

    # Save and Print
    table_4.to_csv("Table_4_Risk_Summary.csv", index=False)
    print(table_4.to_string(index=False))
    print("-> Saved: Table_4_Risk_Summary.csv")

except FileNotFoundError:
    print("ERROR: Could not find 'false_stability_watchlist.csv'")

print("\n" + "="*60)
print("PIPELINE COMPLETE")
print("All tables saved to CSV.")
print("="*60)
