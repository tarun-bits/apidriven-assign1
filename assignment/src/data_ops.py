import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder

from src.config import (
    CATEGORICAL_COLS,
    DATA_FILE,
    FEATURE_COLS,
    FIGURE_DIR,
    NUMERIC_COLS,
    REPORT_DIR,
    TARGET_COL,
)

logger = logging.getLogger(__name__)


def load_dataset(path: Path | None = None) -> pd.DataFrame:
    file_path = path or DATA_FILE
    logger.info("Loading dataset from %s", file_path)
    df = pd.read_csv(file_path)
    df.columns = [c.strip().lstrip("\ufeff") for c in df.columns]
    return df


def summary_statistics(df: pd.DataFrame) -> dict:
    desc = df.describe(include="all").replace({np.nan: None}).to_dict()
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "describe": desc,
    }


def missing_value_report(df: pd.DataFrame) -> dict:
    missing = df.isna().sum()
    return {
        "total_missing": int(missing.sum()),
        "per_column": {col: int(val) for col, val in missing.items()},
    }


def impute_numeric_missing(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    work = df.copy()
    imputed = {}
    for col in NUMERIC_COLS:
        if col not in work.columns:
            continue
        missing_count = int(work[col].isna().sum())
        if missing_count > 0:
            median_val = float(work[col].median())
            work[col] = work[col].fillna(median_val)
            imputed[col] = {"count": missing_count, "strategy": "median", "value": median_val}
            logger.info("Imputed %s missing values in %s with median=%s", missing_count, col, median_val)
        else:
            imputed[col] = {"count": 0, "strategy": "median", "value": None}
    return work, imputed


def data_types_report(df: pd.DataFrame) -> dict:
    return {col: str(dtype) for col, dtype in df.dtypes.items()}


def normalize_numeric(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    work = df.copy()
    scaler = MinMaxScaler()
    work[NUMERIC_COLS] = scaler.fit_transform(work[NUMERIC_COLS])
    meta = {
        "method": "min_max",
        "columns": NUMERIC_COLS,
        "feature_range": [0.0, 1.0],
        "data_min": scaler.data_min_.tolist(),
        "data_max": scaler.data_max_.tolist(),
    }
    logger.info("Normalized numeric columns with Min-Max scaling")
    return work, meta


def correlation_matrix(df: pd.DataFrame) -> dict:
    corr = df[NUMERIC_COLS + [TARGET_COL]].corr(numeric_only=True).round(4)
    return corr.to_dict()


def encode_categoricals(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    work = df.copy()
    encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
    encoded = encoder.fit_transform(work[CATEGORICAL_COLS])
    encoded_cols = encoder.get_feature_names_out(CATEGORICAL_COLS).tolist()
    encoded_df = pd.DataFrame(encoded, columns=encoded_cols, index=work.index)
    result = pd.concat([work.drop(columns=CATEGORICAL_COLS), encoded_df], axis=1)
    meta = {
        "method": "one_hot",
        "input_columns": CATEGORICAL_COLS,
        "output_columns": encoded_cols,
        "n_output_features": len(encoded_cols),
    }
    logger.info("One-hot encoded %s categorical columns into %s features", len(CATEGORICAL_COLS), len(encoded_cols))
    return result, meta


def bin_age(df: pd.DataFrame, n_bins: int = 4) -> tuple[pd.DataFrame, dict]:
    work = df.copy()
    work["age_bin"], edges = pd.cut(work["age"], bins=n_bins, retbins=True, include_lowest=True)
    counts = work["age_bin"].value_counts(sort=False).to_dict()
    meta = {
        "column": "age",
        "n_bins": n_bins,
        "edges": [float(x) for x in edges],
        "counts": {str(k): int(v) for k, v in counts.items()},
    }
    logger.info("Binned age into %s equal-width bins", n_bins)
    return work, meta


def feature_importance(df: pd.DataFrame) -> dict:
    X = df[FEATURE_COLS]
    y = df[TARGET_COL]
    model = RandomForestClassifier(n_estimators=200, random_state=42, max_depth=8)
    model.fit(X, y)
    scores = {
        feature: round(float(score), 6)
        for feature, score in zip(FEATURE_COLS, model.feature_importances_)
    }
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    logger.info("Computed Random Forest feature importance")
    return {"scores": scores, "ranked": [{"feature": f, "importance": s} for f, s in ranked]}


def save_univariate_plot(df: pd.DataFrame) -> str:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / "univariate_age_chol.png"
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    sns.histplot(df["age"], bins=15, ax=axes[0], color="#2b6cb0")
    axes[0].set_title("Univariate: Age distribution")
    sns.boxplot(y=df["chol"], ax=axes[1], color="#2b6cb0")
    axes[1].set_title("Univariate: Cholesterol boxplot")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    logger.info("Saved univariate plot to %s", path)
    return str(path)


def save_bivariate_plot(df: pd.DataFrame) -> str:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / "bivariate_age_thalach_target.png"
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.scatterplot(data=df, x="age", y="thalach", hue=TARGET_COL, ax=ax)
    ax.set_title("Bivariate: Age vs Max Heart Rate by Target")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    logger.info("Saved bivariate plot to %s", path)
    return str(path)


def save_correlation_heatmap(df: pd.DataFrame) -> str:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / "correlation_heatmap.png"
    corr = df[NUMERIC_COLS + [TARGET_COL]].corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0, ax=ax)
    ax.set_title("Correlation heatmap (numeric + target)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    logger.info("Saved correlation heatmap to %s", path)
    return str(path)


def run_preprocessing(df: pd.DataFrame | None = None) -> dict:
    raw = df if df is not None else load_dataset()
    logger.info("Starting preprocessing")
    stats = summary_statistics(raw)
    missing = missing_value_report(raw)
    imputed_df, imputed_meta = impute_numeric_missing(raw)
    dtypes = data_types_report(imputed_df)
    normalized_df, norm_meta = normalize_numeric(imputed_df)
    result = {
        "summary_statistics": stats,
        "missing_values": missing,
        "imputation": imputed_meta,
        "data_types": dtypes,
        "normalization": norm_meta,
        "normalized_sample": normalized_df[NUMERIC_COLS].head(5).round(4).to_dict(orient="records"),
    }
    logger.info("Preprocessing completed")
    return result


def run_eda(df: pd.DataFrame | None = None) -> dict:
    raw = df if df is not None else load_dataset()
    logger.info("Starting EDA")
    corr = correlation_matrix(raw)
    _, encode_meta = encode_categoricals(raw)
    binned_df, bin_meta = bin_age(raw)
    importance = feature_importance(raw)
    uni_path = save_univariate_plot(raw)
    bi_path = save_bivariate_plot(raw)
    heat_path = save_correlation_heatmap(raw)
    result = {
        "correlation": corr,
        "encoding": encode_meta,
        "binning": bin_meta,
        "feature_importance": importance,
        "plots": {
            "univariate": uni_path,
            "bivariate": bi_path,
            "correlation_heatmap": heat_path,
        },
        "age_bin_sample": binned_df[["age", "age_bin"]].head(8).astype(str).to_dict(orient="records"),
    }
    logger.info("EDA completed")
    return result


def run_full_pipeline() -> dict:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    logger.info("Pipeline started at %s", started)
    df = load_dataset()
    preprocess = run_preprocessing(df)
    eda = run_eda(df)
    report = {
        "business_problem": (
            "Predict presence of heart disease (target=1) from clinical attributes "
            "to support early screening decisions."
        ),
        "dataset_source": "Public heart disease dataset (UCI Cleveland style CSV mirrored on GitHub)",
        "dataset_path": str(DATA_FILE),
        "started_at_utc": started,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "preprocessing": preprocess,
        "eda": eda,
    }
    report_path = REPORT_DIR / "pipeline_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Wrote pipeline report to %s", report_path)
    return report
