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
    assert body["roll_number"] == "2025aa05171"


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


def test_openapi_and_docs():
    docs = client.get("/docs")
    assert docs.status_code == 200
    spec = client.get("/openapi.json").json()
    assert "/predict" in spec["paths"]
    assert "/pipeline/run" in spec["paths"]
    assert "/prefect/details" in spec["paths"]
    assert "post" in spec["paths"]["/predict"]
