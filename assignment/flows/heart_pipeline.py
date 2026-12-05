import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from prefect import flow, get_run_logger, task

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from src.config import DATA_FILE, REPORT_DIR
from src.data_ops import load_dataset, run_eda, run_preprocessing

logging.basicConfig(level=logging.INFO)


@task(name="ingest-data", retries=1)
def ingest_data_task() -> dict:
    logger = get_run_logger()
    df = load_dataset()
    logger.info("Ingested dataset with shape %s", df.shape)
    return {"rows": int(df.shape[0]), "columns": int(df.shape[1])}


@task(name="preprocess-data")
def preprocess_task() -> dict:
    logger = get_run_logger()
    result = run_preprocessing()
    logger.info(
        "Preprocessing done. missing=%s imputation_cols=%s",
        result["missing_values"]["total_missing"],
        list(result["imputation"].keys()),
    )
    return result


@task(name="run-eda")
def eda_task() -> dict:
    logger = get_run_logger()
    result = run_eda()
    top = result["feature_importance"]["ranked"][0]
    logger.info("EDA done. top_feature=%s importance=%s", top["feature"], top["importance"])
    return result


@task(name="persist-report")
def persist_report_task(preprocess: dict, eda: dict) -> str:
    logger = get_run_logger()
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "business_problem": (
            "Predict presence of heart disease (target=1) from clinical attributes "
            "to support early screening decisions."
        ),
        "dataset_source": "Public heart disease dataset (UCI Cleveland style CSV mirrored on GitHub)",
        "dataset_path": str(DATA_FILE),
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "preprocessing": preprocess,
        "eda": eda,
    }
    path = REPORT_DIR / "pipeline_report.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Persisted full report at %s", path)
    return str(path)


@flow(name="heart-disease-data-pipeline", log_prints=True)
def heart_disease_pipeline() -> dict:
    logger = get_run_logger()
    logger.info("Starting heart disease data pipeline for Group 103")
    ingest = ingest_data_task()
    preprocess = preprocess_task()
    eda = eda_task()
    report_path = persist_report_task(preprocess, eda)
    summary = {
        "ingest": ingest,
        "preprocess_rows": preprocess["summary_statistics"]["rows"],
        "top_feature": eda["feature_importance"]["ranked"][0]["feature"],
        "report_path": report_path,
    }
    logger.info("Pipeline completed: %s", summary)
    return summary


if __name__ == "__main__":
    # Serves a deployment to Prefect Cloud and runs every 2 minutes.
    # Requires PREFECT_API_URL + PREFECT_API_KEY (or: prefect cloud login).
    heart_disease_pipeline.serve(
        name="heart-disease-pipeline-every-2-min",
        interval=120,
        tags=["group-103", "assignment-1", "heart-disease"],
        description="Automates preprocessing and EDA every 2 minutes for AIMLCZG549 Assignment 1",
    )
