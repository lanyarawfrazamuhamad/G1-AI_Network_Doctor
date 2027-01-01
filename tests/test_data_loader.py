import tempfile
from pathlib import Path

import pandas as pd

from src.ml.data_loader import (
    detect_label_column,
    get_dataset_info,
    iter_dataset_chunks,
    load_dataset,
)


def create_labeled_dataset():
    return pd.DataFrame({
        "Flow Duration": [100, 200, 300],
        "Total Packets": [10, 20, 30],
        "Label": ["BENIGN", "DoS", "BENIGN"],
    })


def create_unlabeled_dataset():
    return pd.DataFrame({
        "Flow Duration": [150, 250, 350],
        "Total Packets": [12, 22, 32],
    })


def test_load_labeled_csv():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "labeled_test.csv"
        create_labeled_dataset().to_csv(path, index=False)

        loaded = load_dataset(path)

        assert len(loaded) == 3
        assert "Label" in loaded.columns


def test_load_unlabeled_csv():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "unlabeled_test.csv"
        create_unlabeled_dataset().to_csv(path, index=False)

        loaded = load_dataset(path)

        assert len(loaded) == 3
        assert "Label" not in loaded.columns


def test_detect_label_column():
    labeled = create_labeled_dataset()
    unlabeled = create_unlabeled_dataset()

    assert detect_label_column(labeled) == "Label"
    assert detect_label_column(unlabeled) is None


def test_get_dataset_info_detects_labeled_data():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "labeled_test.csv"
        create_labeled_dataset().to_csv(path, index=False)

        info = get_dataset_info(path)

        assert info["has_label"] is True


def test_get_dataset_info_detects_unlabeled_data():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "unlabeled_test.csv"
        create_unlabeled_dataset().to_csv(path, index=False)

        info = get_dataset_info(path)

        assert info["has_label"] is False


def test_iter_dataset_chunks_reads_csv_in_chunks():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "chunks_test.csv"
        create_labeled_dataset().to_csv(path, index=False)

        chunks = list(iter_dataset_chunks(path, chunksize=2))

        assert len(chunks) == 2
        assert sum(len(chunk) for chunk in chunks) == 3