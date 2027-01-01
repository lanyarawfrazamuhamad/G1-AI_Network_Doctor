import pandas as pd
import pytest

from src.ml.data_validation import validate_dataframe


def test_validate_dataframe_accepts_valid_data():
    sample = pd.DataFrame({
        "Flow Duration": [100, 200, 300],
        "Total Packets": [10, 20, 30],
        "Label": ["BENIGN", "DoS", "BENIGN"],
    })

    report = validate_dataframe(sample)

    assert report is not None
    assert report.to_dict() is not None


def test_validate_dataframe_rejects_empty_dataframe():
    sample = pd.DataFrame()

    with pytest.raises((ValueError, TypeError)):
        validate_dataframe(sample)