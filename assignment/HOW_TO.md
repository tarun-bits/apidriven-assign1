# How to run Group 103

Run every command from the `assignment` folder. The API listens on **http://127.0.0.1:8081** (`API_HOST` and `API_PORT` in `src/config.py`).

## 1. Install

Use Python 3.10 or newer.

```powershell
cd assignment
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If activation is blocked, call the venv Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` includes the app, Prefect, and pytest.

## 2. Local setup each person does (`.env.example`)

The repo includes `assignment/.env.example`. It is a template only. It has no real key. Each group member creates their own `assignment/.env` on their machine. Git ignores `.env` (see the root `.gitignore`), so the key is never committed and is not shared through the repo.

Do this on every laptop after the install in section 1. One person's `.env` does not travel with a clone or a pull.

### What you can run without `.env`

These work with only the venv and `requirements.txt`:

- `python scripts\run_pipeline_once.py`
- `python -m api.main` and every route except `GET /prefect/details`
- `python scripts\export_openapi.py`
- `python -m pytest tests -q`

### What needs `.env`

These read `PREFECT_API_URL` and `PREFECT_API_KEY` from `assignment/.env`:

- `GET /prefect/details`
- `python flows\heart_pipeline.py` (registers and serves the every-2-minutes Cloud schedule)
- `python scripts\fetch_prefect_details.py`

`api/main.py`, `flows/heart_pipeline.py`, `scripts/fetch_prefect_details.py`, and `src/prefect_client.py` call `load_dotenv` on `assignment/.env`. Put the file in the `assignment` folder, next to `.env.example`, not in the repo root.

### Copy the template

From `assignment`:

```powershell
Copy-Item .env.example .env
```

Open `.env` in an editor. It starts as a copy of `.env.example`:

```env
# Copy this file to .env and fill values from Prefect Cloud.
# Never commit .env

# From https://app.prefect.cloud -> API Keys
PREFECT_API_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# From browser URL while on your workspace dashboard:
# https://app.prefect.cloud/account/<ACCOUNT_ID>/workspace/<WORKSPACE_ID>/dashboard
PREFECT_API_URL=https://api.prefect.cloud/api/accounts/<acountid>/workspaces/<workspaceid>
```

Replace the placeholders. Leave the variable names as they are. Do not add quotes around the values.

| Variable | Where it comes from | What to put |
|---|---|---|
| `PREFECT_API_KEY` | [Prefect Cloud](https://app.prefect.cloud) → your avatar → **API Keys** → **Create API key**. The key is shown once and starts with `pnu_`. | That key, on one line. Each person creates their own key. Do not paste someone else's key into chat, email, or git. |
| `PREFECT_API_URL` | Browser address bar on the **shared Group 103 workspace** dashboard. | `https://api.prefect.cloud/api/accounts/<ACCOUNT_ID>/workspaces/<WORKSPACE_ID>` using the two IDs from that URL. This is not the `app.prefect.cloud` page address. |

Workspace dashboard URL (IDs only, do not paste this into `.env`):

`https://app.prefect.cloud/account/<ACCOUNT_ID>/workspace/<WORKSPACE_ID>/dashboard`

Use the same workspace for the whole group so deployments and run history show on one dashboard. The API key stays personal.

Example after you fill it in (fake values):

```env
PREFECT_API_KEY=pnu_xxxxxxxx
PREFECT_API_URL=https://api.prefect.cloud/api/accounts/aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee/workspaces/11111111-2222-3333-4444-555555555555
```

### Check that this machine can reach Prefect

```powershell
prefect config view
python scripts\fetch_prefect_details.py
```

`fetch_prefect_details.py` prints flows, deployments, recent flow runs, and work pools, and writes `outputs/reports/prefect_details.json`.

If those variables are missing or still the placeholders, `GET /prefect/details` returns `503` and the script fails with: set `PREFECT_API_URL` and `PREFECT_API_KEY` in `assignment/.env` (see `.env.example`).

### Checklist for each member

1. Python 3.10+ venv and `pip install -r requirements.txt` (section 1).
2. `Copy-Item .env.example .env` inside `assignment`.
3. Own Prefect Cloud API key in `PREFECT_API_KEY`.
4. Shared workspace account and workspace IDs in `PREFECT_API_URL`.
5. `python scripts\fetch_prefect_details.py` succeeds.
6. Confirm `git status` does not list `.env` before any commit.

## 3. Run the data pipeline once

```powershell
python scripts\run_pipeline_once.py
```

This ingests `data/heart.csv`, preprocesses it, runs EDA, and writes:

- `outputs/reports/pipeline_report.json`
- `outputs/figures/univariate_age_chol.png`
- `outputs/figures/bivariate_age_thalach_target.png`
- `outputs/figures/correlation_heatmap.png`

## 4. Start the API

```powershell
python -m api.main
```

Leave that window open. From another terminal in `assignment`, stop it with:

```powershell
python scripts\shutdown_api.py
```

That finds the process listening on port 8081 and stops it. If the API is already stopped, the script says so and exits.

Then open:

| URL | What you get |
|---|---|
| http://127.0.0.1:8081/ | Welcome JSON |
| http://127.0.0.1:8081/docs | Swagger UI (try every route here) |
| http://127.0.0.1:8081/redoc | ReDoc |
| http://127.0.0.1:8081/openapi.json | OpenAPI document |

Export the same OpenAPI document to `openapi.json` without leaving the server up:

```powershell
python scripts\export_openapi.py
```

## 5. Schedule the pipeline every 2 minutes

In a second terminal, from `assignment`, with `.env` set:

```powershell
python flows\heart_pipeline.py
```

Keep this process running. It registers deployment `heart-disease-pipeline-every-2-min` (`interval=120` seconds, tags `group-103`, `assignment-1`, `heart-disease`) and serves it. Runs, logs, and history show on the Prefect Cloud dashboard.

`python scripts\run_pipeline_once.py` is a single local run. It does not start the 2-minute schedule.

## 6. Tests

```powershell
python -m pytest tests -q
```

## API reference

The operations below, and the groups on http://127.0.0.1:8081/docs, follow the demo from top to bottom.

| Demo step | Call |
|---|---|
| 1. Introduction | `GET /`, then `GET /health` |
| 2. Data ingestion (1.2) | `GET /dataset/summary` |
| 3. Preprocessing (1.3) | `POST /pipeline/preprocess` |
| 4. Exploratory analysis (1.4) | `POST /pipeline/eda`, then `GET /figures` |
| 5. Pipeline report | `POST /pipeline/run`, then `GET /pipeline/report` |
| 6. Prefect Cloud details (1.5, 3.1, 3.2) | `GET /prefect/details` |
| 7. Prediction | `POST /predict` |

Base URL: `http://127.0.0.1:8081`

Examples below use that host. In PowerShell, set it once:

```powershell
$base = "http://127.0.0.1:8081"
```

POST `/pipeline/preprocess`, `/pipeline/eda`, and `/pipeline/run` take no body. Paths in JSON responses are absolute paths on the machine that ran the request. The files themselves are under `outputs/figures/` and `outputs/reports/`.

Large JSON bodies are trimmed in this file. Swagger and the saved reports have the full payload.

### GET `/`

Welcome message. No request body.

```http
GET / HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod "$base/"
```

`200 OK`

```json
{
  "message": "Heart Disease Data Science API - Group 103",
  "docs": "/docs",
  "openapi": "/openapi.json",
  "base_url": "http://127.0.0.1:8081"
}
```


### GET `/health`

Activity 1.1, business understanding. No request body.

- Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields?
- Decision the scores support: who to look at more closely in a screening setting.
- Label: target 1 means heart disease, target 0 means no heart disease.
- Every prediction response sets `educational_use_only` to true.

```http
GET /health HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod "$base/health"
```

`200 OK`

```json
{
  "status": "ok",
  "group_id": "103",
  "business_problem": "Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields? Decision the scores support: who to look at more closely in a screening setting. Label: target 1 means heart disease, target 0 means no heart disease. Every prediction response sets educational_use_only to true."
}
```


### GET `/dataset/summary`

Dataset shape and target counts. No request body.

```http
GET /dataset/summary HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod "$base/dataset/summary"
```

`200 OK`

```json
{
  "rows": 303,
  "columns": 14,
  "column_names": [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal", "target"
  ],
  "missing_values": 0,
  "target_counts": {
    "1": 165,
    "0": 138
  }
}
```


### POST `/pipeline/preprocess`

Summary statistics, missing values, median imputation, dtypes, and min-max normalization. No request body.

```http
POST /pipeline/preprocess HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod -Method Post "$base/pipeline/preprocess"
```

`200 OK`. `describe` has the same keys for every column; only `age` is shown here. `normalized_sample` returns the first 5 rows.

```json
{
  "summary_statistics": {
    "rows": 303,
    "columns": 14,
    "column_names": ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal", "target"],
    "describe": {
      "age": {
        "count": 303.0,
        "mean": 54.3663,
        "std": 9.0821,
        "min": 29.0,
        "25%": 47.5,
        "50%": 55.0,
        "75%": 61.0,
        "max": 77.0
      }
    }
  },
  "missing_values": {
    "total_missing": 0,
    "per_column": { "age": 0, "sex": 0, "target": 0 }
  },
  "imputation": {
    "age": { "count": 0, "strategy": "median", "value": null },
    "trestbps": { "count": 0, "strategy": "median", "value": null },
    "chol": { "count": 0, "strategy": "median", "value": null },
    "thalach": { "count": 0, "strategy": "median", "value": null },
    "oldpeak": { "count": 0, "strategy": "median", "value": null }
  },
  "data_types": {
    "age": "int64",
    "sex": "int64",
    "cp": "int64",
    "trestbps": "int64",
    "chol": "int64",
    "fbs": "int64",
    "restecg": "int64",
    "thalach": "int64",
    "exang": "int64",
    "oldpeak": "float64",
    "slope": "int64",
    "ca": "int64",
    "thal": "int64",
    "target": "int64"
  },
  "normalization": {
    "method": "min_max",
    "columns": ["age", "trestbps", "chol", "thalach", "oldpeak"],
    "feature_range": [0.0, 1.0],
    "data_min": [29.0, 94.0, 126.0, 71.0, 0.0],
    "data_max": [77.0, 200.0, 564.0, 202.0, 6.2]
  },
  "normalized_sample": [
    {
      "age": 0.7083,
      "trestbps": 0.4811,
      "chol": 0.2443,
      "thalach": 0.6031,
      "oldpeak": 0.371
    }
  ]
}
```


### POST `/pipeline/eda`

Correlation, one-hot encoding, age binning, feature importance, and the three plots. No request body.

```http
POST /pipeline/eda HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod -Method Post "$base/pipeline/eda"
```

`200 OK`. The correlation object is a matrix of `age`, `trestbps`, `chol`, `thalach`, `oldpeak`, and `target`. One row is shown. `age_bin_sample` returns the first 8 rows.

```json
{
  "correlation": {
    "age": {
      "age": 1.0,
      "trestbps": 0.2794,
      "chol": 0.2137,
      "thalach": -0.3985,
      "oldpeak": 0.21,
      "target": -0.2254
    }
  },
  "encoding": {
    "method": "one_hot",
    "input_columns": ["sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal"],
    "n_output_features": 25
  },
  "binning": {
    "column": "age",
    "n_bins": 4,
    "edges": [28.952, 41.0, 53.0, 65.0, 77.0],
    "counts": {
      "(28.951, 41.0]": 29,
      "(41.0, 53.0]": 99,
      "(53.0, 65.0]": 142,
      "(65.0, 77.0]": 33
    }
  },
  "feature_importance": {
    "ranked": [
      { "feature": "cp", "importance": 0.150919 },
      { "feature": "thalach", "importance": 0.123442 },
      { "feature": "oldpeak", "importance": 0.113717 }
    ]
  },
  "plots": {
    "univariate": "<assignment>/outputs/figures/univariate_age_chol.png",
    "bivariate": "<assignment>/outputs/figures/bivariate_age_thalach_target.png",
    "correlation_heatmap": "<assignment>/outputs/figures/correlation_heatmap.png"
  },
  "age_bin_sample": [
    { "age": "63", "age_bin": "(53.0, 65.0]" },
    { "age": "37", "age_bin": "(28.951, 41.0]" }
  ]
}
```

`ranked` lists all 13 features, highest importance first. `encoding.output_columns` lists the 25 one-hot names (`sex_0`, `sex_1`, `cp_0` … `thal_3`).


### GET `/figures`

Renders the generated EDA figures as a PNG, including in the Swagger UI at `/docs`. No request body. `name` is an optional query parameter. Omit it to get one PNG with every figure and its title stacked. Set `name` to get that one figure.

| Name | Title |
|---|---|
| `univariate_age_chol.png` | Univariate: Age distribution and cholesterol boxplot |
| `bivariate_age_thalach_target.png` | Bivariate: Age vs Max Heart Rate by Target |
| `correlation_heatmap.png` | Correlation heatmap (numeric + target) |

All figures (`Content-Type: image/png`). Open this URL, or execute it from http://127.0.0.1:8081/docs :

http://127.0.0.1:8081/figures

```http
GET /figures HTTP/1.1
Host: 127.0.0.1:8081
```

One figure (`Content-Type: image/png`):

http://127.0.0.1:8081/figures?name=correlation_heatmap.png

```http
GET /figures?name=correlation_heatmap.png HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-WebRequest "$base/figures?name=correlation_heatmap.png" -OutFile correlation_heatmap.png
```

`200 OK` with PNG bytes in both cases. Swagger renders that image inline.

`404 Not Found` for an unknown name:

```json
{ "detail": "Figure not found" }
```

`404 Not Found` when a figure has not been generated yet:

```json
{ "detail": "Figure not generated yet. Run POST /pipeline/eda or /pipeline/run" }
```


### POST `/pipeline/run`

Runs preprocessing and EDA, writes `outputs/reports/pipeline_report.json`, and returns a short summary. No request body.

```http
POST /pipeline/run HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod -Method Post "$base/pipeline/run"
```

`200 OK`

```json
{
  "status": "completed",
  "report_path": "<assignment>/outputs/reports/pipeline_report.json",
  "started_at_utc": "2026-12-05T12:01:09.769864+00:00",
  "finished_at_utc": "2026-12-05T12:01:10.689928+00:00",
  "plots": {
    "univariate": "<assignment>/outputs/figures/univariate_age_chol.png",
    "bivariate": "<assignment>/outputs/figures/bivariate_age_thalach_target.png",
    "correlation_heatmap": "<assignment>/outputs/figures/correlation_heatmap.png"
  }
}
```


### GET `/pipeline/report`

Returns the last report written by `POST /pipeline/run` or `python scripts\run_pipeline_once.py`. No request body.

```http
GET /pipeline/report HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod "$base/pipeline/report"
```

`200 OK`. The body is `outputs/reports/pipeline_report.json`. Top-level fields:

```json
{
  "business_problem": "Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields? Decision the scores support: who to look at more closely in a screening setting. Label: target 1 means heart disease, target 0 means no heart disease. Every prediction response sets educational_use_only to true.",
  "dataset_source": "Public heart disease dataset (UCI Cleveland style CSV mirrored on GitHub)",
  "dataset_path": "<assignment>/data/heart.csv",
  "started_at_utc": "2026-12-05T14:47:07.699551+00:00",
  "finished_at_utc": "2026-12-05T14:47:07.699551+00:00",
  "preprocessing": {},
  "eda": {}
}
```

`preprocessing` matches `POST /pipeline/preprocess`. `eda` matches `POST /pipeline/eda`.

`404 Not Found` when no report exists yet:

```json
{
  "detail": "No pipeline report found. Run POST /pipeline/run first."
}
```


### GET `/prefect/details`

Flows, deployments, recent flow runs, and work pools from the Prefect Cloud REST API. No request body. Requires `.env`.

```http
GET /prefect/details HTTP/1.1
Host: 127.0.0.1:8081
```

```powershell
Invoke-RestMethod "$base/prefect/details"
```

`200 OK`. Counts and the first items of each list. The route also writes `outputs/reports/prefect_details.json`. A live workspace returns its own ids and names.

```json
{
  "flow_count": 1,
  "deployment_count": 1,
  "recent_flow_run_count": 20,
  "work_pool_count": 0,
  "flows": [
    {
      "id": "054be803-cba5-47e3-840c-428bbd2b5983",
      "name": "heart-disease-data-pipeline",
      "created": "2026-12-05T12:10:12.025202Z"
    }
  ],
  "deployments": [
    {
      "id": "269736a6-f9bd-4036-907d-2dae221ab3cd",
      "name": "heart-disease-pipeline-every-2-min",
      "flow_id": "054be803-cba5-47e3-840c-428bbd2b5983",
      "paused": false,
      "schedule": {
        "interval": 120.0,
        "anchor_date": "2026-12-05T12:10:42.666294Z",
        "timezone": "UTC"
      }
    }
  ],
  "recent_flow_runs": [
    {
      "id": "06b141f3-218d-7e38-8000-9e1a574a1a92",
      "name": "capable-horse",
      "state_type": "SCHEDULED",
      "start_time": null
    }
  ],
  "work_pools": []
}
```

Each list in the live response contains up to 5 items. `recent_flow_run_count` is the number returned by the Prefect filter (up to 20), not the length of the trimmed `recent_flow_runs` array.

`503 Service Unavailable` when Prefect Cloud cannot be reached or `.env` is missing `PREFECT_API_URL` / `PREFECT_API_KEY`:

```json
{
  "detail": "Prefect Cloud unavailable: Set PREFECT_API_URL and PREFECT_API_KEY in assignment/.env (see .env.example). Or run: prefect cloud login"
}
```


### POST `/predict`

Heart-disease prediction from one patient record. `Content-Type: application/json`. Extra fields are rejected.

Field limits: `age` 1–120, `sex` 0–1, `cp` 0–3, `trestbps` 50–250, `chol` 50–600, `fbs` 0–1, `restecg` 0–2, `thalach` 50–250, `exang` 0–1, `oldpeak` 0–10, `slope` 0–2, `ca` 0–4, `thal` 0–3.

```http
POST /predict HTTP/1.1
Host: 127.0.0.1:8081
Content-Type: application/json

{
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
  "thal": 1
}
```

```powershell
$body = @{
  age = 63; sex = 1; cp = 3; trestbps = 145; chol = 233; fbs = 1
  restecg = 0; thalach = 150; exang = 0; oldpeak = 2.3; slope = 0
  ca = 0; thal = 1
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$base/predict" -ContentType "application/json" -Body $body
```

`200 OK`

```json
{
  "prediction": 1,
  "label": "heart_disease",
  "probabilities": {
    "no_heart_disease": 0.1671,
    "heart_disease": 0.8329
  },
  "educational_use_only": true
}
```

`prediction` is `0` or `1`. `label` is `no_heart_disease` or `heart_disease`. This model is for the assignment only.

`422 Unprocessable Entity` when a field is missing or outside its range (example: `"age": 0`). The body is a `detail` list naming the field.


### GET `/docs`, GET `/redoc`, GET `/openapi.json`

```http
GET /docs HTTP/1.1
Host: 127.0.0.1:8081
```

| Method and path | Status | Body |
|---|---|---|
| `GET /docs` | `200 OK` | Swagger HTML |
| `GET /redoc` | `200 OK` | ReDoc HTML |
| `GET /openapi.json` | `200 OK` | OpenAPI 3.1 JSON for every route above. A copy is `openapi.json` in this folder. |

```powershell
Invoke-RestMethod "$base/openapi.json"
```
