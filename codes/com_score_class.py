"""
PHASE 3: COMPOSITE SCORE AND STRESS TIER CLASSIFICATION
========================================================
Purpose: Compute Capacity Stress Score (CSS) and assign stress tiers

Input:
- region_metrics_intermediate.csv

Output:
- region_capacity_stress_scores.csv
"""

import pandas as pd
import numpy as np

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_DIR = '/path/to/output/'
OUTPUT_DIR = '/path/to/output/'

# ============================================================================
# LOAD REGION METRICS
# ============================================================================

region_metrics = pd.read_csv(INPUT_DIR + 'region_metrics_intermediate.csv')

print(f"Loaded region metrics: {len(region_metrics)} regions")

# ============================================================================
# Z-SCORE NORMALIZATION
# ============================================================================


def z_score_normalize(series):
    """
    Compute z-score normalization: (x - mean) / std

    Returns series of zeros if std = 0
    """
    mean_val = series.mean()
    std_val = series.std()

    if std_val == 0:
        return pd.Series(0, index=series.index)

    return (series - mean_val) / std_val

# ============================================================================
# COMPUTE Z-SCORES FOR EACH METRIC
# ============================================================================


region_metrics['z_UPR'] = z_score_normalize(region_metrics['mean_UPR'])
region_metrics['z_ULI'] = z_score_normalize(region_metrics['mean_ULI'])
region_metrics['z_VI'] = z_score_normalize(region_metrics['VI'])

print("Z-scores computed for UPR, ULI, VI")

# ============================================================================
# CAPACITY STRESS SCORE (CSS)
# ============================================================================

"""
CSS = z(UPR) + z(ULI) + z(VI)

Method: Simple additive composite with equal weights (1:1:1)
Rationale: All three dimensions contribute equally to system stress
"""

region_metrics['CSS'] = (
    region_metrics['z_UPR'] +
    region_metrics['z_ULI'] +
    region_metrics['z_VI']
)

print(f"CSS computed for {len(region_metrics)} regions")
print(
    f"CSS range: [{region_metrics['CSS'].min():.2f}, {region_metrics['CSS'].max():.2f}]")

# ============================================================================
# STRESS TIER CLASSIFICATION
# ============================================================================

"""
Classification Method: Percentile-based thresholds

Rationale: Conservative classification using data distribution
- Low Stress: Bottom 60% (CSS < p60)
- Moderate Stress: 60th-85th percentile (p60 ≤ CSS < p85)
- High Stress: Top 15% (CSS ≥ p85)

This approach ensures:
1. Only truly extreme regions are flagged as high stress
2. Moderate tier captures emerging concerns
3. Low tier represents baseline operations
"""

# Calculate percentile thresholds
p60 = region_metrics['CSS'].quantile(0.60)
p85 = region_metrics['CSS'].quantile(0.85)

print(f"Thresholds: p60 = {p60:.3f}, p85 = {p85:.3f}")


def classify_stress_tier(css_value):
    """
    Assign stress tier based on CSS value and percentile thresholds.
    """
    if css_value < p60:
        return 'Low Stress'
    elif css_value < p85:
        return 'Moderate Stress (Watchlist)'
    else:
        return 'High Stress (Priority Attention)'


region_metrics['stress_tier'] = region_metrics['CSS'].apply(
    classify_stress_tier)

# ============================================================================
# CLASSIFICATION SUMMARY
# ============================================================================

tier_counts = region_metrics['stress_tier'].value_counts()

print("\nStress Tier Distribution:")
for tier in ['Low Stress', 'Moderate Stress (Watchlist)', 'High Stress (Priority Attention)']:
    count = tier_counts.get(tier, 0)
    pct = (count / len(region_metrics)) * 100
    print(f"  {tier}: {count} regions ({pct:.1f}%)")

# ============================================================================
# SAVE OUTPUT
# ============================================================================

output_columns = [
    'region',
    'mean_UPR',
    'mean_ULI',
    'VI',
    'CSS',
    'stress_tier',
    'total_enrolments_sep_dec',
    'total_updates_sep_dec'
]

region_output = region_metrics[output_columns].sort_values(
    'CSS', ascending=False)

region_output.to_csv(
    OUTPUT_DIR + 'region_capacity_stress_scores.csv',
    index=False
)

print(
    f"\nSaved: region_capacity_stress_scores.csv ({len(region_output)} regions)")

# ============================================================================
# PRIORITY WATCHLIST
# ============================================================================

# Extract high and moderate stress regions for monitoring
watchlist = region_output[
    region_output['stress_tier'].isin([
        'High Stress (Priority Attention)',
        'Moderate Stress (Watchlist)'
    ])
].copy()

watchlist.to_csv(
    OUTPUT_DIR + 'priority_watchlist.csv',
    index=False
)

print(f"Saved: priority_watchlist.csv ({len(watchlist)} regions)")
print("\nPhase 3 complete.")
