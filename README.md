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
| FP32 versus INT8 accuracy comparison | Completed (NB08: INT8 failure confirmed; **not approved for deployment**) |
| INT8 quantization failure diagnosis | In progress (NB09 preliminary diagnostic saved; root cause unresolved) |
| Sealed test evaluation | Pending |
| Android physical-device benchmarking | Pending |
| Android application integration | Pending |
| Quantitative XAI evaluation | Pending |

**Current deployment artifact:** `mobilenetv3_small_int8_xnnpack.pte`

**Current exported artifact size:** 1,653,204 bytes

**Export file-size reduction relative to FP32:** 77.75%

These deployment results represent successful export and runtime execution verification only. **NB08 subsequently confirmed severe INT8 validation degradation** (accuracy `4.37%` / Macro-F1 `1.55%` vs FP32 `90.57%` / `91.81%`, agreement `35 / 732` = `4.78%`). The INT8 artifact is **not approved for deployment**, and real-device performance claims remain pending.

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

### Deployment Status

The INT8 ExecuTorch export and runtime smoke test completed, **but NB08 confirmed catastrophic INT8 validation accuracy failure** (`int8_deployment_approved: false`). Root-cause diagnosis, corrected INT8 re-export, final held-out test evaluation, physical Android benchmarking, and application integration remain pending.

## Experiment Integrity

Experiment evidence has been saved and fingerprinted using a SHA-256 evidence manifest.

The evidence integrity verification passed:

- 25 manifest entries
- 25 hashes verified
- 0 missing artifacts
- 0 hash mismatches

This confirms that the fingerprinted artifacts matched the evidence manifest at the time of verification. It does not independently establish full computational reproducibility.

## Planned and Pending Work

1. Resolve INT8 quantization/export accuracy collapse diagnosed preliminarily in NB09 (`converted_model_training_flag: true`, `conv2d_4` divergence)
2. Re-export verified INT8 artifact and repeat matched FP32 versus INT8 validation comparison
3. Quantization accuracy degradation and per-class comparison on corrected artifact
4. Final evaluation protocol review before opening the sealed test partition
5. Final independent test-set evaluation
6. Physical Android-device latency benchmarking
7. Peak memory and energy measurements where feasible
8. Android application integration
9. Quantitative explainability faithfulness and consistency analysis
10. Comparison with an additional explainability method
11. Final research reporting and artifact documentation

The held-out test partition remains sealed and has not been accessed.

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
