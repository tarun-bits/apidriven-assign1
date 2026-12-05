import json
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from api.schemas import HealthResponse, PatientInput, PredictResponse
from src.config import API_HOST, API_PORT, EMAIL, FIGURE_DIR, GROUP_ID, REPORT_DIR, ROLL_NUMBER
from src.data_ops import load_dataset, run_eda, run_full_pipeline, run_preprocessing
from src.model import predict_patient
from src.prefect_client import fetch_application_details

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

app = FastAPI(
    title="Heart Disease Data Science API",
    description=(
        "Group 103 cloud-oriented heart disease DS/ML application. "
        "Exposes preprocessing, EDA, prediction, and Prefect application details."
    ),
    version="1.0.0",
    contact={"name": ROLL_NUMBER, "email": EMAIL},
    servers=[{"url": f"http://{API_HOST}:{API_PORT}", "description": "Local API"}],
)


@app.get("/", tags=["Welcome"])
def home():
    return {
        "message": "Heart Disease Data Science API - Group 103",
        "docs": "/docs",
        "openapi": "/openapi.json",
        "base_url": f"http://{API_HOST}:{API_PORT}",
    }


@app.get("/health", response_model=HealthResponse, tags=["Welcome"])
def health():
    return HealthResponse(
        status="ok",
        group_id=GROUP_ID,
        roll_number=ROLL_NUMBER,
        business_problem=(
            "Predict presence of heart disease from clinical attributes "
            "to support early screening."
        ),
    )


@app.get("/dataset/summary", tags=["Data"])
def dataset_summary():
    df = load_dataset()
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "target_counts": {str(k): int(v) for k, v in df["target"].value_counts().items()},
    }


@app.post("/pipeline/preprocess", tags=["Pipeline"])
def preprocess():
    return run_preprocessing()


@app.post("/pipeline/eda", tags=["Pipeline"])
def eda():
    return run_eda()


@app.post("/pipeline/run", tags=["Pipeline"])
def run_pipeline():
    report = run_full_pipeline()
    return {
        "status": "completed",
        "report_path": str(REPORT_DIR / "pipeline_report.json"),
        "started_at_utc": report["started_at_utc"],
        "finished_at_utc": report["finished_at_utc"],
        "plots": report["eda"]["plots"],
    }


@app.get("/pipeline/report", tags=["Pipeline"])
def latest_report():
    path = REPORT_DIR / "pipeline_report.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="No pipeline report found. Run POST /pipeline/run first.")
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/figures/{name}", tags=["Pipeline"])
def get_figure(name: str):
    allowed = {
        "univariate_age_chol.png",
        "bivariate_age_thalach_target.png",
        "correlation_heatmap.png",
    }
    if name not in allowed:
        raise HTTPException(status_code=404, detail="Figure not found")
    path = FIGURE_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Figure not generated yet. Run POST /pipeline/eda or /pipeline/run")
    return FileResponse(path)


@app.post("/predict", response_model=PredictResponse, tags=["Model"])
def predict(payload: PatientInput):
    return predict_patient(payload.model_dump())


@app.get("/prefect/details", tags=["Prefect"])
def prefect_details():
    try:
        details = fetch_application_details()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Prefect Cloud unavailable: {exc}") from exc
    return details


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=API_HOST, port=API_PORT)
