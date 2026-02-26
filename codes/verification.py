"""
VERIFICATION: Validate pipeline outputs
========================================
Purpose: Confirm all outputs match expected structure and integrity checks

Run this after completing all 4 phases to validate results.
"""

import pandas as pd

OUTPUT_DIR = '/path/to/output/'

print("="*70)
print("PIPELINE VERIFICATION")
print("="*70)

# Load final outputs
df_enhanced = pd.read_csv(OUTPUT_DIR + 'region_capacity_stress_enhanced.csv')
df_watchlist = pd.read_csv(OUTPUT_DIR + 'false_stability_watchlist.csv')

# Check 1: Column presence
expected_cols = [
    'region', 'mean_UPR', 'mean_ULI', 'VI', 'CSS', 'stress_tier',
    'P_UPR', 'P_ULI', 'P_VI', 'dominant_driver', 'stress_typology',
    'UPR_trend', 'false_stability_flag'
]

for col in expected_cols:
    assert col in df_enhanced.columns, f"Missing column: {col}"

print("✓ All expected columns present")

# Check 2: Percentage contributions sum to 1.0
pct_sum = df_enhanced['P_UPR'] + df_enhanced['P_ULI'] + df_enhanced['P_VI']
max_deviation = (pct_sum - 1.0).abs().max()

assert max_deviation < 1e-6, f"Percentage sum check failed: {max_deviation}"
print(
    f"✓ Percentage contributions sum to 1.0 (max deviation: {max_deviation:.2e})")

# Check 3: False stability flags only on Low/Moderate tiers
false_stable = df_enhanced[df_enhanced['false_stability_flag'] == True]
invalid_tiers = false_stable[
    ~false_stable['stress_tier'].isin([
        'Low Stress',
        'Moderate Stress (Watchlist)'
    ])
]

assert len(invalid_tiers) == 0, "False stability on High Stress tier!"
print("✓ False stability flags only on Low/Moderate stress tiers")

# Check 4: Watchlist count matches flags
flag_count = df_enhanced['false_stability_flag'].sum()
watchlist_count = len(df_watchlist)

assert flag_count == watchlist_count, "Watchlist count mismatch!"
print(f"✓ Watchlist count matches flags: {watchlist_count}")

# Check 5: Stress tier distribution
tier_counts = df_enhanced['stress_tier'].value_counts()
print("\nStress Tier Distribution:")
for tier, count in tier_counts.items():
    pct = 100 * count / len(df_enhanced)
    print(f"  {tier}: {count} ({pct:.1f}%)")

# Check 6: Typology distribution
typology_counts = df_enhanced['stress_typology'].value_counts()
print("\nStress Typology Distribution:")
for typology, count in typology_counts.items():
    pct = 100 * count / len(df_enhanced)
    print(f"  {typology}: {count} ({pct:.1f}%)")

# Check 7: Dominant driver distribution
driver_counts = df_enhanced['dominant_driver'].value_counts()
print("\nDominant Driver Distribution:")
for driver, count in driver_counts.items():
    pct = 100 * count / len(df_enhanced)
    print(f"  {driver}: {count} ({pct:.1f}%)")

print("\n" + "="*70)
print("VERIFICATION COMPLETE - ALL CHECKS PASSED")
print("="*70)
