"""
UIDAI AADHAAR DATA AGGREGATION SCRIPT
======================================

Purpose: Aggregate enrolment and update datasets to canonical Region × Month summaries

Engineer: Data Processing Unit
Date: 2026-01-17

CONSTRAINTS:
- No row-level joins across datasets
- No imputation of missing values
- No normalization or standardization
- Raw counts only
- Pure aggregation logic

OUTPUT:
- Three independent summary tables (Enrolment, Demographic, Biometric)
- Data quality notes
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# FILE PATHS
# ============================================================================

ENROLMENT_FILES = [
    '/mnt/project/api_data_aadhar_enrolment_0_500000.csv',
    '/mnt/project/api_data_aadhar_enrolment_500000_1000000.csv',
    '/mnt/project/api_data_aadhar_enrolment_1000000_1006029.csv'
]

DEMOGRAPHIC_FILES = [
    '/mnt/project/api_data_aadhar_demographic_0_500000.csv',
    '/mnt/project/api_data_aadhar_demographic_500000_1000000.csv',
    '/mnt/project/api_data_aadhar_demographic_1000000_1500000.csv',
    '/mnt/project/api_data_aadhar_demographic_1500000_2000000.csv',
    '/mnt/project/api_data_aadhar_demographic_2000000_2071700.csv'
]

BIOMETRIC_FILES = [
    '/mnt/project/api_data_aadhar_biometric_0_500000.csv',
    '/mnt/project/api_data_aadhar_biometric_500000_1000000.csv',
    '/mnt/project/api_data_aadhar_biometric_1000000_1500000.csv',
    '/mnt/project/api_data_aadhar_biometric_1500000_1861108.csv'
]

# ============================================================================
# STEP 2: CANONICAL GEOGRAPHY STANDARDIZATION
# ============================================================================

def standardize_geography(df):
    """
    Standardize state and district names with minimal intervention.
    
    Rules:
    - Trim whitespace
    - Normalize '&' vs 'and' for Andaman & Nicobar Islands
    - Remove invalid state codes (numeric values)
    - Create canonical region identifier: <state>|<district>
    
    Args:
        df: DataFrame with 'state' and 'district' columns
    
    Returns:
        DataFrame with added 'region' column and cleaned state/district
    """
    # Create a copy to avoid modifying original
    df = df.copy()
    
    # Trim whitespace
    df['state'] = df['state'].str.strip()
    df['district'] = df['district'].str.strip()
    
    # Normalize Andaman & Nicobar variations
    df['state'] = df['state'].str.replace('Andaman & Nicobar Islands', 
                                           'Andaman and Nicobar Islands', 
                                           regex=False)
    
    # Remove rows where state is numeric (invalid data)
    # First, try to convert to numeric - if successful, it's invalid
    df = df[~df['state'].str.match(r'^\d+$', na=False)]
    
    # Create canonical region identifier
    df['region'] = df['state'] + '|' + df['district']
    
    return df

# ============================================================================
# STEP 3: CANONICAL TIME STANDARDIZATION
# ============================================================================

def standardize_time(df):
    """
    Convert date strings to canonical Year-Month format.
    
    Date format in source: DD-MM-YYYY (e.g., "01-03-2025")
    Target format: YYYY-MM (e.g., "2025-03")
    
    Args:
        df: DataFrame with 'date' column in DD-MM-YYYY format
    
    Returns:
        DataFrame with added 'year_month' column
    """
    df = df.copy()
    
    # Parse date string to datetime
    # Format: DD-MM-YYYY
    df['date_parsed'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
    
    # Extract Year-Month
    df['year_month'] = df['date_parsed'].dt.to_period('M').astype(str)
    
    # Count unparseable dates
    unparseable = df['date_parsed'].isna().sum()
    if unparseable > 0:
        print(f"WARNING: {unparseable} rows with unparseable dates (set to NaT)")
    
    return df

# ============================================================================
# STEP 4: INDEPENDENT AGGREGATION FUNCTIONS
# ============================================================================

def aggregate_enrolment(file_list):
    """
    Aggregate enrolment data to Region × Month level.
    
    Logic:
    - Sum age_0_5, age_5_17, age_18_greater to get total enrolments
    - Group by region and year_month
    
    Returns:
        DataFrame with columns: region, year_month, total_enrolments
    """
    print("\n" + "="*80)
    print("AGGREGATING ENROLMENT DATA")
    print("="*80)
    
    all_data = []
    
    for file_path in file_list:
        print(f"\nLoading: {file_path.split('/')[-1]}")
        df = pd.read_csv(file_path)
        print(f"  Rows loaded: {len(df):,}")
        all_data.append(df)
    
    # Concatenate all files
    df = pd.concat(all_data, ignore_index=True)
    print(f"\nTotal rows after concatenation: {len(df):,}")
    
    # Standardize geography
    df = standardize_geography(df)
    print(f"Rows after geography standardization: {len(df):,}")
    
    # Standardize time
    df = standardize_time(df)
    
    # Calculate total enrolments (sum across age groups)
    df['total_enrolments'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
    
    # Aggregate by region and month
    summary = df.groupby(['region', 'year_month'], as_index=False).agg({
        'total_enrolments': 'sum'
    })
    
    print(f"\nAggregated to {len(summary):,} region-month combinations")
    print(f"Unique regions: {summary['region'].nunique():,}")
    print(f"Unique months: {summary['year_month'].nunique()}")
    
    return summary

def aggregate_demographic(file_list):
    """
    Aggregate demographic update data to Region × Month level.
    
    Logic:
    - Sum demo_age_5_17 and demo_age_17_ to get total demographic updates
    - Group by region and year_month
    
    Returns:
        DataFrame with columns: region, year_month, total_demographic_updates
    """
    print("\n" + "="*80)
    print("AGGREGATING DEMOGRAPHIC UPDATE DATA")
    print("="*80)
    
    all_data = []
    
    for file_path in file_list:
        print(f"\nLoading: {file_path.split('/')[-1]}")
        df = pd.read_csv(file_path)
        print(f"  Rows loaded: {len(df):,}")
        all_data.append(df)
    
    # Concatenate all files
    df = pd.concat(all_data, ignore_index=True)
    print(f"\nTotal rows after concatenation: {len(df):,}")
    
    # Standardize geography
    df = standardize_geography(df)
    print(f"Rows after geography standardization: {len(df):,}")
    
    # Standardize time
    df = standardize_time(df)
    
    # Calculate total demographic updates
    df['total_demographic_updates'] = df['demo_age_5_17'] + df['demo_age_17_']
    
    # Aggregate by region and month
    summary = df.groupby(['region', 'year_month'], as_index=False).agg({
        'total_demographic_updates': 'sum'
    })
    
    print(f"\nAggregated to {len(summary):,} region-month combinations")
    print(f"Unique regions: {summary['region'].nunique():,}")
    print(f"Unique months: {summary['year_month'].nunique()}")
    
    return summary

def aggregate_biometric(file_list):
    """
    Aggregate biometric update data to Region × Month level.
    
    Logic:
    - Sum bio_age_5_17 and bio_age_17_ to get total biometric updates
    - Group by region and year_month
    
    Returns:
        DataFrame with columns: region, year_month, total_biometric_updates
    """
    print("\n" + "="*80)
    print("AGGREGATING BIOMETRIC UPDATE DATA")
    print("="*80)
    
    all_data = []
    
    for file_path in file_list:
        print(f"\nLoading: {file_path.split('/')[-1]}")
        df = pd.read_csv(file_path)
        print(f"  Rows loaded: {len(df):,}")
        all_data.append(df)
    
    # Concatenate all files
    df = pd.concat(all_data, ignore_index=True)
    print(f"\nTotal rows after concatenation: {len(df):,}")
    
    # Standardize geography
    df = standardize_geography(df)
    print(f"Rows after geography standardization: {len(df):,}")
    
    # Standardize time
    df = standardize_time(df)
    
    # Calculate total biometric updates
    df['total_biometric_updates'] = df['bio_age_5_17'] + df['bio_age_17_']
    
    # Aggregate by region and month
    summary = df.groupby(['region', 'year_month'], as_index=False).agg({
        'total_biometric_updates': 'sum'
    })
    
    print(f"\nAggregated to {len(summary):,} region-month combinations")
    print(f"Unique regions: {summary['region'].nunique():,}")
    print(f"Unique months: {summary['year_month'].nunique()}")
    
    return summary

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("UIDAI AADHAAR DATA AGGREGATION")
    print("="*80)
    print("\nObjective: Produce canonical Region × Month summary tables")
    print("Geographic Level: District (state|district)")
    print("Temporal Level: Month (YYYY-MM)")
    print("Aggregation: Raw event counts only")
    print("\n" + "="*80)
    
    # Execute aggregations
    enrolment_summary = aggregate_enrolment(ENROLMENT_FILES)
    demographic_summary = aggregate_demographic(DEMOGRAPHIC_FILES)
    biometric_summary = aggregate_biometric(BIOMETRIC_FILES)
    
    # Save outputs
    print("\n" + "="*80)
    print("SAVING OUTPUT FILES")
    print("="*80)
    
    enrolment_summary.to_csv('/home/claude/enrolment_summary.csv', index=False)
    print("\n✓ Saved: enrolment_summary.csv")
    print(f"  Shape: {enrolment_summary.shape}")
    
    demographic_summary.to_csv('/home/claude/demographic_summary.csv', index=False)
    print("\n✓ Saved: demographic_summary.csv")
    print(f"  Shape: {demographic_summary.shape}")
    
    biometric_summary.to_csv('/home/claude/biometric_summary.csv', index=False)
    print("\n✓ Saved: biometric_summary.csv")
    print(f"  Shape: {biometric_summary.shape}")
    
    # Display previews
    print("\n" + "="*80)
    print("DATA PREVIEWS")
    print("="*80)
    
    print("\n### ENROLMENT SUMMARY (first 10 rows) ###")
    print(enrolment_summary.head(10).to_string(index=False))
    
    print("\n### DEMOGRAPHIC UPDATE SUMMARY (first 10 rows) ###")
    print(demographic_summary.head(10).to_string(index=False))
    
    print("\n### BIOMETRIC UPDATE SUMMARY (first 10 rows) ###")
    print(biometric_summary.head(10).to_string(index=False))
    
    print("\n" + "="*80)
    print("AGGREGATION COMPLETE")
    print("="*80)
