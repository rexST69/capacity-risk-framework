# Methodology & Validation
## Regional Administrative Capacity Signal Framework

**Project:** UIDAI Aadhaar Data Hackathon 2026  
**Date:** January 2026 | **Status:** Audit-ready

---

## 1. Framework Principles

This framework treats Aadhaar transaction data as a proxy for **system load**, not citizen behavior or administrative quality. High update volumes relative to enrolments may indicate greater maintenance burden, increased operational complexity, or potential capacity constraints.

**This framework detects system load. It does NOT claim:**
- Administrative performance or efficiency
- Service quality or citizen satisfaction
- Causality of any kind
- Predictive outcomes

**Appropriate use:** Screening tool to prioritize regions for operational review.  
**Inappropriate use:** Automated decisions, public rankings, performance evaluation, budget allocation formulas.

**Methods not used:** Machine learning, success/failure logic, smoothing/interpolation, population normalization.

---

## 2. Analysis Scope

**Primary window:** September–December 2025 (stable operational period)  
**Excluded:** August 2025 (no data in any source dataset)  
**Computed but excluded from CSS:** March–July 2025 (sparse/ramp-up period)  
**Geographic unit:** District (`State|District`)  
**Regions analyzed:** 1,098

---

## 3. Core Metrics

### 3.1 Update Pressure Ratio (UPR)

```
UPR(r,t) = (Total Demographic Updates + Total Biometric Updates) / (Total Enrolments + 1)
```

Proxy for system maintenance load relative to onboarding activity. Higher values indicate more update transactions per enrolment. The +1 denominator prevents division by zero.

Computed at region-month level, then averaged to region level for CSS input.

**Limitations:** Does not account for transaction complexity; high values may reflect mature service areas (established user base with ongoing update needs) rather than stress.

---

### 3.2 Update Load Intensity (ULI)

```
ULI(r) = (Total Updates Sep–Dec / 4 months) / Mean Monthly Updates(r, Sep–Dec)
```

Detects regions operating above their own baseline update activity. A value of 1.0 indicates on-baseline; above 1.0 indicates above baseline.

**Note on distribution:** Due to the formula structure, most regions produce ULI ≈ 1.0. This metric primarily identifies outliers with unusual concentration patterns within the 4-month window. The 38 outliers (>3σ) are largely calculation artifacts.

**Limitations:** 4-month baseline is short; does not account for seasonal variation; self-referential (compares region to itself only).

---

### 3.3 Volatility Index (VI)

```
VI(r) = Standard Deviation of monthly Total Updates (Sep–Dec 2025)
```

Measures temporal instability in update volumes. Higher values indicate unpredictable system load.

**Limitations:** Based on only 4 months; absolute values (not normalized by mean), so larger regions will naturally score higher; does not distinguish planned variation (scheduled camps) from unplanned variation.

---

### 3.4 Capacity Stress Score (CSS)

```
CSS(r) = z(UPR) + z(ULI) + z(VI)

where z(X) = (X − mean(X)) / std(X)
```

Equal weights (1:1:1). No empirical optimization of weights was performed — equal weighting was chosen for transparency and defensibility. PCA-based weighting was considered and rejected due to reduced interpretability.

**Computed statistics:** Mean = 0.000, Std = 1.841, Range = [−7.617, 18.688]

**Limitations:** Assumes linear additivity; no interaction terms; does not account for population density, infrastructure, or geographic context.

---

## 4. Stress Classification

Percentile-based thresholds were chosen over standard-deviation thresholds for robustness to outliers and alignment with UIDAI's realistic monitoring capacity.

| Tier | CSS Range | Percentile | Count | % |
|------|-----------|------------|-------|---|
| Low Stress | CSS < 0.098 | 0–60th | 659 | 60% |
| Moderate Stress (Watchlist) | 0.098 ≤ CSS < 1.142 | 60th–85th | 274 | 25% |
| High Stress (Priority Attention) | CSS ≥ 1.142 | 85th–100th | 165 | 15% |

**Priority watchlist total:** 439 regions (Moderate + High)

---

## 5. Derived Metrics Layer

Built on top of the frozen core engine (CSS, UPR, ULI, VI, stress tiers are not recomputed). Adds three analytical layers answering: **why** is stress occurring, **what kind** of stress is it, and **what comes next**.

### 5.1 Layer 1 — CSS Decomposition (Why)

Decomposes each region's CSS into percentage contributions from each component:

```
P_UPR = |z_UPR| / (|z_UPR| + |z_ULI| + |z_VI|)
P_ULI = |z_ULI| / (|z_UPR| + |z_ULI| + |z_VI|)
P_VI  = |z_VI|  / (|z_UPR| + |z_ULI| + |z_VI|)
```

`dominant_driver` = argmax(P_UPR, P_ULI, P_VI)

**National driver distribution:**

| Driver | Count | % | Interpretation |
|--------|-------|---|----------------|
| VI-driven | 778 | 70.9% | Demand unpredictability is the primary national challenge |
| UPR-driven | 163 | 14.8% | Chronic maintenance load relative to enrolment |
| ULI-driven | 157 | 14.3% | Above-baseline rework or process friction |

### 5.2 Layer 2 — Operational Stress Typology (What Kind)

Classifies regions using fixed z-score threshold (HIGH_Z = 1.0):

| Typology | Condition | Count | % |
|----------|-----------|-------|---|
| Compound Stress | High UPR + High VI | 13 | 1.2% |
| Chronic Load | High UPR, low VI | 32 | 2.9% |
| Volatile Shock | Low UPR, High VI | 119 | 10.8% |
| Transitional | Moderate multi-dimensional stress | 29 | 2.6% |
| Baseline Stable | Low stress across all dimensions | 905 | 82.4% |

Priority order for assignment: Compound Stress > Chronic Load > Volatile Shock > Transitional > Baseline Stable.

**Threshold justification:** HIGH_Z = 1.0 is one standard deviation above mean (standard statistical practice). Not yet validated against operational outcomes.

### 5.3 Layer 3 — False Stability Detection (What Next)

Flags regions currently classified as Low/Moderate stress but exhibiting transition risk:

**Inclusion criteria:**
- Stress tier ∈ {Low Stress, Moderate Stress (Watchlist)}
- VI ≥ 75th percentile (6,439.84)
- UPR_trend > 0 (rising Sept → Dec 2025)

**Results:** 131 regions flagged (11.9% of all regions). All 131 are currently Moderate Stress. 60 regions excluded from trend analysis due to missing Sep or Dec 2025 data (assigned UPR_trend = NaN, false_stability_flag = False).

**Interpretation:** Risk signal, not a deterministic prediction. Flagged regions may stabilize without intervention. Indicates elevated monitoring need.

---

## 6. Outlier Summary

| Metric | Outliers (>3σ) | Likely Cause |
|--------|---------------|--------------|
| UPR | 9 regions | Low enrolment + ongoing updates (mature service areas) or data artifact |
| ULI | 38 regions | Formula artifact; not necessarily concerning |
| VI | 14 regions | Operational events, seasonal patterns, or data quality |

---

## 7. Validation Checklist

**Core engine:**
- ✅ August 2025: 0 records in all three source datasets
- ✅ March–July 2025 absent from primary_df and CSS calculation
- ✅ Sep–Dec 2025 used for all CSS inputs
- ✅ UPR formula: (demo + bio) / (enrolment + 1)
- ✅ VI: std dev of monthly updates, Sep–Dec only
- ✅ CSS: z(UPR) + z(ULI) + z(VI), equal weights
- ✅ Classification: 60th/85th percentile thresholds
- ✅ No ML, no FCI, no smoothing, no population normalization

**Derived metrics layer:**
- ✅ CSS not recomputed (max absolute diff = 0.000000)
- ✅ P_UPR + P_ULI + P_VI sum to 1.0 (tolerance < 1e-6)
- ✅ Typology assignments follow priority rules
- ✅ False stability uses fixed thresholds
- ✅ 94.5% temporal coverage (1,038/1,098 regions with Sep + Dec data)

---

## 8. Known Limitations

1. **No transaction outcome data** — cannot distinguish high legitimate demand from high rework
2. **No population denominator** — absolute volumes, not per-capita
3. **4-month baseline** — may not capture seasonal patterns; longer window needed for robust forecasting
4. **VI not normalized by region size** — larger regions naturally score higher
5. **District name quality unknown** — no validation against official lists
6. **Typology thresholds not empirically validated** — z = 1.0 is standard but not calibrated against operational outcomes
7. **Trend window is 4 months** — policy changes or seasonality may influence UPR_trend

---

## 9. Assumptions

1. Transaction volume is a valid proxy for system load
2. Higher update-to-enrolment ratios indicate greater maintenance burden
3. Volatility indicates operationally relevant unpredictability
4. Equal weighting of UPR, ULI, VI is appropriate absent empirical evidence for alternatives
5. Missing region-month combinations = zero recorded activity
6. September–December 2025 represents stable operational conditions
