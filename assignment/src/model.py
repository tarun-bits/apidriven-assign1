import logging

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.config import CATEGORICAL_COLS, FEATURE_COLS, NUMERIC_COLS, TARGET_COL
from src.data_ops import load_dataset

logger = logging.getLogger(__name__)

_model: Pipeline | None = None


def build_model() -> Pipeline:
    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), NUMERIC_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLS),
        ]
    )
    return Pipeline(
        [
            ("prep", pre),
            ("clf", RandomForestClassifier(n_estimators=200, random_state=42, max_depth=8)),
        ]
    )


def get_model() -> Pipeline:
    global _model
    if _model is None:
        logger.info("Training heart disease model")
        df = load_dataset()
        model = build_model()
        model.fit(df[FEATURE_COLS], df[TARGET_COL])
        _model = model
    return _model


def predict_patient(features: dict) -> dict:
    model = get_model()
    row = pd.DataFrame([features])[FEATURE_COLS]
    pred = int(model.predict(row)[0])
    probs = model.predict_proba(row)[0]
    return {
        "prediction": pred,
        "label": "heart_disease" if pred == 1 else "no_heart_disease",
        "probabilities": {
            "no_heart_disease": round(float(probs[0]), 4),
            "heart_disease": round(float(probs[1]), 4),
        },
        "educational_use_only": True,
    }
