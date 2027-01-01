import pandas as pd

from src.ml.data_cleaning import clean_dataframe, cleaning_summary


def create_sample():
    return pd.DataFrame({
        " Flow Duration ": [100, 200, 200, None, 400],
        "Total Packets": [10, 20, 20, None, float("inf")],
        "Label": [" BENIGN ", "DoS", "DoS", None, "BENIGN"],
        "Empty Column": [None, None, None, None, None],
    })


def test_clean_dataframe_removes_empty_columns():
    cleaned = clean_dataframe(create_sample())

    assert "Empty Column" not in cleaned.columns


def test_clean_dataframe_normalizes_column_names():
    cleaned = clean_dataframe(create_sample())

    assert "Flow Duration" in cleaned.columns


def test_clean_dataframe_removes_duplicate_rows():
    cleaned = clean_dataframe(create_sample())

    assert not cleaned.duplicated().any()


def test_clean_dataframe_preserves_label_column():
    cleaned = clean_dataframe(create_sample())

    assert "Label" in cleaned.columns
    assert "BENIGN" in cleaned["Label"].dropna().values


def test_cleaning_summary_returns_result():
    raw = create_sample()
    cleaned = clean_dataframe(raw)

    summary = cleaning_summary(raw, cleaned)

    assert summary is not None