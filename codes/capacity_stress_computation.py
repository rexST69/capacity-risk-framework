"""
UIDAI Aadhaar Data Hackathon - Capacity Stress Score Computation

Purpose: Compute regional administrative capacity stress signals using 
         enrolment and update transaction patterns.

This is NOT:
- A ranking system
- A performance evaluation
- A citizen behavior study

This IS:
- A system-level stress detection exercise
- A governance-oriented, explainable analytics framework
- An operational decision-support tool

Author: Team Submission
Date: January 2026
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION AND CONSTANTS
# ============================================================================

# Primary analysis window (stable data period)
PRIMARY_MONTHS = ['2025-09', '2025-10', '2025-11', '2025-12']

# Excluded month (system transition/anomaly period)
EXCLUDED_MONTH = '2025-08'

# Ramp-up months (computed but flagged as non-stable)
RAMPUP_MONTHS = ['2025-03', '2025-04', '2025-05', '2025-06', '2025-07']

# ============================================================================
# DATA LOADING
# ============================================================================

print("="*80)
print("CAPACITY STRESS SCORE COMPUTATION - UIDAI HACKATHON 2026")
print("="*80)
print()

print("STEP 1: Loading canonical aggregated datasets...")
print("-"*80)

# Load the three authoritative tables
enrolment_df = pd.read_csv('/mnt/project/enrolment_summary.csv')
demographic_df = pd.read_csv('/mnt/project/demographic_summary.csv')
biometric_df = pd.read_csv('/mnt/project/biometric_summary.csv')

print(f"✓ Enrolment data loaded: {len(enrolment_df)} records")
print(f"✓ Demographic updates loaded: {len(demographic_df)} records")
print(f"✓ Biometric updates loaded: {len(biometric_df)} records")
print()

# ============================================================================
# DATA VALIDATION
# ============================================================================

print("STEP 2: Validating data structure and temporal coverage...")
print("-"*80)

# Check for August 2025 presence
aug_enrol = enrolment_df[enrolment_df['year_month'] == EXCLUDED_MONTH]
aug_demo = demographic_df[demographic_df['year_month'] == EXCLUDED_MONTH]
aug_bio = biometric_df[biometric_df['year_month'] == EXCLUDED_MONTH]

print(f"August 2025 records found:")
print(f"  - Enrolment: {len(aug_enrol)}")
print(f"  - Demographic: {len(aug_demo)}")
print(f"  - Biometric: {len(aug_bio)}")
print(f"  → These will be EXCLUDED from all calculations")
print()

# Check temporal coverage
all_months_enrol = sorted(enrolment_df['year_month'].unique())
all_months_demo = sorted(demographic_df['year_month'].unique())
all_months_bio = sorted(biometric_df['year_month'].unique())

print(f"Temporal coverage:")
print(f"  - Enrolment: {all_months_enrol}")
print(f"  - Demographic: {all_months_demo}")
print(f"  - Biometric: {all_months_bio}")
print()

# ============================================================================
# METRIC 1: UPDATE PRESSURE RATIO (UPR)
# ============================================================================

print("STEP 3: Computing Update Pressure Ratio (UPR)...")
print("-"*80)
print("Definition: UPR = (Total Demographic + Total Biometric) / (Total Enrolments + 1)")
print("Purpose: Proxy for system maintenance load relative to onboarding activity")
print()

# Merge all three datasets by region and year_month
merged_df = enrolment_df.merge(
    demographic_df, 
    on=['region', 'year_month'], 
    how='outer'
).merge(
    biometric_df, 
    on=['region', 'year_month'], 
    how='outer'
)

# Fill NaN with 0 (regions with no activity in that category for that month)
merged_df['total_enrolments'] = merged_df['total_enrolments'].fillna(0)
merged_df['total_demographic_updates'] = merged_df['total_demographic_updates'].fillna(0)
merged_df['total_biometric_updates'] = merged_df['total_biometric_updates'].fillna(0)

# Exclude August 2025
merged_df = merged_df[merged_df['year_month'] != EXCLUDED_MONTH].copy()

# Calculate total updates
merged_df['total_updates'] = (
    merged_df['total_demographic_updates'] + 
    merged_df['total_biometric_updates']
)

# Calculate UPR
merged_df['UPR'] = merged_df['total_updates'] / (merged_df['total_enrolments'] + 1)

print(f"✓ UPR computed for {len(merged_df)} region-month combinations")
print(f"✓ August 2025 excluded: {EXCLUDED_MONTH not in merged_df['year_month'].values}")
print()

# ============================================================================
# FILTER TO PRIMARY ANALYSIS WINDOW
# ============================================================================

print("STEP 4: Filtering to primary analysis window...")
print("-"*80)
print("Primary window: Sep-Dec 2025")
print()

# Filter to primary analysis window
primary_df = merged_df[merged_df['year_month'].isin(PRIMARY_MONTHS)].copy()

print(f"✓ Primary window records: {len(primary_df)}")
print()

# ============================================================================
# METRIC 2: UPDATE LOAD INTENSITY (ULI) - REGION LEVEL
# ============================================================================

print("STEP 5: Computing Update Load Intensity (ULI) at region level...")
print("-"*80)
print("Definition: ULI = Total Updates / Mean Updates (per region)")
print("Purpose: Detect regions with unusually high maintenance burden vs. baseline")
print()

# This metric is computed at the region level, not month level
# ULI will be calculated after aggregation
print(f"✓ ULI will be computed after regional aggregation")
print()

# ============================================================================
# METRIC 3: VOLATILITY INDEX (VI)
# ============================================================================

print("STEP 6: Computing Volatility Index (VI)...")
print("-"*80)
print("Definition: VI = Standard deviation of monthly total updates (per region)")
print("Purpose: Detect instability and unpredictable system load")
print()

# Use only primary months for VI calculation
volatility_df = primary_df.groupby('region')['total_updates'].std().reset_index()
volatility_df.columns = ['region', 'VI']

# Fill NaN (regions with only 1 month of data) with 0
volatility_df['VI'] = volatility_df['VI'].fillna(0)

print(f"✓ VI computed for {len(volatility_df)} regions")
print(f"✓ Calculation window: Sep-Dec 2025 only")
print()

# ============================================================================
# AGGREGATE METRICS BY REGION (PRIMARY WINDOW ONLY)
# ============================================================================

print("STEP 7: Aggregating metrics by region (Sep-Dec 2025)...")
print("-"*80)

# Calculate region-level averages for primary window
region_metrics = primary_df.groupby('region').agg({
    'UPR': 'mean',
    'total_enrolments': 'sum',
    'total_updates': 'sum'
}).reset_index()

region_metrics.columns = [
    'region', 'mean_UPR',
    'total_enrolments_sep_dec', 'total_updates_sep_dec'
]

# Calculate mean updates per region for ULI baseline
region_mean_updates = primary_df.groupby('region')['total_updates'].mean().reset_index()
region_mean_updates.columns = ['region', 'baseline_mean_updates']

# Merge mean updates
region_metrics = region_metrics.merge(region_mean_updates, on='region', how='left')

# Calculate ULI at region level
# For each region: average total updates / mean updates across Sep-Dec
region_metrics['mean_ULI'] = (
    region_metrics['total_updates_sep_dec'] / 4
) / region_metrics['baseline_mean_updates']

# Handle division by zero
region_metrics.loc[region_metrics['baseline_mean_updates'] == 0, 'mean_ULI'] = 0

# Merge VI
region_metrics = region_metrics.merge(volatility_df, on='region', how='left')

print(f"✓ Regional aggregation complete: {len(region_metrics)} regions")
print()

# ============================================================================
# COMPOSITE METRIC: CAPACITY STRESS SCORE (CSS)
# ============================================================================

print("STEP 8: Computing Capacity Stress Score (CSS)...")
print("-"*80)
print("Method: Z-score normalization of UPR, ULI, and VI")
print("Formula: CSS = z(UPR) + z(ULI) + z(VI)")
print("Weights: Equal (1:1:1)")
print()

# Z-score normalization function
def z_score_normalize(series):
    """Compute z-score normalization"""
    mean = series.mean()
    std = series.std()
    if std == 0:
        return pd.Series(0, index=series.index)
    return (series - mean) / std

# Compute z-scores
region_metrics['z_UPR'] = z_score_normalize(region_metrics['mean_UPR'])
region_metrics['z_ULI'] = z_score_normalize(region_metrics['mean_ULI'])
region_metrics['z_VI'] = z_score_normalize(region_metrics['VI'])

# Compute CSS
region_metrics['CSS'] = (
    region_metrics['z_UPR'] + 
    region_metrics['z_ULI'] + 
    region_metrics['z_VI']
)

print(f"✓ CSS computed for {len(region_metrics)} regions")
print(f"✓ Normalization method: Z-score")
print()

# ============================================================================
# STRESS CLASSIFICATION
# ============================================================================

print("STEP 9: Classifying regions into stress tiers...")
print("-"*80)
print("Method: Percentile-based thresholds")
print("Rationale: Conservative classification using data distribution")
print()

# Use percentile-based classification
# Conservative approach: 
# - Low Stress: Bottom 60%
# - Moderate Stress: 60th-85th percentile
# - High Stress: Top 15%

p60 = region_metrics['CSS'].quantile(0.60)
p85 = region_metrics['CSS'].quantile(0.85)

def classify_stress(css_value):
    """Classify stress tier based on CSS value"""
    if css_value < p60:
        return 'Low Stress'
    elif css_value < p85:
        return 'Moderate Stress (Watchlist)'
    else:
        return 'High Stress (Priority Attention)'

region_metrics['stress_tier'] = region_metrics['CSS'].apply(classify_stress)

# Count by tier
tier_counts = region_metrics['stress_tier'].value_counts()

print(f"Classification thresholds:")
print(f"  - Low Stress: CSS < {p60:.3f}")
print(f"  - Moderate Stress: {p60:.3f} ≤ CSS < {p85:.3f}")
print(f"  - High Stress: CSS ≥ {p85:.3f}")
print()
print(f"Distribution:")
for tier in ['Low Stress', 'Moderate Stress (Watchlist)', 'High Stress (Priority Attention)']:
    count = tier_counts.get(tier, 0)
    pct = (count / len(region_metrics)) * 100
    print(f"  - {tier}: {count} regions ({pct:.1f}%)")
print()

# ============================================================================
# VALIDATION CHECKS
# ============================================================================

print("STEP 10: Validation checks...")
print("-"*80)

print("Distribution summaries:")
print()

for metric in ['mean_UPR', 'mean_ULI', 'VI', 'CSS']:
    print(f"{metric}:")
    print(f"  Mean: {region_metrics[metric].mean():.4f}")
    print(f"  Std:  {region_metrics[metric].std():.4f}")
    print(f"  Min:  {region_metrics[metric].min():.4f}")
    print(f"  25%:  {region_metrics[metric].quantile(0.25):.4f}")
    print(f"  50%:  {region_metrics[metric].quantile(0.50):.4f}")
    print(f"  75%:  {region_metrics[metric].quantile(0.75):.4f}")
    print(f"  Max:  {region_metrics[metric].max():.4f}")
    print()

# Outlier detection (3 standard deviations)
print("Extreme outlier detection (>3 std deviations):")
for metric in ['mean_UPR', 'mean_ULI', 'VI']:
    mean = region_metrics[metric].mean()
    std = region_metrics[metric].std()
    outliers = region_metrics[
        (region_metrics[metric] > mean + 3*std) | 
        (region_metrics[metric] < mean - 3*std)
    ]
    print(f"  {metric}: {len(outliers)} outliers")
print()

# Confirm August exclusion
print("Temporal exclusion validation:")
print(f"  ✓ August 2025 present in merged_df: {EXCLUDED_MONTH in merged_df['year_month'].values}")
print(f"  ✓ August 2025 present in primary_df: {EXCLUDED_MONTH in primary_df['year_month'].values}")
print(f"  ✓ Expected: False for both")
print()

# Confirm March-July did not affect CSS
march_july_in_primary = primary_df['year_month'].isin(RAMPUP_MONTHS).any()
print(f"Ramp-up period validation:")
print(f"  ✓ March-July months in primary analysis window: {march_july_in_primary}")
print(f"  ✓ Expected: False")
print()

# ============================================================================
# SAVE OUTPUTS
# ============================================================================

print("STEP 11: Saving outputs...")
print("-"*80)

# Save region-month table
output_region_month = merged_df[[
    'region', 'year_month', 
    'total_enrolments', 'total_updates',
    'UPR'
]].sort_values(['region', 'year_month'])

output_region_month.to_csv(
    '/mnt/user-data/outputs/region_month_metrics.csv', 
    index=False
)
print(f"✓ Saved: region_month_metrics.csv ({len(output_region_month)} records)")

# Save region-level table
output_region = region_metrics[[
    'region', 
    'mean_UPR', 'mean_ULI', 'VI', 
    'CSS', 'stress_tier',
    'total_enrolments_sep_dec', 'total_updates_sep_dec'
]].sort_values('CSS', ascending=False)

output_region.to_csv(
    '/mnt/user-data/outputs/region_capacity_stress_scores.csv', 
    index=False
)
print(f"✓ Saved: region_capacity_stress_scores.csv ({len(output_region)} records)")

# Save high priority watchlist
watchlist = output_region[
    output_region['stress_tier'].isin([
        'High Stress (Priority Attention)',
        'Moderate Stress (Watchlist)'
    ])
].copy()

watchlist.to_csv(
    '/mnt/user-data/outputs/priority_watchlist.csv',
    index=False
)
print(f"✓ Saved: priority_watchlist.csv ({len(watchlist)} regions)")
print()

# ============================================================================
# SUMMARY
# ============================================================================

print("="*80)
print("COMPUTATION COMPLETE")
print("="*80)
print()
print("CRITICAL CONFIRMATIONS:")
print(f"  ✓ August 2025 excluded from all calculations")
print(f"  ✓ March-July 2025 NOT used in CSS computation")
print(f"  ✓ Primary analysis window: Sep-Dec 2025")
print(f"  ✓ No success/failure logic used (data does not support)")
print(f"  ✓ No ML models used")
print(f"  ✓ No population normalization applied")
print()
print("INTERPRETIVE STATEMENT:")
print("  Metrics indicate relative system load and operational patterns,")
print("  NOT administrative performance, efficiency, or quality.")
print()
print("="*80)
