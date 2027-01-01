"""Integration tests for ML components."""

import pandas as pd

from src.ml.dataset_splitter import (
    split_labeled_dataset,
    split_unlabeled_dataset,
)
from src.ml.preprocessing import prepare_numeric_features
from src.ml.metrics import classification_metrics, anomaly_metrics


def create_labeled_dataset():
    return pd.DataFrame({
        "Flow Duration": [10, 20, 30, 40, 50, 60, 70, 80],
        "Total Packets": [1, 2, 2, 3, 4, 4, 5, 6],
        "Label": [
            "BENIGN", "BENIGN", "DoS", "DoS",
            "BENIGN", "DoS", "BENIGN", "DoS",
        ],
    })


def test_split_labeled_dataset():
    labeled = create_labeled_dataset()

    X_train, X_test, y_train, y_test = split_labeled_dataset(
        labeled,
        "Label",
        test_size=0.25,
        random_state=7,
    )

    assert len(X_train) + len(X_test) == len(labeled)
    assert len(y_train) == len(X_train)
    assert len(y_test) == len(X_test)
    assert "Label" not in X_train.columns


def test_prepare_numeric_features():
    labeled = create_labeled_dataset()

    X_train, X_test, _, _ = split_labeled_dataset(
        labeled,
        "Label",
        test_size=0.25,
        random_state=7,
    )

    train_array, test_array, fitted_pipeline, used_columns = (
        prepare_numeric_features(X_train, X_test)
    )

    assert train_array.shape[0] == len(X_train)
    assert test_array.shape[0] == len(X_test)
    assert used_columns == ["Flow Duration", "Total Packets"]
    assert fitted_pipeline is not None


def test_classification_metrics():
    scores = classification_metrics(
        ["BENIGN", "DoS", "BENIGN", "DoS"],
        ["BENIGN", "DoS", "DoS", "DoS"],
    )

    assert 0 <= scores["accuracy"] <= 1
    assert "f1_macro" in scores


def test_split_unlabeled_dataset():
    unlabeled = create_labeled_dataset().drop(columns=["Label"])

    X_train, X_test = split_unlabeled_dataset(
        unlabeled,
        test_size=0.25,
    )

    assert len(X_train) + len(X_test) == len(unlabeled)
    assert len(X_train) > 0
    assert len(X_test) > 0


def test_anomaly_metrics():
    anomaly = anomaly_metrics(
        [0, 0, 1, 1],
        [0, 1, 1, 1],
    )

    assert anomaly["confusion_matrix"] == [
        [1, 1],
        [0, 2],
    ]