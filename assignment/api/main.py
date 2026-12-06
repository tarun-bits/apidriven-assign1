import io
import json
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

load_dotenv(ROOT / ".env")

from api.schemas import HealthResponse, PatientInput, PredictResponse
from src.config import API_HOST, API_PORT, BUSINESS_PROBLEM, FIGURE_DIR, GROUP_ID, REPORT_DIR
from src.data_ops import load_dataset, run_eda, run_full_pipeline, run_preprocessing
from src.model import predict_patient
from src.prefect_client import fetch_application_details

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

# Tag order is the screen-recording order. Swagger UI follows this list top to bottom.
OPENAPI_TAGS = [
    {
        "name": "1. Introduction",
        "description": "Open the demo. Group 103, then the business problem (activity 1.1).",
    },
    {
        "name": "2. Data ingestion",
        "description": "Activity 1.2. Show the public dataset the pipeline ingests.",
    },
    {
        "name": "3. Preprocessing",
        "description": "Activity 1.3. Summary statistics, missing values, imputation, data types, normalization.",
    },
    {
        "name": "4. Exploratory analysis",
        "description": "Activity 1.4. Correlation, encoding, binning, feature importance, then the charts.",
    },
    {
        "name": "5. Pipeline report",
        "description": "Run the same steps as one pipeline pass and read the saved report.",
    },
    {
        "name": "6. Prefect Cloud details",
        "description": "Activities 1.5, 3.1, and 3.2. Four application details from Prefect's built-in API.",
    },
    {
        "name": "7. Prediction",
        "description": "Score one patient. Show HTTP 200, and HTTP 422 for a value the schema rejects.",
    },
]

app = FastAPI(
    title="Heart Disease Data Science API",
    description=(
        "**Group 103 cloud-oriented heart disease DS/ML application.** "
        "Operations are listed in demo order, from the business problem through "
        "preprocessing, EDA, the Prefect Cloud details, and a prediction.\n\n"
        "**Group 103**\n\n"
        "Each member contributed 100% to the assignment.\n\n"
        "| Member | Roll Number | Email | Contribution |\n"
        "|---|---|---|---|\n"
        "| KIRAN KUMAR DEVARA | 2025ab05105 | 2025ab05105@wilp.bits-pilani.ac.in | 100% |\n"
        "| SANGEETH KUMAR R | 2025aa05457 | 2025aa05457@wilp.bits-pilani.ac.in | 100% |\n"
        "| KADARMOHIDEEN N | 2025aa05257 | 2025aa05257@wilp.bits-pilani.ac.in | 100% |\n"
        "| TARUN SINGHAL | 2025aa05171 | 2025aa05171@wilp.bits-pilani.ac.in | 100% |"
    ),
    version="1.0.0",
    servers=[{"url": f"http://{API_HOST}:{API_PORT}", "description": "Local API"}],
    openapi_tags=OPENAPI_TAGS,
)

# Path order inside the OpenAPI document. Combined with the tags above, Swagger lists calls top to bottom in demo order.
DEMO_PATH_ORDER = [
    "/",
    "/health",
    "/dataset/summary",
    "/pipeline/preprocess",
    "/pipeline/eda",
    "/figures",
    "/pipeline/run",
    "/pipeline/report",
    "/prefect/details",
    "/predict",
]


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    from fastapi.openapi.utils import get_openapi

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        tags=OPENAPI_TAGS,
        servers=app.servers,
    )
    paths = schema.get("paths", {})
    schema["paths"] = {path: paths[path] for path in DEMO_PATH_ORDER if path in paths}
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi


@app.get(
    "/",
    tags=["1. Introduction"],
    summary="Group 103 welcome",
    description=(
        "Start of the demo. Names the application and points at /docs and /openapi.json. "
        "No request body."
    ),
)
def home():
    return {
        "message": "Heart Disease Data Science API - Group 103",
        "docs": "/docs",
        "openapi": "/openapi.json",
        "base_url": f"http://{API_HOST}:{API_PORT}",
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["1. Introduction"],
    summary="Business problem and group id",
    description=(
        "Activity 1.1, business understanding.\n\n"
        "- Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields?\n"
        "- Decision the scores support: who to look at more closely in a screening setting.\n"
        "- Label: target 1 means heart disease, target 0 means no heart disease.\n"
        "- Every prediction response sets educational_use_only to true.\n\n"
        "The body returns status, group id 103, and this business problem."
    ),
)
def health():
    return HealthResponse(
        status="ok",
        group_id=GROUP_ID,
        business_problem=BUSINESS_PROBLEM,
    )


@app.get(
    "/dataset/summary",
    tags=["2. Data ingestion"],
    summary="Dataset shape, columns, and target counts",
    description=(
        "Activity 1.2. The file is data/heart.csv, a public UCI Cleveland-style table, 303 rows by 14 columns. "
        "It is stored locally and read on every run, so the two-minute schedule does not depend on a download. "
        "load_dataset strips whitespace and a leading BOM from column names. "
        "On this file the target counts are 165 with disease and 138 without, and missing values are 0."
    ),
)
def dataset_summary():
    df = load_dataset()
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "target_counts": {str(k): int(v) for k, v in df["target"].value_counts().items()},
    }


@app.post(
    "/pipeline/preprocess",
    tags=["3. Preprocessing"],
    summary="Stats, missing values, median imputation, types, min-max",
    description=(
        "Activity 1.3, on the raw table, in this order. "
        "Summary statistics come from pandas describe, before any scaling. "
        "Missing counts are next. Median imputation then runs only on the five continuous columns "
        "(age, trestbps, chol, thalach, oldpeak). Median is used because cholesterol has a long upper tail "
        "and a mean would follow those outliers. This file has no missing cells, so each count is 0, "
        "and the step is still recorded. Data types are reported after that step. "
        "Min-max scaling to the range 0–1 is applied only to those continuous columns. "
        "Categorical codes are not scaled, because they are labels, not magnitudes. No request body."
    ),
)
def preprocess():
    return run_preprocessing()


@app.post(
    "/pipeline/eda",
    tags=["4. Exploratory analysis"],
    summary="Correlation, one-hot encoding, age bins, feature importance",
    description=(
        "Activity 1.4. Pearson correlation uses only the continuous columns plus target. "
        "Correlation on integer category codes would treat those codes as a scale. "
        "The eight categorical columns are one-hot encoded, with unknown categories ignored, into 25 columns. "
        "Age is cut into four equal-width bins. "
        "Feature importance is a random forest of 200 trees, max depth 8, random_state 42, "
        "fit on the original 13 columns so each input has one score. "
        "The serving model is a separate pipeline: it one-hots the categoricals and standard-scales the numerics. "
        "No request body. The next operation renders the three charts."
    ),
)
def eda():
    return run_eda()


@app.post(
    "/pipeline/run",
    tags=["5. Pipeline report"],
    summary="Run preprocessing and EDA, write the report",
    description=(
        "One local pass of the same steps the Prefect flow runs: ingest, preprocess, EDA, "
        "then write outputs/reports/pipeline_report.json and the three figures. "
        "This call does not start the every-2-minutes cloud schedule. "
        "That schedule is the deployment heart-disease-pipeline-every-2-min, interval 120 seconds, "
        "served by python flows/heart_pipeline.py. No request body."
    ),
)
def run_pipeline():
    report = run_full_pipeline()
    return {
        "status": "completed",
        "report_path": str(REPORT_DIR / "pipeline_report.json"),
        "started_at_utc": report["started_at_utc"],
        "finished_at_utc": report["finished_at_utc"],
        "plots": report["eda"]["plots"],
    }


@app.get(
    "/pipeline/report",
    tags=["5. Pipeline report"],
    summary="Latest saved pipeline report",
    description=(
        "The report written by POST /pipeline/run or python scripts/run_pipeline_once.py. "
        "preprocessing matches the preprocessing operation. eda matches the EDA operation. "
        "business_problem is stored on the artifact. Returns 404 when no report has been written yet."
    ),
)
def latest_report():
    path = REPORT_DIR / "pipeline_report.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="No pipeline report found. Run POST /pipeline/run first.")
    return json.loads(path.read_text(encoding="utf-8"))


FIGURES = (
    {
        "name": "univariate_age_chol.png",
        "title": "Univariate: Age distribution and cholesterol boxplot",
    },
    {
        "name": "bivariate_age_thalach_target.png",
        "title": "Bivariate: Age vs Max Heart Rate by Target",
    },
    {
        "name": "correlation_heatmap.png",
        "title": "Correlation heatmap (numeric + target)",
    },
)


def _figure_path(name: str) -> Path:
    path = FIGURE_DIR / name
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="Figure not generated yet. Run POST /pipeline/eda or /pipeline/run",
        )
    return path


def _title_font(size: int) -> ImageFont.ImageFont:
    for path in (r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _combined_png() -> bytes:
    """One PNG so Swagger UI can render every figure the same way it renders one."""
    panels: list[tuple[str, Image.Image]] = []
    for item in FIGURES:
        panels.append((item["title"], Image.open(_figure_path(item["name"])).convert("RGBA")))
    font = _title_font(22)
    pad = 24
    title_gap = 12
    section_gap = 28
    width = max(image.width for _, image in panels) + pad * 2
    height = pad
    for title, image in panels:
        title_box = font.getbbox(title)
        title_height = title_box[3] - title_box[1]
        height += title_height + title_gap + image.height + section_gap
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    y = pad
    for title, image in panels:
        draw.text((pad, y), title, fill="black", font=font)
        title_box = font.getbbox(title)
        y += (title_box[3] - title_box[1]) + title_gap
        canvas.paste(image, (pad, y), image)
        y += image.height + section_gap
        image.close()
    buffer = io.BytesIO()
    canvas.save(buffer, format="PNG")
    return buffer.getvalue()


@app.get(
    "/figures",
    tags=["4. Exploratory analysis"],
    summary="Univariate, bivariate, and correlation charts",
    description=(
        "The three EDA charts. Univariate is the age histogram and the cholesterol box plot. "
        "Bivariate is age against maximum heart rate, colored by target. "
        "The heatmap is the correlation matrix. Omit name to stack all three in one PNG. "
        "Set name to univariate_age_chol.png, bivariate_age_thalach_target.png, "
        "or correlation_heatmap.png for a single chart. Returns 404 for an unknown name, "
        "or when the figures have not been generated yet."
    ),
    response_class=Response,
    responses={
        200: {
            "description": "PNG of every figure, or one figure when name is set.",
            "content": {"image/png": {"schema": {"type": "string", "format": "binary"}}},
        }
    },
)
def get_figures(
    name: str | None = Query(
        default=None,
        description="Optional figure file name. Omit to render every figure in one PNG.",
    ),
):
    if name is not None and name.strip():
        match = next((item for item in FIGURES if item["name"] == name), None)
        if match is None:
            raise HTTPException(status_code=404, detail="Figure not found")
        return FileResponse(_figure_path(match["name"]), media_type="image/png")
    return Response(content=_combined_png(), media_type="image/png")


@app.post(
    "/predict",
    response_model=PredictResponse,
    tags=["7. Prediction"],
    summary="Score one patient",
    description=(
        "Random forest, 200 trees, max depth 8, random_state 42, inside a ColumnTransformer. "
        "Continuous columns are standard-scaled. Categorical columns are one-hot encoded, "
        "so chest-pain type is not treated as a number. "
        "A body that breaks the field limits returns 422. age must be from 1 to 120, so age 0 is rejected. "
        "educational_use_only is always true. The sample body in the schema is a valid 200."
    ),
)
def predict(payload: PatientInput):
    return predict_patient(payload.model_dump())


@app.get(
    "/prefect/details",
    tags=["6. Prefect Cloud details"],
    summary="Flows, deployments, runs, and work pools",
    description=(
        "Activities 1.5, 3.1, and 3.2. This route calls four Prefect Cloud built-in endpoints: "
        "POST /flows/filter, /deployments/filter, /flow_runs/filter, and /work_pools/filter. "
        "The four groups in the response are the application details. "
        "The deployment is heart-disease-pipeline-every-2-min, interval 120 seconds, not paused. "
        "Work pools are empty because a local process serves the runs, rather than a push work pool. "
        "An empty work-pool list is still the fourth detail. Returns 503 when .env has no Prefect credentials. "
        "The API key is not part of this response. After this call, open the Prefect Cloud dashboard "
        "and show the same deployment, a Completed run, and that run's logs."
    ),
)
def prefect_details():
    try:
        details = fetch_application_details()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Prefect Cloud unavailable: {exc}") from exc
    return details


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=API_HOST, port=API_PORT)
