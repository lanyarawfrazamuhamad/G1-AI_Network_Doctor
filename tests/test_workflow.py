"""Tests for labeled and unlabeled dataset file workflows."""

from pathlib import Path
import tempfile
import json

import pandas as pd

from src.ml.workflow import analyze_dataset_file


def make_labeled_dataset():
    return pd.DataFrame({
        "Flow Duration": [
            10, 12, 11, 13, 100, 110, 105, 120, 9, 14,
            115, 108, 15, 16, 130, 125, 18, 19, 140, 135,
        ],
        "Total Packets": [
            2, 3, 2, 3, 80, 90, 85, 95, 2, 4,
            88, 92, 3, 4, 100, 98, 4, 5, 110, 105,
        ],
        "Label": ["BENIGN"] * 10 + ["DoS"] * 10,
    })


def test_labeled_dataset_workflow():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        labeled_path = root / "labeled_sample.csv"
        make_labeled_dataset().to_csv(labeled_path, index=False)

        result = analyze_dataset_file(
            labeled_path,
            label_column="Label",
            model_output=root / "models" / "labeled.joblib",
            report_output=root / "reports" / "labeled_report.json",
            random_state=21,
        )

        assert result["task"] == "classification"
        assert result["summary"]["label_column"] == "Label"

        model_path = root / "models" / "labeled.joblib"
        report_path = root / "reports" / "labeled_report.json"

        assert model_path.is_file()
        assert report_path.is_file()

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["task"] == "classification"


def test_unlabeled_dataset_workflow():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        unlabeled_path = root / "unlabeled_sample.csv"
        make_labeled_dataset().drop(
            columns=["Label"]
        ).to_csv(unlabeled_path, index=False)

        result = analyze_dataset_file(
            unlabeled_path,
            label_column=None,
            random_state=21,
        )

        assert result["task"] == "anomaly_detection"
        assert result["summary"]["label_column"] is None
        assert result["test_rows"] > 0
        assert (
            result["test_predictions"].shape[0]
            == result["test_rows"]
        )