import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv(r"region_capacity_stress_enhanced.csv")

# Count typologies
typology_counts = df["stress_typology"].value_counts()

# Enforce narrative order
order = [
    "Baseline Stable",
    "Chronic Load",
    "Volatile Shock",
    "Compound Stress",
    "Transitional"
]

typology_counts = typology_counts.reindex(
    [t for t in order if t in typology_counts.index]
)

# Create figure
plt.figure(figsize=(8, 5))

bars = plt.barh(
    typology_counts.index,
    typology_counts.values
)

# --- FIX 2: Highlight Stress Regimes Subtly ---
# Differentiate "Baseline" from active risks (Compound/Volatile)
for bar, label in zip(bars, typology_counts.index):
    if label == "Baseline Stable":
        bar.set_alpha(0.35)  # Muted to reduce visual noise
    elif label == "Compound Stress":
        bar.set_color("#b22222")  # Dark red: Signal highest concern
    elif label == "Volatile Shock":
        bar.set_color("#ff8c00")  # Muted orange: Signal instability

# --- FIX 1: Compress X-Axis ---
# Tightens focus by removing unnecessary white space
plt.xlim(0, typology_counts.max() * 1.05)

# --- FIX 3: Interpretive Annotation ---
# Gentles guides the jury on the implication of the non-stable regions
plt.annotate(
    "Non-stable regions require\n differentiated administrative response",
    xy=(typology_counts.get("Volatile Shock", 0),
        "Volatile Shock"),  # Use .get() for safety
    xytext=(typology_counts.max() * 0.55, 2),  # Positioned in empty space
    arrowprops=dict(arrowstyle="->", color='black'),
    fontsize=10
)

# Labels
plt.xlabel("Number of Regions")
plt.title("Distribution of Regions by Operational Stress Typology")

# Clean look
plt.gca().invert_yaxis()
plt.tight_layout()

# Save
plt.savefig("Fig_2_Operational_Stress_Typology.png", dpi=300)
plt.close()
