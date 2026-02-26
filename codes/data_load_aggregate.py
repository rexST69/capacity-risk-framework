"""
PHASE 1: DATA LOADING AND AGGREGATION
======================================
Purpose: Load raw UIDAI datasets and aggregate to canonical Region × Month summaries

Input: 
- api_data_aadhar_enrolment_*.csv (3 files)
- api_data_aadhar_demographic_*.csv (5 files)
- api_data_aadhar_biometric_*.csv (4 files)

Output:
- enrolment_summary.csv
- demographic_summary.csv
- biometric_summary.csv
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

# File paths - adjust to your data directory
DATA_DIR = '/path/to/data/'  # MODIFY THIS PATH

ENROLMENT_FILES = [
    DATA_DIR + 'api_data_aadhar_enrolment_0_500000.csv',
    DATA_DIR + 'api_data_aadhar_enrolment_500000_1000000.csv',
    DATA_DIR + 'api_data_aadhar_enrolment_1000000_1006029.csv'
]

DEMOGRAPHIC_FILES = [
    DATA_DIR + 'api_data_aadhar_demographic_0_500000.csv',
    DATA_DIR + 'api_data_aadhar_demographic_500000_1000000.csv',
    DATA_DIR + 'api_data_aadhar_demographic_1000000_1500000.csv',
    DATA_DIR + 'api_data_aadhar_demographic_1500000_2000000.csv',
    DATA_DIR + 'api_data_aadhar_demographic_2000000_2071700.csv'
]

BIOMETRIC_FILES = [
    DATA_DIR + 'api_data_aadhar_biometric_0_500000.csv',
    DATA_DIR + 'api_data_aadhar_biometric_500000_1000000.csv',
    DATA_DIR + 'api_data_aadhar_biometric_1000000_1500000.csv',
    DATA_DIR + 'api_data_aadhar_biometric_1500000_1861108.csv'
]

OUTPUT_DIR = '/path/to/output/'  # MODIFY THIS PATH

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def standardize_geography(df):
    """
    Standardize state and district names for canonical geography.

    Operations:
    - Trim whitespace from state and district columns
    - Normalize 'Andaman & Nicobar Islands' to 'Andaman and Nicobar Islands'
    - Remove rows where state is purely numeric (invalid data)
    - Create region identifier as 'state|district'

    Args:
        df: DataFrame with 'state' and 'district' columns

    Returns:
        DataFrame with added 'region' column
    """
    df = df.copy()

    # Trim whitespace
    df['state'] = df['state'].str.strip()
    df['district'] = df['district'].str.strip()

    # Normalize Andaman & Nicobar variations
    df['state'] = df['state'].str.replace(
        'Andaman & Nicobar Islands',
        'Andaman and Nicobar Islands',
        regex=False
    )

    # Remove rows where state is numeric (invalid data)
    df = df[~df['state'].str.match(r'^\d+$', na=False)]

    # Create canonical region identifier
    df['region'] = df['state'] + '|' + df['district']

    return df


def standardize_time(df):
    """
    Convert date strings to canonical Year-Month format.

    Expected input format: DD-MM-YYYY (e.g., "01-03-2025")
    Output format: YYYY-MM (e.g., "2025-03")

    Args:
        df: DataFrame with 'date' column

    Returns:
        DataFrame with added 'year_month' column
    """
    df = df.copy()

    # Parse date string to datetime
    df['date_parsed'] = pd.to_datetime(
        df['date'],
        format='%d-%m-%Y',
        errors='coerce'
    )

    # Extract Year-Month in YYYY-MM format
    df['year_month'] = df['date_parsed'].dt.to_period('M').astype(str)

    return df

# ============================================================================
# AGGREGATION FUNCTION 1: ENROLMENT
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
    all_data = []

    # Load and concatenate all files
    for file_path in file_list:
        df = pd.read_csv(file_path)
        all_data.append(df)

    df = pd.concat(all_data, ignore_index=True)

    # Standardize geography and time
    df = standardize_geography(df)
    df = standardize_time(df)

    # Calculate total enrolments (sum across age groups)
    df['total_enrolments'] = (
        df['age_0_5'] +
        df['age_5_17'] +
        df['age_18_greater']
    )

    # Aggregate by region and month
    summary = df.groupby(
        ['region', 'year_month'],
        as_index=False
    ).agg({
        'total_enrolments': 'sum'
    })

    return summary

# ============================================================================
# AGGREGATION FUNCTION 2: DEMOGRAPHIC UPDATES
# ============================================================================


def aggregate_demographic(file_list):
    """
    Aggregate demographic update data to Region × Month level.

    Logic:
    - Sum demo_age_5_17 and demo_age_17_ to get total demographic updates
    - Group by region and year_month

    Returns:
        DataFrame with columns: region, year_month, total_demographic_updates
    """
    all_data = []

    # Load and concatenate all files
    for file_path in file_list:
        df = pd.read_csv(file_path)
        all_data.append(df)

    df = pd.concat(all_data, ignore_index=True)

    # Standardize geography and time
    df = standardize_geography(df)
    df = standardize_time(df)

    # Calculate total demographic updates
    df['total_demographic_updates'] = (
        df['demo_age_5_17'] +
        df['demo_age_17_']
    )

    # Aggregate by region and month
    summary = df.groupby(
        ['region', 'year_month'],
        as_index=False
    ).agg({
        'total_demographic_updates': 'sum'
    })

    return summary

# ============================================================================
# AGGREGATION FUNCTION 3: BIOMETRIC UPDATES
# ============================================================================


def aggregate_biometric(file_list):
    """
    Aggregate biometric update data to Region × Month level.

    Logic:
    - Sum bio_age_5_17 and bio_age_17_ to get total biometric updates
    - Group by region and year_month

    Returns:
        DataFrame with columns: region, year_month, total_biometric_updates
    """
    all_data = []

    # Load and concatenate all files
    for file_path in file_list:
        df = pd.read_csv(file_path)
        all_data.append(df)

    df = pd.concat(all_data, ignore_index=True)

    # Standardize geography and time
    df = standardize_geography(df)
    df = standardize_time(df)

    # Calculate total biometric updates
    df['total_biometric_updates'] = (
        df['bio_age_5_17'] +
        df['bio_age_17_']
    )

    # Aggregate by region and month
    summary = df.groupby(
        ['region', 'year_month'],
        as_index=False
    ).agg({
        'total_biometric_updates': 'sum'
    })

    return summary

# ============================================================================
# MAIN EXECUTION: AGGREGATION
# ============================================================================


if __name__ == "__main__":
    print("Starting data aggregation...")

    # Execute aggregations
    enrolment_summary = aggregate_enrolment(ENROLMENT_FILES)
    demographic_summary = aggregate_demographic(DEMOGRAPHIC_FILES)
    biometric_summary = aggregate_biometric(BIOMETRIC_FILES)

    # Save outputs
    enrolment_summary.to_csv(
        OUTPUT_DIR + 'enrolment_summary.csv',
        index=False
    )
    demographic_summary.to_csv(
        OUTPUT_DIR + 'demographic_summary.csv',
        index=False
    )
    biometric_summary.to_csv(
        OUTPUT_DIR + 'biometric_summary.csv',
        index=False
    )

    print("Aggregation complete.")
    print(f"Enrolment: {len(enrolment_summary)} records")
    print(f"Demographic: {len(demographic_summary)} records")
    print(f"Biometric: {len(biometric_summary)} records")
