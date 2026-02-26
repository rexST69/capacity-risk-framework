# Data Pipeline
## Schema Inspection → Cleaning → Aggregation → Quality Assessment

**Project:** Regional Administrative Capacity Signal Framework  
**Date:** 2026-01-17 | **Status:** Complete

---

## 1. Source Datasets

| Dataset | Files | Raw Rows | Event Type |
|---------|-------|----------|------------|
| Enrolment | 3 | 1,006,029 | New Aadhaar enrolments |
| Demographic Updates | 5 | 2,071,700 | Demographic data updates |
| Biometric Updates | 4 | 1,861,108 | Biometric data updates |
| **Total** | **12** | **4,938,837** | |

### Schema

**Enrolment:** `date`, `state`, `district`, `pincode`, `age_0_5`, `age_5_17`, `age_18_greater`  
**Demographic Updates:** `date`, `state`, `district`, `pincode`, `demo_age_5_17`, `demo_age_17_`  
**Biometric Updates:** `date`, `state`, `district`, `pincode`, `bio_age_5_17`, `bio_age_17_`

All count fields represent transaction volumes (not success rates — see §4.1).

---

## 2. Canonical Dimensions

### Geography → District

District was selected as the canonical geographic unit (`<state>|<district>` format).

- Pincode (~19,000+ units) is too granular for system-level capacity analysis
- State (~55 units) is too coarse for operational decision-making  
- District (~950 units) is consistently present across all datasets and provides actionable granularity

**Cleaning applied:**
- Trimmed whitespace on all string fields
- Normalized "Andaman & Nicobar Islands" → "Andaman and Nicobar Islands"
- Removed 24 rows with invalid numeric state codes ("100000"): 22 from Enrolment, 2 from Demographic, 0 from Biometric
- No fuzzy matching or external validation against official district lists

**Result:** 1,129 unique regions across all three datasets. District names not validated against official UIDAI/Census lists — spelling variations may exist.

### Time → Month

Month (YYYY-MM) was selected as the canonical temporal unit.

- Daily data exhibits high volatility unsuitable for capacity signal detection
- Monthly aggregation smooths noise while preserving trends

**Extraction:** Parsed DD-MM-YYYY strings → datetime → extracted year-month

---

## 3. Aggregation Logic

For each dataset independently:
1. Load all file chunks and concatenate
2. Standardize geography (`region` field) and time (`year_month` field)
3. Sum event counts across age groups
4. Group by `(region, year_month)` and aggregate using `sum()`

No joins, no imputation, no normalization between datasets.

### Output Tables

All three share the same schema: `region` (string), `year_month` (string), `total_[type]` (integer)

| File | Rows | Compression |
|------|------|-------------|
| `enrolment_summary.csv` | 5,052 | — |
| `demographic_summary.csv` | 6,063 | — |
| `biometric_summary.csv` | 8,499 | — |
| **Total** | **19,614** | **~252:1** |

---

## 4. Data Quality Issues

### 4.1 No Transaction Outcome Data ❌ Critical

None of the datasets contain success/failure fields. All event counts represent "transactions that occurred" with unknown outcome. This means:

- **Failure Correction Intensity (FCI) cannot be computed.** Document as "Not Computable — Data Limitation."
- High update volume may indicate either high legitimate demand or high rework. These are indistinguishable.

### 4.2 August 2025 Data Gap

No data exists for August 2025 in any dataset, breaking time-series continuity between July and September.

- Exclude August from month-over-month calculations
- Compute Volatility Index using only contiguous month pairs
- Flag any analysis spanning the July–September boundary

### 4.3 Non-Uniform Temporal Coverage

Early months are sparse and likely represent a pilot or ramp-up period, not steady-state operations.

| Period | Enrolment region-months/mo | Demographic | Biometric |
|--------|---------------------------|-------------|-----------|
| Mar–Jul 2025 | 73–330 | 257–808 | 875–884 |
| Sep–Dec 2025 | 988–999 | 1,022–1,053 | 1,016–1,037 |

**Use September–December 2025 as the stable period for primary analysis.** Treat March–July as pilot/ramp-up; do not use it for CSS computation.

### 4.4 Age Segment Mismatch

Enrolment uses three age bands (0–5, 5–17, 18+); update datasets use two (5–17, 17+). Age-based cross-dataset comparisons are not valid. All aggregations use total event counts (sum across age groups).

### 4.5 Geographic Label Quality

District names not validated against official lists. Potential spelling variations (e.g., "Bangalore" vs "Bengaluru") may cause artificial region fragmentation. The `<state>|<district>` concatenation reduces cross-state collision risk but does not resolve intra-state spelling inconsistencies.

---

## 5. Volume Distribution

### Summary Statistics (region-month level)

| Dataset | Mean | Median | Std Dev | Max |
|---------|------|--------|---------|-----|
| Enrolments | 1,076 | 622 | 1,343 | 13,877 |
| Demographic Updates | 8,130 | 4,218 | 11,290 | 133,650 |
| Biometric Updates | 8,208 | 5,150 | 9,582 | 89,018 |

All distributions are right-skewed. Update volumes average ~7.5× higher than enrolment volumes.

### Top Regions by Total Volume (Mar–Dec 2025)

**Enrolments:** Maharashtra|Thane (43,688), Bihar|Sitamarhi (42,232), UP|Bahraich (39,338), West Bengal|Murshidabad (35,911), West Bengal|South 24 Parganas (33,540)

**Demographic Updates:** Maharashtra|Thane (447,253), Maharashtra|Pune (438,478), WB|South 24 Parganas (401,137), WB|Murshidabad (371,953), Gujarat|Surat (357,582)

**Biometric Updates:** Maharashtra|Pune (605,762), Maharashtra|Nashik (576,606), Maharashtra|Thane (571,273), Maharashtra|Jalgaon (417,384), Gujarat|Ahmedabad (405,490)

Maharashtra districts dominate update volumes. Thane appears in all three top-5 lists.

---

## 6. Regional Overlap

| Presence | Count |
|----------|-------|
| In all three datasets | 1,028 (91%) |
| Enrolment only | 35 |
| Demographic only | 23 |
| Biometric only | 16 |

---

## 7. Data Quality Score

| Dimension | Score | Notes |
|-----------|-------|-------|
| Completeness | 8/10 | No NULL values in records; August gap and sparse early months |
| Accuracy | 7/10 | Geographic labels generally reliable; no external validation |
| Consistency | 7/10 | State names corrected; district names not fully standardized |
| Timeliness | 9/10 | Recent 2025 data |
| Validity | 9/10 | All fields in expected ranges |
| **Overall** | **8.0/10** | Suitable for capacity signal detection with documented caveats |

---

## 8. Assumptions

1. Each row represents a transaction; count fields are event volumes, not success rates
2. Geographic labels are generally correct despite lack of external validation
3. Date field is the authoritative temporal marker
4. Missing region-month combinations represent zero recorded activity (cannot distinguish true zeros from data gaps)
5. Age segments can be summed to produce total event counts

---

## Appendix: Removed Records

| Dataset | Rows Removed | Reason |
|---------|-------------|--------|
| Enrolment | 22 | State code "100000" |
| Demographic | 2 | State code "100000" |
| Biometric | 0 | — |
| **Total** | **24** | 0.0005% of all records |
