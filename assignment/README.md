# AIMLCZG549 Assignment 1 — Group 103

Cloud-oriented Heart Disease Data Science / ML application with:

1. A Prefect data pipeline (ingest → preprocess → EDA → report), scheduled every 2 minutes on Prefect Cloud
2. A FastAPI service with OpenAPI (`/docs`, `/openapi.json`) for application access and prediction
3. Prefect Cloud built-in API retrieval for flow / deployment / run / work-pool details

**Group ID:** 103

| Member | Roll Number | Email | Contribution |
|---|---|---|---|
| KIRAN KUMAR DEVARA | 2025ab05105 | 2025ab05105@wilp.bits-pilani.ac.in | 100% |
| SANGEETH KUMAR R | 2025aa05457 | 2025aa05457@wilp.bits-pilani.ac.in | 100% |
| KADARMOHIDEEN N | 2025aa05257 | 2025aa05257@wilp.bits-pilani.ac.in | 100% |
| TARUN SINGHAL | 2025aa05171 | 2025aa05171@wilp.bits-pilani.ac.in | 100% |

Full table: `CONTRIBUTORS.md`.

Step-by-step run instructions and a request/response example for every API are in [HOW_TO.md](HOW_TO.md).

## Assignment context

The whole `assignment/` project is the Group 103 response to AIMLCZG549 Assignment 1. These two documents, in the repository root, are the context for every part of the project. Code, pipeline schedule, APIs, tests, the write-up, and the demo video have to stay inside the constraints they set.

| Document | What it governs |
|---|---|
| [Assignment 1 (3).pdf](<../Assignment 1 (3).pdf>) | Official brief: objectives, activities, marks, and the required deliverables |
| [inst.txt](../inst.txt) | Course instructions: deadline, late penalty, video upload, and who must submit |

### Constraints the project must meet

From [Assignment 1 (3).pdf](<../Assignment 1 (3).pdf>):

- Group work, 2–4 students, 15 marks, 3 weeks.
- Sub-objective 1 (10 marks): a cloud data-science pipeline — business problem, a public dataset, preprocessing, EDA, and DataOps. Preprocessing and EDA run on a schedule of every 2 minutes, with activity logs on a cloud dashboard.
- Sub-objective 2 (5 marks): read application details through built-in APIs, show at least four of those details, and test and document the APIs (sample requests and responses, HTTP status codes, screenshots).
- Deliver a write-up as `<groupid>.docx` or `<groupid>.pdf` (screenshots, explanation, and each member’s contribution) and a video of the full project.

From [inst.txt](../inst.txt):

- Upload the completed assignment as `103.docx` or `103.pdf` by 10 December.
- Upload the video to the shared Google Drive and share the link with access enabled.
- Each group member submits the completed assignment individually.
- A late submission loses 1 mark for each day past the deadline. The deadline is not extended.

Where the brief and `inst.txt` differ on who uploads, follow `inst.txt`: every member submits.

## Business problem (1.1)

- Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields?
- Decision the scores support: who to look at more closely in a screening setting.
- Label: target 1 means heart disease, target 0 means no heart disease.
- Every prediction response sets `educational_use_only` to true.

## Dataset (1.2)

- Source: public heart-disease CSV (UCI Cleveland-style schema), downloaded from a public GitHub mirror
- Local file: `data/heart.csv`
- Size: 303 rows × 14 columns

## Folder structure

```text
assignment/
  api/                 FastAPI app and request schemas
  data/heart.csv       Dataset
  flows/               Prefect flow (DataOps)
  src/                 Preprocess, EDA, model, Prefect client
  scripts/             Helper scripts
  tests/               Unit tests
  outputs/figures/     EDA charts
  outputs/reports/     Pipeline and Prefect JSON reports
  openapi.json         Exported OpenAPI spec
  requirements.txt
  .env.example         Prefect Cloud credentials template
  CONTRIBUTORS.md
  HOW_TO.md            Step-by-step run guide and API examples
  README.md
```

## Setup (Windows PowerShell)

Use a Python 3.10+ interpreter. Example with Anaconda Python 3.12:

```powershell
cd assignment
C:\Users\tarun\anaconda3\envs\python312\python.exe -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If activation is blocked:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Prefect Cloud login (how auth is handled)

Secrets stay in local `.env` (gitignored). Do **not** put the API key in source code.

### Option A — interactive login (recommended first time)

```powershell
prefect cloud login
```

Choose browser login or paste an API key, then select your workspace.

### Option B — `.env` file (good for scripts / API)

1. In Prefect Cloud UI create an API key: https://app.prefect.cloud  
2. Open your workspace dashboard and copy account / workspace IDs from the URL:  
   `https://app.prefect.cloud/account/<ACCOUNT_ID>/workspace/<WORKSPACE_ID>/dashboard`
3. Copy `.env.example` to `.env` and fill values:

```env
PREFECT_API_KEY=pnu_xxxxxxxx
PREFECT_API_URL=https://api.prefect.cloud/api/accounts/<ACCOUNT_ID>/workspaces/<WORKSPACE_ID>
```

4. Verify:

```powershell
prefect config view
python scripts\fetch_prefect_details.py
```

## Run the data pipeline once (local)

```powershell
python scripts\run_pipeline_once.py
```

Outputs:

- `outputs/reports/pipeline_report.json`
- `outputs/figures/univariate_age_chol.png`
- `outputs/figures/bivariate_age_thalach_target.png`
- `outputs/figures/correlation_heatmap.png`

## Schedule on Prefect Cloud every 2 minutes (1.5 DataOps)

Keep this process running so scheduled runs execute and appear on the Cloud dashboard:

```powershell
python flows\heart_pipeline.py
```

This creates deployment `heart-disease-pipeline-every-2-min` with `interval=120` seconds and serves it. Open the Prefect Cloud UI to view flows, deployments, logs, and run history.

## Run the FastAPI app (Sub-objective 2 + OpenAPI)

From the `assignment` folder:

The API listens on port **8081** (`API_HOST` / `API_PORT` in `src/config.py`).

```powershell
python -m api.main
```

Stop it from another terminal:

```powershell
python scripts\shutdown_api.py
```

Open:

| URL | Purpose |
|---|---|
| http://127.0.0.1:8081/ | Welcome |
| http://127.0.0.1:8081/docs | Swagger UI |
| http://127.0.0.1:8081/redoc | ReDoc |
| http://127.0.0.1:8081/openapi.json | OpenAPI JSON |

Export a static OpenAPI file:

```powershell
python scripts\export_openapi.py
```

## API endpoints

Listed in the order to follow on the Swagger page during the demo.

| Method | Path | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Business problem and group id |
| GET | `/dataset/summary` | Dataset shape and target counts |
| POST | `/pipeline/preprocess` | Summary stats, missing values, imputation, dtypes, normalization |
| POST | `/pipeline/eda` | Correlation, encoding, binning, feature importance |
| GET | `/figures` | EDA charts. Optional `name` renders one PNG |
| POST | `/pipeline/run` | Full preprocess + EDA pipeline and report write |
| GET | `/pipeline/report` | Latest saved pipeline report |
| GET | `/prefect/details` | Four Prefect Cloud details via built-in APIs |
| POST | `/predict` | Heart-disease prediction |

### Example predict request

```json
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

### Example predict response

```json
{
  "prediction": 1,
  "label": "heart_disease",
  "probabilities": {
    "no_heart_disease": 0.21,
    "heart_disease": 0.79
  },
  "educational_use_only": true
}
```

## Prefect built-in API details (3.1 / 3.2)

`GET /prefect/details` and `scripts/fetch_prefect_details.py` call Prefect Cloud REST APIs and return at least four application detail groups:

1. Flows
2. Deployments
3. Recent flow runs
4. Work pools

Saved copy: `outputs/reports/prefect_details.json`

## Tests

Pytest is included in `requirements.txt`.

```powershell
python -m pytest tests -q
```

## Mapping to assignment activities

| Activity | Where |
|---|---|
| 1.1 Business understanding | README + report `business_problem` |
| 1.2 Data ingestion | `data/heart.csv`, ingest task |
| 1.3 Preprocessing | `src/data_ops.py`, `POST /pipeline/preprocess` |
| 1.4 EDA | `src/data_ops.py`, `POST /pipeline/eda`, `outputs/figures` |
| 1.5 DataOps every 2 min | `flows/heart_pipeline.py` + Prefect Cloud dashboard |
| 3.1–3.2 Built-in APIs | `src/prefect_client.py`, `/prefect/details` |
| 3.3 API testing/docs | `/docs`, `openapi.json`, unit tests |

## Notes for submission document / video

Submission rules are the ones in [Assignment 1 (3).pdf](<../Assignment 1 (3).pdf>) and [inst.txt](../inst.txt): write-up as `103.pdf` or `103.docx` by 10 December, video on the shared drive, and an individual upload from each member.

- Capture Prefect Cloud dashboard screenshots (flow, deployment, scheduled runs, logs)
- Capture Swagger `/docs` request/response screenshots and HTTP status codes
- Member names, rolls, emails, and the 100% contribution of each person are in `CONTRIBUTORS.md`
