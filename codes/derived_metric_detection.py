"""
PHASE 4: DERIVED METRICS LAYER
===============================
Purpose: 
1. Decompose CSS into component contributions (WHY)
2. Assign operational stress typologies (WHAT KIND)
3. Detect false stability patterns (WHAT COMES NEXT)

Input:
- region_capacity_stress_scores.csv
- region_month_metrics.csv

Output:
- region_capacity_stress_enhanced.csv
- false_stability_watchlist.csv
"""

import pandas as pd
import numpy as np

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_DIR = '/path/to/output/'
OUTPUT_DIR = '/path/to/output/'

# Fixed thresholds for typology classification
HIGH_Z = 1.0  # One standard deviation above mean

# Target months for trend analysis
MONTH_SEP = '2025-09'
MONTH_DEC = '2025-12'

# ============================================================================
# LOAD DATA
# ============================================================================

df_stress = pd.read_csv(INPUT_DIR + 'region_capacity_stress_scores.csv')
df_month = pd.read_csv(INPUT_DIR + 'region_month_metrics.csv')

print(f"Loaded {len(df_stress)} regions")
print(f"Loaded {len(df_month)} region-month records")

# ============================================================================
# COMPUTE Z-SCORES (for decomposition)
# ============================================================================

"""
Note: Z-scores are recomputed here for decomposition purposes.
CSS values from input file remain authoritative and unchanged.
"""


def compute_zscore(series):
    """Standard z-score normalization."""
    mean_val = series.mean()
    std_val = series.std()
    if std_val == 0:
        return pd.Series(0, index=series.index)
    return (series - mean_val) / std_val


df_stress['z_UPR'] = compute_zscore(df_stress['mean_UPR'])
df_stress['z_ULI'] = compute_zscore(df_stress['mean_ULI'])
df_stress['z_VI'] = compute_zscore(df_stress['VI'])

# ============================================================================
# LAYER 1: CSS DECOMPOSITION
# ============================================================================

"""
Decompose CSS into percentage contributions from each component.

Method:
1. Take absolute value of each z-score (contribution magnitude)
2. Sum absolute contributions
3. Compute percentage of total
4. Identify dominant driver via argmax
"""

# Step 1: Absolute contributions
df_stress['C_UPR'] = df_stress['z_UPR'].abs()
df_stress['C_ULI'] = df_stress['z_ULI'].abs()
df_stress['C_VI'] = df_stress['z_VI'].abs()
df_stress['C_TOTAL'] = (
    df_stress['C_UPR'] +
    df_stress['C_ULI'] +
    df_stress['C_VI']
)

# Step 2: Percentage contributions
df_stress['P_UPR'] = np.where(
    df_stress['C_TOTAL'] > 0,
    df_stress['C_UPR'] / df_stress['C_TOTAL'],
    0
)
df_stress['P_ULI'] = np.where(
    df_stress['C_TOTAL'] > 0,
    df_stress['C_ULI'] / df_stress['C_TOTAL'],
    0
)
df_stress['P_VI'] = np.where(
    df_stress['C_TOTAL'] > 0,
    df_stress['C_VI'] / df_stress['C_TOTAL'],
    0
)

# Step 3: Dominant driver (argmax)


def get_dominant_driver(row):
    """Identify which component contributes most to CSS."""
    drivers = {
        'UPR-driven': row['P_UPR'],
        'ULI-driven': row['P_ULI'],
        'VI-driven': row['P_VI']
    }
    return max(drivers, key=drivers.get)


df_stress['dominant_driver'] = df_stress.apply(get_dominant_driver, axis=1)

print("Layer 1 complete: CSS decomposition")

# ============================================================================
# LAYER 2: OPERATIONAL STRESS TYPOLOGY
# ============================================================================

"""
Assign operational pattern based on z-score combinations.

Classification Rules (evaluated in priority order):
1. Chronic Load: z_UPR ≥ HIGH_Z AND z_VI < HIGH_Z
   → Sustained update pressure without volatility
   
2. Volatile Shock: z_VI ≥ HIGH_Z AND z_UPR < HIGH_Z
   → High volatility without chronic load
   
3. Compound Stress: z_UPR ≥ HIGH_Z AND z_VI ≥ HIGH_Z
   → Both high pressure and high volatility (most severe)
   
4. Baseline Stable: z_UPR < HIGH_Z AND z_VI < HIGH_Z AND CSS < HIGH_Z
   → Normal operations across all dimensions
   
5. Transitional: All other cases
   → Moderate stress not fitting other patterns
"""


def assign_stress_typology(row):
    """Assign typology based on fixed threshold rules."""
    z_upr = row['z_UPR']
    z_vi = row['z_VI']
    css = row['CSS']

    # Priority 1: Chronic Load
    if z_upr >= HIGH_Z and z_vi < HIGH_Z:
        return 'Chronic Load'

    # Priority 2: Volatile Shock
    elif z_vi >= HIGH_Z and z_upr < HIGH_Z:
        return 'Volatile Shock'

    # Priority 3: Compound Stress
    elif z_upr >= HIGH_Z and z_vi >= HIGH_Z:
        return 'Compound Stress'

    # Priority 4: Baseline Stable
    elif z_upr < HIGH_Z and z_vi < HIGH_Z and css < HIGH_Z:
        return 'Baseline Stable'

    # Default: Transitional
    else:
        return 'Transitional'


df_stress['stress_typology'] = df_stress.apply(
    assign_stress_typology,
    axis=1
)

print("Layer 2 complete: Operational typology assignment")

# ============================================================================
# LAYER 3: FALSE STABILITY DETECTION
# ============================================================================

"""
Detect regions classified as Low/Moderate stress but showing transition risk.

Detection Logic:
1. Filter to Sep and Dec 2025 UPR values
2. Compute UPR trend (Dec - Sep)
3. Compute high volatility threshold (75th percentile of VI)
4. Flag regions where:
   - Current tier is Low or Moderate Stress, AND
   - VI ≥ high volatility threshold, AND
   - UPR trend > 0 (rising pressure)

Interpretation: These regions appear stable by current tier but may
be transitioning to higher stress due to rising pressure + volatility.
"""

# Step 1: Extract Sep and Dec UPR values
df_sep = df_month[df_month['year_month']
                  == MONTH_SEP][['region', 'UPR']].copy()
df_dec = df_month[df_month['year_month']
                  == MONTH_DEC][['region', 'UPR']].copy()

df_sep.rename(columns={'UPR': 'UPR_Sep'}, inplace=True)
df_dec.rename(columns={'UPR': 'UPR_Dec'}, inplace=True)

# Step 2: Merge to compute trend
df_trend = df_sep.merge(df_dec, on='region', how='inner')
df_trend['UPR_trend'] = df_trend['UPR_Dec'] - df_trend['UPR_Sep']

# Step 3: High volatility threshold
vi_high = df_stress['VI'].quantile(0.75)

print(f"High volatility threshold (p75): {vi_high:.2f}")

# Step 4: Merge trend back to main dataframe
df_stress = df_stress.merge(
    df_trend[['region', 'UPR_trend']],
    on='region',
    how='left'
)

# Step 5: Apply false stability detection rule


def detect_false_stability(row):
    """
    Flag regions with transition risk pattern.
    Returns True if all conditions met, False otherwise.
    """
    # Handle missing trend data
    if pd.isna(row['UPR_trend']):
        return False

    # Check conditions
    is_low_moderate = row['stress_tier'] in [
        'Low Stress',
        'Moderate Stress (Watchlist)'
    ]
    is_high_vol = row['VI'] >= vi_high
    is_rising = row['UPR_trend'] > 0

    return is_low_moderate and is_high_vol and is_rising


df_stress['false_stability_flag'] = df_stress.apply(
    detect_false_stability,
    axis=1
)

# Optional: Add reason field
df_stress['false_stability_reason'] = np.where(
    df_stress['false_stability_flag'],
    "Rising UPR with high volatility",
    ""
)

false_stable_count = df_stress['false_stability_flag'].sum()
print(f"False stability flags: {false_stable_count} regions")
print("Layer 3 complete: False stability detection")

# ============================================================================
# SAVE ENHANCED OUTPUT
# ============================================================================

output_cols = [
    # Original columns
    'region', 'mean_UPR', 'mean_ULI', 'VI', 'CSS', 'stress_tier',
    'total_enrolments_sep_dec', 'total_updates_sep_dec',
    # Derived columns
    'P_UPR', 'P_ULI', 'P_VI',
    'dominant_driver',
    'stress_typology',
    'UPR_trend',
    'false_stability_flag',
    'false_stability_reason'
]

df_output = df_stress[output_cols].copy()

df_output.to_csv(
    OUTPUT_DIR + 'region_capacity_stress_enhanced.csv',
    index=False
)

print(f"Saved: region_capacity_stress_enhanced.csv ({len(df_output)} regions)")

# ============================================================================
# SAVE FALSE STABILITY WATCHLIST
# ============================================================================

df_watchlist = df_stress[df_stress['false_stability_flag'] == True].copy()

watchlist_cols = [
    'region',
    'stress_tier',
    'stress_typology',
    'dominant_driver',
    'UPR_trend',
    'VI',
    'CSS'
]

df_watchlist = df_watchlist[watchlist_cols].sort_values(
    'UPR_trend',
    ascending=False
)

df_watchlist.to_csv(
    OUTPUT_DIR + 'false_stability_watchlist.csv',
    index=False
)

print(f"Saved: false_stability_watchlist.csv ({len(df_watchlist)} regions)")
print("\nPhase 4 complete. All derived metrics computed.")
