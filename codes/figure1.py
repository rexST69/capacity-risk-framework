import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv("region_capacity_stress_enhanced.csv")

# Split data by category
high_stress = df[df["stress_tier"] == "High Stress"]
false_stable = df[df["false_stability_flag"] == True]
baseline = df[
    (df["stress_tier"] != "High Stress") &
    (df["false_stability_flag"] == False)
]

# Create figure
plt.figure(figsize=(8, 6))

# Plot baseline regions (background)
plt.scatter(
    baseline["VI"],
    baseline["mean_UPR"],
    alpha=0.4,
    label="Baseline / Stable",
)

# Plot high stress regions
plt.scatter(
    high_stress["VI"],
    high_stress["mean_UPR"],
    label="High Stress",
)

# --- FIX 2: Visual Dominance for False-Stable ---
# Make these points unmistakable with size and outline
plt.scatter(
    false_stable["VI"],
    false_stable["mean_UPR"],
    s=80,               # Increased size for visibility
    edgecolor="black",  # Black outline signals "Attention"
    label="False-Stable (Operational Surprise Risk)",
)

# --- FIX 1: Cap Axes (Focus on Decision-Relevant Range) ---
# Removes extreme outliers to focus on the operational cluster
plt.xlim(0, df["VI"].quantile(0.95))
plt.ylim(0, df["mean_UPR"].quantile(0.95))

# --- FIX 3: Soft Annotation ---
# Guides the eye to the specific risk cluster
plt.annotate(
    "Operational Surprise Risk\n(False-Stable Regions)",
    xy=(false_stable["VI"].median(), false_stable["mean_UPR"].median()),
    xytext=(false_stable["VI"].median()*1.3,
            false_stable["mean_UPR"].median()*1.5),
    arrowprops=dict(arrowstyle="->", color='black', lw=1),
    fontsize=9
)

# Labels
plt.xlabel("Volatility Index (VI)")
plt.ylabel("Mean Update Pressure Ratio (UPR)")

# Title
plt.title("Hidden Capacity Risk Outside High Stress Regions")

# Legend (simple, no frame)
plt.legend(frameon=False)

# Clean look
plt.tight_layout()

# Save high-resolution image for PDF
plt.savefig("Fig_1_Blind_Spot_Scatter.png", dpi=300)
plt.close()
