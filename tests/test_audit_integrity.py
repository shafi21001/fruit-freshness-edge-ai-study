"""Lightweight audit and manifest integrity tests (no PyTorch required)."""

import csv
import json
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
AUDIT_DIR = REPO_ROOT / "reports" / "audit"
TABLES_DIR = REPO_ROOT / "reports" / "tables"
NB08_DIR = REPO_ROOT / "reports" / "deployment" / "nb08_validation"


def _load_v2_manifest() -> pd.DataFrame:
    path = AUDIT_DIR / "final_record_split_manifest_v2.csv"
    return pd.read_csv(path, dtype={"final_quarantine_flag": str})


def test_split_manifest_v2_counts_and_columns():
    df = _load_v2_manifest()
    assert len(df) == 6908
    assert len(df.columns) == 19
    assert df["sha256"].nunique() == 4862
    assert df["split_group_id"].nunique() == 4765

    expected = {
        "train": (4835, 3401, 3335),
        "validation": (1038, 732, 715),
        "test": (1035, 729, 715),
    }
    for split_name, (rows, uniq_sha, groups) in expected.items():
        sub = df[df["split"] == split_name]
        assert len(sub) == rows, f"{split_name} rows mismatch"
        assert sub["sha256"].nunique() == uniq_sha, f"{split_name} unique sha256 mismatch"
        assert sub["split_group_id"].nunique() == groups, f"{split_name} groups mismatch"


def test_zero_cross_split_leakage():
    df = _load_v2_manifest()
    assert (df.groupby("sha256")["split"].nunique() == 1).all()
    assert (df.groupby("split_group_id")["split"].nunique() == 1).all()


def test_v2_qc_clean_flags():
    df = _load_v2_manifest()
    assert len(df) == 6908
    assert (df["final_quarantine_flag"].str.lower() == "false").all()
    assert (df["final_dataset_status"] == "RETAINED_QC_CLEAN").all()


def test_validation_per_class_support_matches_epoch11():
    df = _load_v2_manifest()
    val = df[df["split"] == "validation"].copy()
    val["class_name"] = val["fruit"] + "_" + val["grade"]
    manifest_counts = val.groupby("class_name")["sha256"].nunique().to_dict()

    report_path = TABLES_DIR / "validation_classification_report_epoch11.csv"
    report = pd.read_csv(report_path, index_col=0)
    class_rows = report.drop(index=["accuracy", "macro avg", "weighted avg"])
    report_counts = {idx: int(round(val)) for idx, val in class_rows["support"].items()}

    assert len(manifest_counts) == 21
    assert len(report_counts) == 21
    assert sum(manifest_counts.values()) == 732
    assert sum(report_counts.values()) == 732
    assert manifest_counts == report_counts


def test_manual_quality_exclusions_absent_from_v2():
    v2_shas = set(_load_v2_manifest()["sha256"])
    mqe_path = AUDIT_DIR / "manual_quality_exclusions.csv"
    mqe = pd.read_csv(mqe_path)
    assert len(mqe) == 3
    assert mqe["sha256"].nunique() == 3
    assert v2_shas.isdisjoint(set(mqe["sha256"]))


def test_dataset_sources_csv_headers_on_row_1():
    path = REPO_ROOT / "manifests" / "dataset_sources.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows, "dataset_sources.csv is empty"
    assert rows[0][0] == "dataset_id"
    assert "status" in rows[0]
    by_id = {r[0]: dict(zip(rows[0], r)) for r in rows[1:]}
    assert by_id["DS01"]["status"] != "Pending archive audit"
    assert by_id["DS02"]["status"] != "Pending archive audit"


def test_nb08_records_sealed_test_and_unapproved_int8():
    eval_summary = json.loads((NB08_DIR / "evaluation_summary_v1.json").read_text(encoding="utf-8"))
    comp_record = json.loads((NB08_DIR / "notebook08_completion_record_v1.json").read_text(encoding="utf-8"))

    assert eval_summary["test_partition_accessed"] is False
    assert comp_record["test_partition_accessed"] is False
    assert comp_record["int8_deployment_approved"] is False
