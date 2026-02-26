# Regional Administrative Capacity Signal Framework
## UIDAI Aadhaar Data Hackathon 2026

**Analysis Period:** September–December 2025  
**Geographic Coverage:** 1,098 districts across India  
**Date:** January 2026 | **Version:** 1.0

---

## Output Files

### Core Engine Outputs
| File | Rows | Description |
|------|------|-------------|
| `region_month_metrics.csv` | 8,691 | Monthly UPR per region, Mar–Dec 2025 (excl. Aug) |
| `region_capacity_stress_scores.csv` | 1,098 | CSS, stress tier, UPR/ULI/VI per region |
| `priority_watchlist.csv` | 439 | Moderate + High stress regions |

### Derived Metrics Outputs
| File | Rows | Description |
|------|------|-------------|
| `region_capacity_stress_enhanced.csv` | 1,098 | All core metrics + dominant driver, typology, false stability flag |
| `false_stability_watchlist.csv` | 131 | Regions flagged for transition risk |
| `state_level_summary.csv` | 36 | State-level aggregated metrics |
| `high_priority_region_profiles.xlsx` | 40 | Profiles for top regions by typology |
| `derived_metrics_visual_summary.png` | — | Six-panel analytical dashboard |
| `derived_metrics_summary_stats.csv` | 10 | Key metric counts and percentages |

### Source Aggregation Tables (inputs to core engine)
| File | Rows | Description |
|------|------|-------------|
| `enrolment_summary.csv` | 5,052 | Region × Month × Total Enrolments |
| `demographic_summary.csv` | 6,063 | Region × Month × Total Demographic Updates |
| `biometric_summary.csv` | 8,499 | Region × Month × Total Biometric Updates |

### Code
| File | Description |
|------|-------------|
| `aggregate_data.py` | Raw data → canonical aggregation tables |
| `capacity_stress_computation.py` | Aggregation tables → CSS, stress tiers |
| `derived_metric_detection.py` | CSS outputs → decomposition, typology, false stability |
| `data_load_aggregate.py` | Phase 1: data loading and aggregation |
| `metric_computation.py` | Phase 2: core metric computation (UPR, DAF, VI) |
| `com_score_class.py` | Phase 3: composite score and stress tier classification |
| `verification.py` | Pipeline output validation |
| `tables.py` | Summary table generation |
| `table2.py` | Stress tier table generation |
| `figure1.py` | Blind spot scatter plot |
| `figure2.py` | Operational stress typology plot |
| `figure3.py` | Stress driver diagnostic chart |
| `architecture_pp.py` | Architecture pipeline diagram |

### Documentation
| File | Description |
|------|-------------|
| `README.md` | This file |
| `DATA_PIPELINE.md` | Schema, cleaning, aggregation methodology, data quality |
| `METHODOLOGY.md` | Metric definitions, formulas, classification, validation |
| `EXECUTIVE_SUMMARY.md` | Key findings and actionable insights |

---

## Key Results

| Tier | Count | % |
|------|-------|---|
| High Stress (Priority Attention) | 165 | 15% |
| Moderate Stress (Watchlist) | 274 | 25% |
| Low Stress | 659 | 60% |
| **False Stability Flags** | **131** | **11.9%** |

---

## Reproducing Results

```bash
pip install -r requirements.txt
python aggregate_data.py                  # ~30s, ~500MB
python capacity_stress_computation.py     # <10s
python derived_metric_detection.py        # <10s
```

Requirements: See `requirements.txt` — Python 3.12, pandas 2.x, numpy 1.x, matplotlib, seaborn, openpyxl

---

## Critical Constraints

- **August 2025** excluded from all calculations (no data in source)
- **FCI metric not computable** — source data contains no success/failure indicators
- **March–July 2025** computed but excluded from CSS (sparse/non-representative coverage)
- **No ML models, no smoothing, no population normalization** applied
