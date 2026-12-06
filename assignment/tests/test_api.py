import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert "docs" in body
    assert body["docs"] == "/docs"
    assert body["base_url"] == "http://127.0.0.1:8081"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["group_id"] == "103"
    assert "roll_number" not in body


def test_dataset_summary():
    response = client.get("/dataset/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["rows"] == 303
    assert body["columns"] == 14
    assert "target" in body["column_names"]


def test_preprocess_endpoint():
    response = client.post("/pipeline/preprocess")
    assert response.status_code == 200
    body = response.json()
    assert body["missing_values"]["total_missing"] == 0
    assert body["normalization"]["method"] == "min_max"
    assert "age" in body["data_types"]


def test_eda_endpoint():
    response = client.post("/pipeline/eda")
    assert response.status_code == 200
    body = response.json()
    assert "correlation" in body
    assert body["encoding"]["method"] == "one_hot"
    assert body["binning"]["n_bins"] == 4
    assert len(body["feature_importance"]["ranked"]) == 13
    assert Path(body["plots"]["univariate"]).exists()


def test_predict_valid():
    payload = {
        "age": 63,
        "sex": 1,
        "cp": 3,
        "trestbps": 145,
        "chol": 233,
        "fbs": 1,
        "restecg": 0,
        "thalach": 150,
        "exang": 0,
        "oldpeak": 2.3,
        "slope": 0,
        "ca": 0,
        "thal": 1,
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] in (0, 1)
    assert "probabilities" in body
    assert body["educational_use_only"] is True


def test_predict_invalid_age():
    payload = {
        "age": 0,
        "sex": 1,
        "cp": 1,
        "trestbps": 120,
        "chol": 200,
        "fbs": 0,
        "restecg": 0,
        "thalach": 150,
        "exang": 0,
        "oldpeak": 1.0,
        "slope": 1,
        "ca": 0,
        "thal": 2,
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_figures_default_renders_all():
    from PIL import Image
    import io

    response = client.get("/figures")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/png")
    assert response.content.startswith(b"\x89PNG")
    combined = Image.open(io.BytesIO(response.content))
    heights = []
    for name in (
        "univariate_age_chol.png",
        "bivariate_age_thalach_target.png",
        "correlation_heatmap.png",
    ):
        single = client.get("/figures", params={"name": name})
        heights.append(Image.open(io.BytesIO(single.content)).height)
    assert combined.height > sum(heights)


def test_figures_optional_name_renders_png():
    response = client.get("/figures", params={"name": "correlation_heatmap.png"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/png")
    assert response.content.startswith(b"\x89PNG")


def test_figures_unknown_name():
    response = client.get("/figures", params={"name": "missing.png"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Figure not found"


def test_openapi_and_docs():
    docs = client.get("/docs")
    assert docs.status_code == 200
    spec = client.get("/openapi.json").json()
    assert "/predict" in spec["paths"]
    assert "/pipeline/run" in spec["paths"]
    assert "/prefect/details" in spec["paths"]
    assert "post" in spec["paths"]["/predict"]
