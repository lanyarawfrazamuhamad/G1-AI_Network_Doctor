"""Tests for the integrated pipeline and model persistence."""

from pathlib import Path
import tempfile

import pandas as pd

from src.ml.pipeline import run_ml_pipeline
from src.ml.model_manager import load_model_bundle
from src.ml.prediction import predict_with_bundle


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


def test_labeled_pipeline():
    labeled = make_labeled_dataset()

    result = run_ml_pipeline(
        labeled,
        label_column="Label",
        test_size=0.25,
        random_state=17,
    )

    assert result["task"] == "classification"
    assert result["test_rows"] > 0
    assert "metrics" in result


def test_model_save_load_and_prediction():
    labeled = make_labeled_dataset()

    with tempfile.TemporaryDirectory() as tmp:
        model_path = Path(tmp) / "models" / "classifier.joblib"

        result = run_ml_pipeline(
            labeled,
            label_column="Label",
            model_output=model_path,
            test_size=0.25,
            random_state=17,
        )

        assert result["task"] == "classification"
        assert model_path.is_file()

        loaded = load_model_bundle(model_path)

        new_rows = labeled.drop(columns=["Label"]).iloc[:3]
        predicted = predict_with_bundle(loaded, new_rows)

        assert len(predicted) == 3
        assert "predicted_label" in predicted.columns


def test_unlabeled_pipeline():
    unlabeled = make_labeled_dataset().drop(columns=["Label"])

    result = run_ml_pipeline(
        unlabeled,
        label_column=None,
        test_size=0.25,
        random_state=17,
    )

    assert result["task"] == "anomaly_detection"
    assert result["test_rows"] > 0
    assert len(result["test_predictions"]) == result["test_rows"]