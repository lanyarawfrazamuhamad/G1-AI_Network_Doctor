"""Tests for supervised training, evaluation, and anomaly detection."""

import pandas as pd

from src.ml.dataset_splitter import (
    split_labeled_dataset,
    split_unlabeled_dataset,
)
from src.ml.training import train_classifier, predict_classifier
from src.ml.evaluation import evaluate_classifier
from src.ml.anomaly_detection import (
    train_anomaly_detector,
    detect_anomalies,
)


def make_sample_dataset():
    return pd.DataFrame({
        "Flow Duration": [
            10, 12, 11, 13, 100, 110,
            105, 120, 9, 14, 115, 108
        ],
        "Total Packets": [
            2, 3, 2, 3, 80, 90,
            85, 95, 2, 4, 88, 92
        ],
        "Bytes per Second": [
            20, 25, 22, 27, 900, 950,
            920, 980, 19, 28, 940, 960
        ],
        "Label": [
            "BENIGN", "BENIGN", "BENIGN", "BENIGN",
            "DoS", "DoS", "DoS", "DoS",
            "BENIGN", "BENIGN", "DoS", "DoS"
        ],
    })


def test_supervised_training_and_prediction():
    labeled = make_sample_dataset()

    X_train, X_test, y_train, y_test = split_labeled_dataset(
        labeled,
        "Label",
        test_size=0.25,
        random_state=11,
    )

    classifier = train_classifier(
        X_train,
        y_train,
        n_estimators=30,
        random_state=11,
    )

    predictions = predict_classifier(classifier, X_test)

    assert len(predictions) == len(X_test)
    assert len(predictions) > 0


def test_classifier_evaluation():
    labeled = make_sample_dataset()

    X_train, X_test, y_train, y_test = split_labeled_dataset(
        labeled,
        "Label",
        test_size=0.25,
        random_state=11,
    )

    classifier = train_classifier(
        X_train,
        y_train,
        n_estimators=30,
        random_state=11,
    )

    report = evaluate_classifier(classifier, X_test, y_test)

    assert "accuracy" in report
    assert "f1_macro" in report
    assert 0.0 <= report["accuracy"] <= 1.0


def test_unlabeled_anomaly_detection():
    unlabeled = make_sample_dataset().drop(columns=["Label"])

    X_train, X_test = split_unlabeled_dataset(
        unlabeled,
        test_size=0.25,
        random_state=11,
    )

    detector = train_anomaly_detector(
        X_train,
        contamination=0.2,
        random_state=11,
    )

    results = detect_anomalies(detector, X_test)

    assert len(results) == len(X_test)
    assert "predicted_label" in results.columns
    assert "anomaly_score" in results.columns
    assert set(results["predicted_label"]).issubset(
        {"Normal", "Anomaly"}
    )
    assert results["anomaly_score"].notna().all()