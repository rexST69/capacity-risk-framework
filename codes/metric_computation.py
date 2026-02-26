"""
PHASE 2: METRIC COMPUTATION
============================
Purpose: Compute core capacity stress metrics (UPR, DAF, VI)

Input:
- enrolment_summary.csv
- demographic_summary.csv
- biometric_summary.csv

Output:
- region_month_metrics.csv (region × month level)
- Intermediate data for CSS computation
"""

import pandas as pd
import numpy as np

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_DIR = '/path/to/output/'  # Same as previous OUTPUT_DIR
OUTPUT_DIR = '/path/to/output/'

# Temporal exclusions and analysis windows
EXCLUDED_MONTH = '2025-08'  # System anomaly period
PRIMARY_MONTHS = ['2025-09', '2025-10', '2025-11', '2025-12']

# ============================================================================
# LOAD AGGREGATED DATA
# ============================================================================

print("Loading aggregated datasets...")

enrolment_df = pd.read_csv(INPUT_DIR + 'enrolment_summary.csv')
demographic_df = pd.read_csv(INPUT_DIR + 'demographic_summary.csv')
biometric_df = pd.read_csv(INPUT_DIR + 'biometric_summary.csv')

print(f"Loaded {len(enrolment_df)} enrolment records")
print(f"Loaded {len(demographic_df)} demographic records")
print(f"Loaded {len(biometric_df)} biometric records")

# ============================================================================
# MERGE DATASETS
# ============================================================================

# Merge all three datasets by region and year_month
# Use outer join to preserve all region-month combinations
merged_df = enrolment_df.merge(
    demographic_df,
    on=['region', 'year_month'],
    how='outer'
).merge(
    biometric_df,
    on=['region', 'year_month'],
    how='outer'
)

# Fill NaN with 0 (regions with no activity in that category)
merged_df['total_enrolments'] = merged_df['total_enrolments'].fillna(0)
merged_df['total_demographic_updates'] = merged_df['total_demographic_updates'].fillna(
    0)
merged_df['total_biometric_updates'] = merged_df['total_biometric_updates'].fillna(
    0)

# Exclude August 2025 from all calculations
merged_df = merged_df[merged_df['year_month'] != EXCLUDED_MONTH].copy()

print(f"Merged dataset: {len(merged_df)} records")
print(
    f"August 2025 excluded: {EXCLUDED_MONTH not in merged_df['year_month'].values}")

# ============================================================================
# METRIC 1: CALCULATE TOTAL UPDATES
# ============================================================================

# Total updates = demographic updates + biometric updates
merged_df['total_updates'] = (
    merged_df['total_demographic_updates'] +
    merged_df['total_biometric_updates']
)

# ============================================================================
# METRIC 2: UPDATE PRESSURE RATIO (UPR)
# ============================================================================

"""
UPR = Total Updates / (Total Enrolments + 1)

Purpose: Proxy for system maintenance load relative to onboarding activity
+1 denominator prevents division by zero
"""

merged_df['UPR'] = merged_df['total_updates'] / \
    (merged_df['total_enrolments'] + 1)

print("UPR computed for all region-month combinations")

# ============================================================================
# SAVE REGION-MONTH METRICS
# ============================================================================

region_month_output = merged_df[[
    'region',
    'year_month',
    'total_enrolments',
    'total_updates',
    'UPR'
]].sort_values(['region', 'year_month'])

region_month_output.to_csv(
    OUTPUT_DIR + 'region_month_metrics.csv',
    index=False
)

print(f"Saved region_month_metrics.csv: {len(region_month_output)} records")

# ============================================================================
# FILTER TO PRIMARY ANALYSIS WINDOW
# ============================================================================

# Filter to Sep-Dec 2025 for stable metric computation
primary_df = merged_df[merged_df['year_month'].isin(PRIMARY_MONTHS)].copy()

print(f"Primary window (Sep-Dec 2025): {len(primary_df)} records")

# ============================================================================
# REGION-LEVEL AGGREGATION
# ============================================================================

# Aggregate metrics at region level (averaging over Sep-Dec)
region_metrics = primary_df.groupby('region').agg({
    'UPR': 'mean',
    'total_enrolments': 'sum',
    'total_updates': 'sum'
}).reset_index()

region_metrics.columns = [
    'region',
    'mean_UPR',
    'total_enrolments_sep_dec',
    'total_updates_sep_dec'
]

print(f"Region-level metrics: {len(region_metrics)} regions")

# ============================================================================
# METRIC 3: UPDATE LOAD INTENSITY (DAF)
# ============================================================================

"""
DAF = (Total Updates / Number of Months) / Baseline Mean Updates

Purpose: Detect regions with unusually high maintenance burden vs. baseline
Computed at region level using Sep-Dec 2025 data
"""

# Calculate baseline mean updates per region (average monthly updates)
region_mean_updates = primary_df.groupby(
    'region')['total_updates'].mean().reset_index()
region_mean_updates.columns = ['region', 'baseline_mean_updates']

# Merge baseline
region_metrics = region_metrics.merge(
    region_mean_updates, on='region', how='left')

# Calculate DAF
# Average monthly updates over Sep-Dec / baseline
region_metrics['mean_ULI'] = (
    region_metrics['total_updates_sep_dec'] / 4
) / region_metrics['baseline_mean_updates']

# Handle division by zero (no updates in any month)
region_metrics.loc[
    region_metrics['baseline_mean_updates'] == 0,
    'mean_ULI'
] = 0

print("DAF computed for all regions")

# ============================================================================
# METRIC 4: VOLATILITY INDEX (VI)
# ============================================================================

"""
VI = Standard Deviation of Monthly Total Updates

Purpose: Detect instability and unpredictable system load
Computed using Sep-Dec 2025 data only
"""

volatility_df = primary_df.groupby(
    'region')['total_updates'].std().reset_index()
volatility_df.columns = ['region', 'VI']

# Fill NaN (regions with only 1 month of data) with 0
volatility_df['VI'] = volatility_df['VI'].fillna(0)

# Merge VI into region metrics
region_metrics = region_metrics.merge(volatility_df, on='region', how='left')

print("VI computed for all regions")

# ============================================================================
# STORE REGION METRICS FOR NEXT PHASE
# ============================================================================

# This dataframe will be used in Phase 3 for CSS computation
# Save as intermediate output
region_metrics.to_csv(
    OUTPUT_DIR + 'region_metrics_intermediate.csv',
    index=False
)

print("Metric computation complete.")
print(
    f"Output: region_metrics_intermediate.csv ({len(region_metrics)} regions)")
