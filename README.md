# Fruit Freshness and Quality Grading Using Lightweight Edge AI

## Project Overview

This research investigates lightweight deep-learning approaches for image-based fruit quality grading, explainability, model compression, and resource-efficient edge deployment.

The task is a dataset-defined 21-class classification problem covering seven fruit categories, each with three source-provided grade labels.

The study prioritizes dataset integrity, reproducible evaluation, lightweight model design, transparent error analysis, and practical mobile deployment.

## Research and Deployment Pipeline

![Fruit Freshness Research and Deployment Pipeline](reports/figures/deployment/fruit_freshness_research_deployment_pipeline.png)

## Research Status

| Component | Status |
|---|---|
| Dataset reconciliation and integrity audit | Completed |
| Duplicate-aware group construction | Completed |
| Group-aware split and leakage audit | Completed |
| FP32 baseline training | Completed |
| Baseline validation analysis | Completed |
| Validation Grad-CAM generation | Completed |
| Qualitative Grad-CAM review | Completed |
| FP32 export | Completed |
| Train-only INT8 calibration | Completed |
| PT2E INT8 conversion | Completed |
| ExecuTorch/XNNPACK export | Completed |
| INT8 runtime smoke test | Completed |
| Artifact integrity and size audit | Completed |
| FP32 versus INT8 accuracy comparison | Completed (v2 NB08 failure confirmed; **v3 remediation & unsealed 720-image test evaluation completed in NB13**) |
| INT8 quantization failure diagnosis | Completed (NB09–NB10 root cause & mixed-precision remediation; v3 consolidated in NB11–NB13) |
| Sealed test evaluation | Completed on v3 (`720` unique images / `705` groups, NB13; reconciled from v2 `729`) |
| Android physical-device benchmarking | Completed (3 devices: A059, CPH2605, CPH2083; 1T/2T/4T + 20 `.etdump` traces, NB14) |
| Android application integration | Pending |
| Quantitative XAI evaluation | Pending |

**Recommended deployment candidate (v3):** `arm2b_qat_fp32_01_prefused_kd_ep13.pte` (`1,793,492` bytes; `71.03%` smaller than v3 FP32 `.pte` `6,190,932` bytes; `93.33%` test accuracy / `0.9329` Macro-F1 on v3 `720`-image test set).

**Historical v2 export artifact (superseded, unapproved):** `mobilenetv3_small_int8_xnnpack.pte` (`1,653,204` bytes; `77.75%` smaller than v2 FP32 `.pt2` `7,430,390` bytes). NB08 confirmed severe INT8 validation degradation on v2 (`4.37%` accuracy / `1.55%` Macro-F1 vs FP32 `90.57%` / `91.81%`, agreement `35 / 732` = `4.78%`), which led to the NB10–NB14 remediation and v3 pipeline below.

## Fruit Categories

- Apple
- Banana
- Burmese grape
- Jujube
- Mango
- Papaya
- Tomato

Each fruit category is represented by three source-provided grades.

**Important limitation:** The source-provided grades are treated as dataset labels. Their objective validity and consistency require further investigation and should not be assumed to represent independently verified quality standards.

## Dataset Preparation

Two fruit-grade image datasets were reconciled.

Dataset processing and integrity procedures included:

- Dataset source inventory and provenance review
- Exact duplicate detection using SHA-256
- Perceptual-hash (pHash) candidate identification for near-duplicate review
- Manual adjudication of selected near-duplicate candidates
- Duplicate-aware grouping
- Quarantine of identified conflicting-label image contents
- Group-aware stratified partitioning
- Leakage and split-integrity checks

### Frozen dataset summary

- QC-clean records: 6,908
- Unique image contents (SHA-256): 4,862
- Duplicate-aware groups: 4,765
- Classification classes: 21
- Split strategy: group-aware stratified partitioning
- Random seed: 20261119
- Partition ratio: 70% / 15% / 15%

The dataset partition is frozen. The test partition is reserved for final evaluation and has not been accessed during baseline training or validation analysis.

Detailed split manifests and audit evidence are synced in [reports/audit/](reports/audit/) (authoritative manifest: `final_record_split_manifest_v2.csv`; see `reports/audit/README.md` for filtering rules and legacy v1 caveats).

## Dataset Split

| Partition | Records | Unique SHA-256 | Groups |
|---|---:|---:|---:|
| Train | 4,835 | 3,401 | 3,335 |
| Validation | 1,038 | 732 | 715 |
| Test | 1,035 | 729 | 715 |
| Total | 6,908 | 4,862 | 4,765 |

The test split remains sealed.

## Baseline Model

The completed baseline is:

**MobileNetV3-Small — FP32**

Configuration:

- Architecture: MobileNetV3-Small
- Initial weights: ImageNet V1 pretrained weights
- Input size: 224 × 224
- Output classes: 21
- Fine-tuning: Full model
- Optimizer: AdamW
- Learning rate: 0.0001
- Weight decay: 0.0001
- Batch size: 32
- Maximum epochs: 15
- Early stopping patience: 3
- Loss: Unweighted Cross-Entropy
- Selection metric: Validation Macro-F1
- Random seed: 20261119
- Training augmentation: Horizontal flip and rotation ±10°
- Validation preprocessing: Resize, tensor conversion, ImageNet normalization

Training was completed and stopped through early stopping at epoch 14. The best validation checkpoint was selected from epoch 11.

No baseline retraining is currently planned.

## Baseline Validation Results

Results from the selected checkpoint (epoch 11):

| Metric | Result |
|---|---:|
| Validation accuracy | 90.57% |
| Macro precision | 92.43% |
| Macro recall | 91.85% |
| Macro F1 | 91.81% |
| Weighted F1 | 90.43% |
| Correct predictions | 663 / 732 |
| Incorrect predictions | 69 / 732 |

These are validation results. The validation split was used for checkpoint selection, so these results are not an independent final estimate of generalization performance.

## Validation Error Analysis

The largest observed class confusion was:

- Banana_2nd grade → Banana_1st grade: 24 images (33.80% of Banana_2nd grade validation samples)

Other notable confusion patterns included:

- Tomatoes_2nd grade → Tomatoes_1st grade
- Mango_2nd grade → Mango_1st grade
- Apple_2nd grade → Apple_1st grade
- Burmese_grape_2nd grade → Burmese_grape_1st grade and Burmese_grape_3rd grade

Validation confusion matrices, normalized confusion matrices, class-wise metrics, and ranked confusion pairs were generated and retained.

## Explainability

A predefined validation explainability subset was constructed to support qualitative inspection of model predictions and activation patterns.

The subset contains 34 validation samples:
- 21 representative correct predictions, selected to cover all 21 classes
- 13 high-confidence incorrect predictions

Grad-CAM was implemented using the trained MobileNetV3-Small baseline, with the target layer selected from the final convolutional feature block (`model.features[12]`). Predicted-class Grad-CAM maps were generated for the selected samples.

The generated outputs include individual heatmaps, numerical heatmap arrays, a result index, an audit summary, and a contact sheet. The visual results were reviewed qualitatively.

The heatmaps generally emphasized fruit regions and surrounding visual context, although activation patterns varied across samples. Some high-confidence errors were observed, including a tomato-grade misclassification where a `Tomatoes_2nd` sample was predicted as `Tomatoes_3rd` with confidence 0.9982.

Grad-CAM is treated as a qualitative interpretability tool. These visualizations do not establish causal explanations, grade-specific feature utilization, defect localization accuracy, or explanation faithfulness.

Quantitative explainability evaluation, explanation consistency analysis, and comparison with additional explainability methods remain pending.

The validation explainability subset was used only for qualitative inspection. The held-out test partition remains sealed.

## Post-Training Quantization and Edge Export

A post-training INT8 quantization and deployment export workflow was implemented using the preserved MobileNetV3-Small FP32 baseline.

### Calibration

A class-balanced calibration subset of 630 training images was selected, comprising 30 images per class across the 21 classification classes. The calibration manifest and image integrity were verified before calibration.

Calibration was performed exclusively on training images. Validation and test images were not used for quantization calibration.

### Quantization

The PyTorch 2 Export (PT2E) workflow was used with the XNNPACK quantizer and a symmetric quantization configuration. The exported FP32 model was prepared, calibrated using the 630-image training subset, and converted to the quantized graph.

No model retraining or gradient updates were performed during calibration or conversion.

### ExecuTorch Export

The converted INT8 model was exported to ExecuTorch using the Edge conversion and XNNPACK partitioning workflow. The resulting `.pte` artifact was successfully generated.

### Artifact Size

| Artifact | Size (bytes) |
|---|---:|
| FP32 ExportedProgram | 7,430,390 |
| INT8 ExecuTorch PTE | 1,653,204 |

The INT8 export artifact was 77.75% smaller than the FP32 export artifact by file size.

This is an export-size comparison only. It does not establish equivalent accuracy, improved inference speed, lower energy consumption, or reduced memory use on physical Android hardware.

### Runtime Smoke Test

The saved INT8 ExecuTorch artifact was successfully loaded by the ExecuTorch runtime. Its `forward` method was loaded and inference was executed using a synthetic input tensor with shape `(1, 3, 224, 224)`.

The output tensor had shape `(1, 21)` and contained finite values.

This verifies basic artifact loading and inference execution. It does not constitute an accuracy evaluation or physical-device benchmark.

### Matched FP32 vs INT8 Validation Comparison (NB08)

Saved artifacts in [reports/deployment/nb08_validation/](reports/deployment/nb08_validation/) (`evaluation_summary_v1.json`, `notebook08_completion_record_v1.json`, confusion matrices, and per-image predictions) record matched validation on all 732 unique validation images (`test_partition_accessed: false`):

| Metric | FP32 (`.pt2`) | INT8 (`.pte`) | INT8 − FP32 |
|---|---:|---:|---:|
| Accuracy | 0.905738 | 0.043716 | -0.862022 |
| Macro Precision | 0.924336 | 0.031021 | -0.893316 |
| Macro Recall | 0.918462 | 0.075241 | -0.843222 |
| Macro F1 | 0.918123 | 0.015533 | -0.902590 |
| Weighted F1 | 0.904345 | 0.010172 | -0.894173 |

- Prediction agreement: `35 / 732` (`4.78%`; `697` disagreements)
- INT8 predicted classes: `7 / 21`
- Status: `VALIDATION_COMPLETE_INT8_FAILURE_CONFIRMED` — `int8_deployment_approved: false`

### Preliminary Quantization Failure Diagnosis (NB09)

A preliminary single-image PT2E layerwise diagnostic (`reports/deployment/diagnostics/pt2e_layerwise_diagnostic_20261129T193751Z.json`, 52 comparable blocks) notably recorded `converted_model_training_flag: true` (`dropout_training_argument: false`) and early-layer cosine similarity dropping to `0.3628` at `conv2d_4`. Root cause remains unresolved pending NB10.

NB09 cell `[173]` performed SHA-256 and file-size hashing only on `test_manifest.csv` for integrity checks; zero test rows were read or evaluated (`test_split_accessed: false`).

### Dataset split history (v2 → v3)

| Partition | v2 Records / Unique / Groups | v3 Records / Unique / Groups | Delta Unique |
|---|---:|---:|---:|
| Train | 4,835 / 3,401 / 3,335 | 4,860 / 3,415 / 3,317 | +14 |
| Validation | 1,038 / 732 / 715 | 1,029 / 727 / 710 | -5 |
| Test | 1,035 / 729 / 715 | 1,019 / 720 / 705 | -9 |
| Total | 6,908 / 4,862 / 4,765 | 6,908 / 4,862 / 4,732 | 0 |

**v2 → v3 reconciliation (NB11):** Merging 26 near-duplicate groups (`25` `AFD-DUP` + `CONFIRMED_PAIR_31`) consolidated `15` cross-split groups (`16` unique SHA-256 / `29` records moved: `10` test → train, `5` val → train, `1` train → test), reducing the pre-unsealing test split from `729` (v2) to **`720` unique images / `705` groups (v3)** with `0` cross-split SHA-256, group ID, AFD-DUP, or confirmed-pair leakage. `final_record_split_manifest_v3.csv` SHA-256: `c07be9acd85920a90c88d6e3951e9b7ea4e33e651c6d0aa4bfe76ac53a1ee272`. (The repo currently tracks `final_record_split_manifest_v2.csv` in `reports/audit/`; v3 manifest lives in Drive and is verified in NB11.)

### v3 Baseline, INT8 Remediation & Test Evaluation (NB12–NB13)

- **v3 FP32 baseline (NB12):** early-stopped at epoch 14, best checkpoint epoch `11` (`Val Acc=0.922971`, `Val Macro-F1=0.929556`, `Val Weighted-F1=0.922807`, `Val Loss=0.278647` on `727` val images). Checkpoint `best_validation_macro_f1.pt` (`6,292,607` B) SHA-256: `26d91e284721f9a83eb12e6c5b29019b012ad3ac4bdb0dd6e804fa7f771fef74` (recorded in [reports/deployment/v3_binary_sha256.txt](reports/deployment/v3_binary_sha256.txt)).
- **v3 unsealed 720-image test results (NB13 cell `[35]`):**

| Model / Export | Test Acc (n=720) | Macro-F1 | Agr. vs FP32 | NLL | ECE |
|---|---:|---:|---:|---:|---:|
| FP32 (`.pt2`) | 665/720 (92.36%) | 0.9235 | 1.0000 | 0.1850 | 0.0180 |
| PTQ Naive (per-tensor w) | 23/720 (3.19%) | 0.0148 | 0.0319 | 3.5551 | 0.1352 |
| PTQ Naive (per-channel w) | 153/720 (21.25%) | 0.1858 | 0.2208 | 2.8726 | 0.0836 |
| PTQ `s1` (`0..1`, 0.08% FP32) | 650/720 (90.28%) | 0.9065 | 0.9431 | 0.2334 | 0.0320 |
| PTQ `s0123` (`0..3`, 0.68% FP32) | 663/720 (92.08%) | 0.9264 | 0.9708 | 0.2038 | 0.0253 |
| PTQ `0..4` (1.57% FP32) | 662/720 (91.94%) | 0.9210 | 0.9819 | 0.1931 | 0.0177 |
| Arm 1b (0.00% CE, BN-frozen) | 228/720 (31.67%) | 0.1880 | 0.3194 | 3.3765 | 0.3990 |
| Arm 2 (0.08% CE, fused) | 668/720 (92.78%) | 0.9317 | 0.9375 | 0.2602 | 0.0492 |
| **Arm 2b (`qat_s1`, 0.08% KD, prefused)** | **672/720 (93.33%)** | **0.9329** | **0.9556** | **0.1701** | **0.0172** |
| Arm 2c (`qat_s0123`, 0.68% KD, prefused) | 671/720 (93.19%) | 0.9298 | 0.9694 | 0.1799 | 0.0179 |

### 3-Device Android Benchmarks & `.etdump` Breakdown (NB14)

Canonical tables are synced in [reports/tables/](reports/tables/) (`canonical_results_3dev.{csv,json}`, `etdump_3dev_{summary,op_breakdown,family_ms,family_pct}.csv`), figures in [reports/figures/deployment/](reports/figures/deployment/) (`fig1_3dev_latency.png`, `fig2_cph2605_topology.png`, `fig3_pareto_acc_vs_latency.png`), and hardware metadata/fixture manifest in [reports/deployment/](reports/deployment/).

**Single-thread (`1T`) median latency `p50` (ms) and peak RSS (`VmHWM`, MB):**

| Model | `.pte` (B) | A059 (`SM7635`, Android 17) | CPH2605 (`Dimensity 6020`, `1t_b`) | CPH2083 (`Helio P35`, Android 9) |
|---|---:|---:|---:|---:|
| FP32 | 6,190,932 | 4.756 ms (19.37 MB) | 6.463 ms (17.75 MB) | 28.153 ms (16.32 MB) |
| `arm2b_qat_s1` | 1,793,492 | 2.569 ms (14.01 MB, **1.851x**) | 4.333 ms (11.76 MB, **1.491x**) | 18.928 ms (9.88 MB, **1.487x**) |
| `arm2c_qat_s0123` | 1,807,956 | 2.743 ms (13.83 MB, 1.734x) | 4.606 ms (11.85 MB, 1.403x) | 20.368 ms (9.89 MB, 1.382x) |
| `ptq_s1` | 1,740,372 | 2.542 ms (13.93 MB, 1.871x) | 4.288 ms (11.66 MB, 1.507x) | 18.932 ms (9.84 MB, 1.487x) |
| `ptq_s0123` | 1,758,804 | 2.742 ms (13.86 MB, 1.734x) | 4.538 ms (11.65 MB, 1.424x) | 20.340 ms (9.83 MB, 1.384x) |
| `ptq_naive_pt` (collapsed) | 1,631,444 | 2.460 ms (13.36 MB, 1.933x) | 3.735 ms (10.49 MB, 1.731x) | 15.431 ms (8.75 MB, 1.824x) |

**`.etdump` profiling (`20` traces via ExecuTorch `1.6.0` `flatc` `24.3.25`):**
- XNNPACK delegate sub-events per single-run trace: `146` (`fp32`), `164` (`s1`/`s0123`), `166` (`naive`), identical across all 3 devices.
- `A059` `arm2b_qat_s1` delegate sub-event sum: `2.553` ms (`INT8_compute` `1.607` ms / `62.9%`, `F32_compute` `0.478` ms / `18.7%`, `Untagged_XNN` `0.361` ms / `14.1%`, `Transpose` `0.095` ms / `3.7%`, `Convert/Quant` `0.012` ms / `0.5%`).
- `etdump_s1_4t` (`n_runs=31` including warmup): `method_raw_med` = `6,843,654.0` ns (`arm2b_qat`) vs `6,755,730.5` ns (`ptq_s1`).

### Deployment Status

The v3 mixed-precision INT8 remediation, `720`-image test evaluation, 3-device Android latency/memory benchmarking, and `.etdump` kernel-family breakdown are completed. Android application UI integration, energy measurement, and quantitative XAI faithfulness evaluation remain pending.

## Experiment Integrity

Experiment evidence has been saved and fingerprinted using a SHA-256 evidence manifest.

The evidence integrity verification passed:

- 25 manifest entries
- 25 hashes verified
- 0 missing artifacts
- 0 hash mismatches

This confirms that the fingerprinted artifacts matched the evidence manifest at the time of verification. It does not independently establish full computational reproducibility.

## Planned and Pending Work

1. Android application integration using the verified v3 `arm2b_qat_s1` `.pte` artifact
2. Energy consumption measurements where feasible
3. Quantitative explainability faithfulness and consistency analysis
4. Comparison with an additional explainability method
5. Final research reporting and artifact documentation

The v3 test partition (`720` unique images / `705` groups) was unsealed and evaluated once in NB13 after consolidating v2 → v3 near-duplicate leakage in NB11.

## Research Limitations

- Source-provided grade labels are not independently validated quality standards.
- Near-duplicate candidate review is not yet exhaustive.
- Validation results are influenced by checkpoint selection.
- Independent test evaluation remains pending.
- Edge-device performance has not yet been established.
- Explainability visualizations are not evidence of causal reasoning.
- External comparisons must use matched evaluation protocols.

## Reproducibility

The project maintains:

- Dataset source records
- Dataset audit manifests
- Frozen split manifests
- Experiment configurations
- Training scripts and checkpoints
- Validation predictions
- Class-wise evaluation metrics
- Confusion matrices
- Explainability sample-selection records
- Evidence fingerprints

Raw datasets and model checkpoints are not committed to GitHub.

## Dataset Attribution

The original datasets remain subject to their respective licences and attribution requirements.

Refer to:

- `manifests/dataset_sources.csv`
- `data/README.md`

Original datasets are not redistributed in this repository.
