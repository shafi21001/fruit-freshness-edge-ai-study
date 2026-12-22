# Data Directory and Storage Policy

Raw image datasets, extracted archives, image caches, and trained/exported model binaries are **never committed to Git**.

## Dataset Attribution and Licensing

This study reconciles two CC BY 4.0 fruit-grade image datasets documented in [manifests/dataset_sources.csv](../manifests/dataset_sources.csv):

- **DS01 — AFruitDB** (`3,167` reported images; 6 fruit types, 3 grades, 18 classes)
  - Record: https://data.mendeley.com/datasets/bz65dz2pbj/1
  - Publication: *Data in Brief* 2025 — https://doi.org/10.1016/j.dib.2025.111380
  - License: CC BY 4.0
- **DS02 — Bangladeshi Fruit Grade Classification** (`3,757` reported images; 7 fruit types, 3 grades, 21 classes)
  - Record: https://data.mendeley.com/datasets/bp9fczshw5/1
  - Publication: Mendeley Data 2025
  - License: CC BY 4.0
  - Archive note: `3,757` outer ZIP entries consist of `3,756` `.jpg` images + `1` `desktop.ini` (`3,748` retained in frozen split v2 after `6` label-conflict quarantines and `2` manual blur exclusions).

Additional candidates (`DS03`, `DS04`) remain pending archive audit and are not part of the frozen split. All original datasets remain subject to their respective licenses and attribution terms and are not redistributed in this repository.

## Storage Layout (External to Git)

Research storage lives in Google Drive (`Fruit_Freshness_Research/`) and transient Colab local cache:

```text
Fruit_Freshness_Research/
├── datasets/
│   ├── original/                  # Source ZIP archives (never committed)
│   ├── extracted/                 # Extracted raw images (never committed)
│   ├── cache/                     # Cached train/validation subsets
│   └── audit/
│       ├── final_reconciliation/  # quarantine_images.csv, retained_pending_final_qc.csv, legacy splits
│       └── quality_control/
│           ├── manual_quality_exclusions.csv
│           └── final_dataset_checkpoint/
│               └── final_record_split_manifest_v2.csv
├── documentation/                 # Provenance and experimental protocol drafts
└── experiments/
    └── baseline_mobilenetv3_small/
        ├── checkpoints/           # .pt checkpoints (never committed)
        ├── android_export/        # .pt2 ExportedProgram and .pte ExecuTorch binaries (never committed)
        ├── evidence/              # baseline_evidence_manifest_v1.json and audit JSONs
        ├── quantization/          # calibration_train_manifest_630_v1.csv and diagnostics/
        ├── validation_analysis/   # Epoch 11 metrics, figures, and Grad-CAM outputs
        └── validation_fp32_int8_comparison/  # NB08 comparison outputs
```

For local reproduction, place raw data under gitignored `data/raw/`, `data/interim/`, and `data/processed/`. Tracked audit metadata and frozen split manifests live in [reports/audit/](../reports/audit/).

## Repository Exclusion Policy

- **Never commit:** raw/processed images, archives (`*.zip`, `*.tar*`, `*.rar`, `*.7z`), model checkpoints/exports (`*.pt`, `*.pth`, `*.pt2`, `*.pte`, `*.ckpt`, `*.h5`, `*.keras`, `*.tflite`, `*.onnx`, `*.pb`), or raw NumPy heatmap dumps (`*.npy`, `*.npz`).
- **Sealed test split:** `test` (`1,035` records / `729` unique SHA-256 / `715` groups) remains sealed and must not be used for training, calibration, hyperparameter selection, or debugging.
