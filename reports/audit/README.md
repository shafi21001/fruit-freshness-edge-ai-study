# Audit Manifests and Provenance Records

This directory holds the frozen dataset integrity, split, calibration, exclusion, and evidence-fingerprint artifacts for the Fruit Freshness Edge AI study.

## Authoritative vs. Legacy Files

| File | Role | Status |
|---|---|---|
| `final_record_split_manifest_v2.csv` | Frozen, QC-clean split manifest (`6,908` records, `4,862` unique SHA-256, `4,765` groups; 19 columns) | **Authoritative** |
| `calibration_train_manifest_630_v1.csv` | Train-only INT8 calibration subset (`630` records = `30` per class across `21` classes) | **Authoritative** |
| `manual_quality_exclusions.csv` | Manual visual-QC blur exclusion log (`3` records removed between v1 and v2) | **Authoritative** |
| `baseline_evidence_manifest_v1.json` | 25-entry SHA-256 fingerprint manifest and exact Colab baseline training environment | **Authoritative** |
| `duplicate_group_summary.csv` | Duplicate-group aggregation summary (`94` `DUP_*` groups + `1` aggregate `SINGLETON` row) | Reference (see note below) |
| `quarantine_label_conflicts.csv` | Quarantined exact-duplicate label conflicts (`12` rows, `3` unique Mango SHA-256 hashes) | Reference |
| `final_split_manifest.csv` | Pre-QC v1 split manifest from NB01 (`6,911` records, `4,865` unique SHA-256, `4,768` groups; `train=4,835`, `validation=1,033`, `test=1,043`) | **Legacy v1 — do not use for training or evaluation** |

## Critical Filtering Rules for `final_record_split_manifest_v2.csv`

Always filter on the **v2 columns**:

- `final_dataset_status == "RETAINED_QC_CLEAN"` (`6,908 / 6,908` rows)
- `final_quarantine_flag == False` (`6,908 / 6,908` rows)

**Do NOT filter on legacy columns** retained solely for traceability from v1:

- `dataset_status` still reads `"RETAIN_PENDING_FINAL_QC"` for all `6,908` rows.
- `group_requires_quarantine` still reads `True` for all `6,706` `SINGLETON` rows (`False` for the `202` `DUP_*` rows). This is an artifact of collapsing all singletons into a single `SINGLETON` row in `duplicate_group_summary.csv`, which caused mixed fruit/grade labels inside that summary bucket to flag `requires_quarantine=True`.

## Frozen Split Summary (`final_record_split_manifest_v2.csv`)

| Partition | Records | Unique SHA-256 | Groups (`split_group_id`) |
|---|---:|---:|---:|
| `train` | 4,835 | 3,401 | 3,335 |
| `validation` | 1,038 | 732 | 715 |
| `test` (sealed) | 1,035 | 729 | 715 |
| **Total** | **6,908** | **4,862** | **4,765** |

Zero cross-split leakage across both `sha256` and `split_group_id`. The `test` partition remains sealed.

## Manual Quality Exclusions Attribution (`1 AFruitDB + 2 Expanded`)

`manual_quality_exclusions.csv` accounts for the exact 3-record reduction from `retained_pending_final_qc.csv` / legacy `final_split_manifest.csv` (`6,911`: `3,161` AFruitDB + `3,750` Expanded) to `final_record_split_manifest_v2.csv` (`6,908`: `3,160` AFruitDB + `3,748` Expanded):

| Source Dataset | `relative_path` | `sha256` | `laplacian_variance` |
|---|---|---|---|
| **AFruitDB** | `Fruits Grade/Fruit grade/Burmese_grape/1st grade/IMG_20230707_173729.jpg` | `a87f4efbb384a26c484a205cf07017fdd86f618509685f1158e6623db75489c1` | `3.189578` |
| **Expanded** | `Bangladeshi Fruit Grade classification/Fruit grade/Burmese_grape/1st grade/IMG_20230707_173729.jpg` | `661a79a6627e108d46d187625e5cc0ce2d29fe886c6427d0361761b72508375c` | `5.435904` |
| **Expanded** | `Bangladeshi Fruit Grade classification/Fruit grade/Banana/3rd grade/20250418_193849.jpg` | `85341f204e42a060f79f51b270a13dd4a7ca84c9354e80b705d7d4a5124540f3` | `6.095318` |

**Filename collision warning:** `manual_quality_exclusions.csv` has **no `dataset` column**, and two distinct images from different sources share the exact filename `IMG_20230707_173729.jpg` (different SHA-256 hashes and different source paths). Always key or join records by **`sha256`** or **`(dataset, relative_path)`**, never by bare `filename`.

Note: NB02 cell `[99]` mis-attributed the 3 blur exclusions across sources as `0 AFruitDB + 3 Expanded`; verified set comparison confirms the true attribution is **`1 AFruitDB + 2 Expanded`**.

## Known Metadata Quirk in `quarantine_label_conflicts.csv`

All `12` rows (`3` unique Mango SHA-256 hashes) carry `duplicate_group_id = SINGLETON` and `duplicate_group_unique_hashes = 1` despite sharing exact-duplicate hashes. This frozen audit CSV is intentionally left unmodified to preserve its original provenance and checksums.
