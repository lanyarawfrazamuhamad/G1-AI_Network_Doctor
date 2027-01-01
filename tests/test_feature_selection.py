import pandas as pd

from src.ml.feature_selection import (
    get_selected_feature_names,
    select_features,
    select_features_from_dataframe,
)


def create_sample_dataset():
    return pd.DataFrame({
        "Flow Duration": [10, 12, 15, 100, 110, 120, 11, 105],
        "Total Packets": [2, 3, 2, 80, 90, 85, 3, 88],
        "Bytes per Second": [20, 25, 22, 800, 900, 850, 24, 880],
        "Label": [
            "BENIGN", "BENIGN", "BENIGN", "DoS",
            "DoS", "DoS", "BENIGN", "DoS"
        ],
    })


def test_select_features_from_dataframe():
    dataframe = create_sample_dataset()

    ranking = select_features_from_dataframe(
        dataframe,
        label_column="Label",
        top_n=2,
    )

    assert len(ranking) == 2
    assert set(ranking.columns) == {"rank", "feature", "score"}
    assert "Label" not in ranking["feature"].values


def test_get_selected_feature_names():
    dataframe = create_sample_dataset()

    ranking = select_features_from_dataframe(
        dataframe,
        label_column="Label",
        top_n=2,
    )

    selected = get_selected_feature_names(ranking)

    assert len(selected) == 2
    assert all(isinstance(name, str) for name in selected)


def test_select_features_direct_interface():
    dataframe = create_sample_dataset()

    X = dataframe.drop(columns=["Label"])
    y = dataframe["Label"]

    ranking = select_features(X, y, top_n=3)

    assert len(ranking) == 3
    assert "Label" not in ranking["feature"].values


def test_select_features_respects_top_n():
    dataframe = create_sample_dataset()

    X = dataframe.drop(columns=["Label"])
    y = dataframe["Label"]

    ranking = select_features(X, y, top_n=1)

    assert len(ranking) == 1