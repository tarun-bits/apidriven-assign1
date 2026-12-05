import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.data_ops import (
    bin_age,
    encode_categoricals,
    feature_importance,
    impute_numeric_missing,
    load_dataset,
    missing_value_report,
    normalize_numeric,
    run_full_pipeline,
)


def test_load_dataset():
    df = load_dataset()
    assert df.shape == (303, 14)
    assert "target" in df.columns


def test_impute_when_missing_injected():
    df = load_dataset().copy()
    df.loc[0, "chol"] = pd.NA
    cleaned, meta = impute_numeric_missing(df)
    assert cleaned["chol"].isna().sum() == 0
    assert meta["chol"]["count"] == 1
    assert meta["chol"]["strategy"] == "median"


def test_missing_report_clean_data():
    df = load_dataset()
    report = missing_value_report(df)
    assert report["total_missing"] == 0


def test_normalize_and_encode_and_bin():
    df = load_dataset()
    normalized, norm_meta = normalize_numeric(df)
    assert normalized["age"].min() >= 0
    assert normalized["age"].max() <= 1
    assert norm_meta["method"] == "min_max"

    encoded, enc_meta = encode_categoricals(df)
    assert enc_meta["method"] == "one_hot"
    assert enc_meta["n_output_features"] > 0
    assert all(col not in encoded.columns for col in enc_meta["input_columns"])

    binned, bin_meta = bin_age(df, n_bins=4)
    assert "age_bin" in binned.columns
    assert bin_meta["n_bins"] == 4


def test_feature_importance_and_full_pipeline():
    df = load_dataset()
    importance = feature_importance(df)
    assert len(importance["ranked"]) == 13
    assert importance["ranked"][0]["importance"] >= importance["ranked"][-1]["importance"]

    report = run_full_pipeline()
    assert report["preprocessing"]["summary_statistics"]["rows"] == 303
    assert Path(report["eda"]["plots"]["correlation_heatmap"]).exists()
    assert (ROOT / "outputs" / "reports" / "pipeline_report.json").exists()
