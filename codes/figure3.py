import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load data
try:
    df = pd.read_csv("region_capacity_stress_enhanced.csv")
except FileNotFoundError:
    print("Error: Input file not found.")
    exit()

# ---------------------------------------------------------
# 1. PREPARATION & LOGIC
# ---------------------------------------------------------

# RENAME Metric Columns (P_ULI -> P_DAF) for display
if "P_DAF" not in df.columns and "P_ULI" in df.columns:
    df.rename(columns={"P_ULI": "P_DAF"}, inplace=True)

# Select Target Regions: High Stress OR False Stable
target_mask = (
    (df["stress_tier"].astype(str).str.contains("High Stress")) |
    (df["false_stability_flag"] == True)
)

diag_df = df[target_mask].copy()

# Create a 'Type' label for grouping
diag_df["Type"] = np.where(
    diag_df["stress_tier"].astype(str).str.contains("High Stress"),
    "High Stress",
    "False-Stable (Hidden Risk)"
)

# Sort Logic: Group by Type first, then by Severity (CSS)
diag_df = diag_df.sort_values(
    by=["Type", "CSS"],
    ascending=[True, False]
)

# Limit to Top N for readability
N = 30
if len(diag_df) > N:
    diag_df = diag_df.head(N)

# Define columns to plot: USE PERCENTAGE CONTRIBUTIONS
cols_to_plot = ["P_UPR", "P_DAF", "P_VI"]
col_labels = ["Pressure\n(UPR)", "Continuity\n(DAF)", "Volatility\n(VI)"]

# Handle missing P_ columns (Fallback calculation)
if not set(cols_to_plot).issubset(df.columns):
    print("Warning: P_ columns missing. Using simple normalization of Z-scores.")
    z_cols = ["z_UPR", "z_DAF", "z_VI"] if "z_DAF" in df.columns else [
        "z_UPR", "z_ULI", "z_VI"]
    temp_z = df[z_cols].abs()
    temp_sum = temp_z.sum(axis=1)
    diag_df[cols_to_plot[0]] = df[z_cols[0]].abs() / temp_sum
    diag_df[cols_to_plot[1]] = df[z_cols[1]].abs() / temp_sum
    diag_df[cols_to_plot[2]] = df[z_cols[2]].abs() / temp_sum

matrix = diag_df[cols_to_plot].values

# ---------------------------------------------------------
# 2. VISUALIZATION
# ---------------------------------------------------------

plt.figure(figsize=(8, len(diag_df) * 0.45 + 2))

# Create Heatmap
im = plt.imshow(
    matrix,
    aspect="auto",
    cmap="OrRd",
    interpolation="nearest",
    vmin=0,
    vmax=1.0
)

# Axis Configuration
plt.xticks(ticks=np.arange(len(cols_to_plot)),
           labels=col_labels, fontsize=10, fontweight='bold')
plt.yticks(ticks=np.arange(len(diag_df)), labels=diag_df["region"], fontsize=9)

# Add Annotations (Values inside cells)
for i in range(len(diag_df)):
    for j in range(len(cols_to_plot)):
        val = matrix[i, j]
        # Text color: white if darker red, black if lighter
        text_color = "white" if val > 0.5 else "black"
        plt.text(
            j, i, f"{val:.2f}",  # Enforced 2-decimal precision
            ha="center", va="center",
            color=text_color, fontsize=8
        )

# Add Group Separator Line
unique_types = diag_df["Type"].unique()
if len(unique_types) > 1:
    switch_idx = diag_df[diag_df["Type"] == unique_types[1]].index
    switch_pos = np.where(diag_df.index == switch_idx[0])[0][0]
    plt.axhline(y=switch_pos - 0.5, color="black", linewidth=2, linestyle="--")

    # Add text labels for groups
    plt.text(2.6, switch_pos/2 - 0.5,
             unique_types[0], rotation=90, va='center', fontweight='bold')
    plt.text(2.6, switch_pos + (len(diag_df)-switch_pos)/2 - 0.5,
             unique_types[1], rotation=90, va='center', fontweight='bold')

# UPDATED TITLE (Shorter & Cleaner)
plt.title("Diagnostic View: Relative Contribution of Stress Drivers",
          pad=20, fontweight='bold')
plt.xlabel("Stress Drivers (Normalized Contribution)")

# Colorbar
cbar = plt.colorbar(im, fraction=0.05, pad=0.08)
cbar.set_label("Relative Contribution to CSS (0.0 - 1.0)")

plt.tight_layout()
plt.savefig("Fig_D1_Stress_Driver_Heatmap.png", dpi=300, bbox_inches='tight')
plt.close()

print("Diagnostic Heatmap generated: Fig_D1_Stress_Driver_Heatmap.png")
