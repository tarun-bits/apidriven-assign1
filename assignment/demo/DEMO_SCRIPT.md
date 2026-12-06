# Screen-recording script

Open http://127.0.0.1:8081/docs. Have Prefect Cloud in another tab. Leave `python flows\heart_pipeline.py` running so a run is completed. Keep `.env` and the API key off screen.

**Show** is what is on the screen. **Say** is what you speak. Read each assignment line as written, then point at the screen that shows it. At each activity, switch from Swagger to the source file named below, then come back.

## Objective

**Show:** the top of Swagger, title and the Group 103 table.

**Say:** This is Group 103, Assignment 1 demo for API Driven Cloud Native Solutions.

We built a Cloud-based Data Science / Machine Learning application. It includes two parts. First, Design and Development of a Data Pipeline. This includes data ingestion, preprocessing, exploratory data analysis, and monitoring activities. Second, API Access, where we access the application's details using APIs.

## Sub-objective 1. Design and Development of a Data Pipeline

### 1.1 Business Understanding

**Show:** under **1. Introduction**, execute **GET /health**. Leave the response up.

**Say:** We start with 1.1, Business Understanding. Here we identify a business problem in the area of data science.

The problem is early screening for heart disease.

Question: is heart disease present, given age, chest pain, blood pressure, cholesterol, and related fields?

Decision the scores support: who to look at more closely in a screening setting.

Label: target 1 means heart disease, target 0 means no heart disease.

Every prediction response sets educational_use_only to true.

The response shows status ok, group id 103, and this business problem. The status code is 200.

**Show:** `src/config.py`, the `BUSINESS_PROBLEM` constant. Then `api/main.py`, the `health` function.

**Say:** The four points are one string, `BUSINESS_PROBLEM`, in `src/config.py`. `GET /health` does not build that text itself. It returns status ok, group id 103 from `GROUP_ID`, and that constant.

### 1.2 Data Ingestion

**Show:** under **2. Data ingestion**, execute **GET /dataset/summary**.

**Say:** Now moving to 1.2, Data Ingestion. For the identified problem, we find an appropriate dataset from a public repository (Ex: Kaggle), and we make sure the dataset has sufficient records to carry out a meaningful data science experiment.

`data/heart.csv` has 303 rows and 14 columns. Target 1 has 165 records, and target 0 has 138. The status code is 200.

**Show:** `src/config.py`, `DATA_FILE`. Then `src/data_ops.py`, `load_dataset`.

**Say:** `DATA_FILE` points at `data/heart.csv`. `load_dataset` reads that file with pandas on every call. It strips spaces and a leading BOM from the column names, so the header is stable. The API route and the Prefect task both call this same function.

### 1.3 Data Pre-processing

**Show:** under **3. Preprocessing**, execute **POST /pipeline/preprocess**. Scroll `summary_statistics`, `missing_values`, `imputation`, `data_types`, then `normalization`.

**Say:** Now moving to 1.3, Data Pre-processing. Here we perform activities such as displaying summary statistics, checking for missing values, imputing missing data for numeric columns, displaying data types, and normalizing data.

Age is 29 to 77. Cholesterol is 126 to 564. Missing values are 0, so imputation fills nothing. oldpeak is a float, and the rest are integers. The numeric columns are scaled from 0 to 1. The status code is 200.

**Show:** `src/data_ops.py`, `run_preprocessing`.

**Say:** `POST /pipeline/preprocess` calls `run_preprocessing`. That function loads the CSV, then runs five steps in order: `summary_statistics`, `missing_value_report`, `impute_numeric_missing`, `data_types_report`, and `normalize_numeric`. Imputation uses the median, and only on age, trestbps, chol, thalach, and oldpeak. Normalization is min-max, so those columns land between 0 and 1. The original file is not overwritten.

### 1.4 Exploratory Data Analysis (EDA)

**Show:** under **4. Exploratory analysis**, execute **POST /pipeline/eda**. Scroll `correlation`, `encoding`, `binning`, then `feature_importance`. Then execute **GET /figures**.

**Say:** Now moving to 1.4, Exploratory Data Analysis. We conduct EDA to include calculating correlation coefficients, identifying correlations between numeric and/or categorical features, binning, encoding, assessing feature importance, and visualizing data using charts and graphs for univariate and bivariate analyses.

Maximum heart rate with the target is about 0.42. Oldpeak with the target is about minus 0.43. Age has four bins, and the largest, 53 to 65, has 142 records. Categorical columns become 25 one-hot columns. Feature importance: cp is first, about 0.151, then maximum heart rate, oldpeak, ca, and thal. The charts are age and cholesterol, age against maximum heart rate by target, and the correlation heatmap. The status code is 200.

**Show:** `src/data_ops.py`, `run_eda`.

**Say:** `POST /pipeline/eda` calls `run_eda`. Correlation is Pearson, and only on the continuous columns plus target, so a category code is not treated as a number. `encode_categoricals` one-hot encodes the eight categorical columns. `bin_age` cuts age into four equal-width bins. `feature_importance` fits a random forest of 200 trees, max depth 8, on the original 13 columns, so each input has one score. The three `save_` functions write the PNGs that `GET /figures` returns.

### 1.5 DataOps

**Show:** under **5. Pipeline report**, execute **POST /pipeline/run**, then **GET /pipeline/report**. Switch to Prefect Cloud. Show deployment `heart-disease-pipeline-every-2-min`, interval 120 seconds, one Completed run, then that run's logs.

**Say:** Now moving to 1.5, DataOps. We implement workflows to automate activities from steps 1.3 and 1.4 within a data pipeline. We schedule these workflows to run every 2 minutes, logging all activity details and displaying them on a Cloud dashboard.

The report contains the preprocessing and the EDA. The status code is 200. The deployment interval is 120 seconds. The logs show ingest, preprocessing, and EDA.

**Show:** `flows/heart_pipeline.py`. Point at the four `@task` functions, then the `@flow`, then `heart_disease_pipeline.serve` at the bottom.

**Say:** The cloud schedule is this file, not the Swagger call. `POST /pipeline/run` only writes one local report. The every-2-minutes run is `heart_disease_pipeline.serve`, deployment name `heart-disease-pipeline-every-2-min`, interval 120.

The flow is four tasks. `ingest-data` calls `load_dataset` and retries once. `preprocess-data` calls `run_preprocessing`. `run-eda` calls `run_eda`. `persist-report` writes `outputs/reports/pipeline_report.json`, including `BUSINESS_PROBLEM`. Each task logs through Prefect's run logger, and those lines are the activity log on the dashboard. `serve` runs this process locally. It does not send the work to a work pool.

## Sub-objective 2. API Access

**Show:** back on Swagger, group **6. Prefect Cloud details**.

**Say:** Now moving to sub objective 2, which is API Access. Our FastAPI route reads the running application from Prefect Cloud's built-in REST API.

### 3.1 Retrieve Key Application Details

**Show:** execute **GET /prefect/details**. Scroll the top of the response: the four counts, then `flows`.

**Say:** We start with 3.1, Retrieve Key Application Details. We use built-in APIs to access important application information, for example flow, deployment, and so on.

`GET /prefect/details` does not store a copy of the cloud state. It calls Prefect Cloud with the workspace URL and a Bearer API key from `.env`. The key stays off screen.

It sends four POST filters: `/flows/filter`, `/deployments/filter`, `/flow_runs/filter`, and `/work_pools/filter`. Each filter asks for up to 20 records. Flow runs are sorted by start time, newest first.

The flow is `heart-disease-data-pipeline`. That name is the `@flow` in `flows/heart_pipeline.py`. The deployment is `heart-disease-pipeline-every-2-min`. The status code is 200.

**Show:** `src/prefect_client.py`, `fetch_application_details`. Then `api/main.py`, `prefect_details`.

**Say:** The route is a thin wrapper. `prefect_details` calls `fetch_application_details`. That function reads `PREFECT_API_URL` and `PREFECT_API_KEY`, then POSTs the four filters with `Authorization: Bearer`. It keeps `id`, `name`, `paused`, `schedule`, and `state_type`, and trims each list to 5. It also writes `outputs/reports/prefect_details.json`. If the URL or the key is missing, the exception becomes HTTP 503. The key is not copied into the JSON.

### 3.2 Display Application Details

**Show:** the same response. Point at `deployments`, then `recent_flow_runs`, then `work_pools`.

**Say:** Now moving to 3.2, Display Application Details. We present at least four application details retrieved via APIs.

The four details are flows, deployments, recent flow runs, and work pools. The counts above the lists are how many Prefect returned. Each list on this page is trimmed to the first 5.

On the deployment, `flow_id` is the same id as the flow, so the schedule is attached to that flow. `paused` is false, so the schedule is active. `schedule.interval` is 120 seconds, timezone UTC. That interval is the `serve` call: `heart_disease_pipeline.serve`, name `heart-disease-pipeline-every-2-min`, interval 120. `serve` runs the flow in the local process every 2 minutes. It is not a separate worker pulling jobs.

On a flow run, `state_type` is Prefect's run state. COMPLETED means that run finished ingest, preprocessing, and EDA. SCHEDULED means the next interval is waiting, and `start_time` is null until it starts. The run `name` is Prefect's generated name, not our flow name.

Work pools are the fourth detail. This list is empty, and `work_pool_count` is 0. A work pool is what a Prefect worker polls. We do not use one, because `serve` executes the runs itself. An empty list is still a successful read of that API.

If `.env` has no Prefect URL or API key, this same route returns 503. The key is never in the body.

### 3.3 API Testing and Documentation

**Show:** the finished `/prefect/details` call, request and response together, status 200. Then under **7. Prediction**, execute **POST /predict** and show 200. Set `age` to 0 and execute again to show 422.

**Say:** Now moving to 3.3, API Testing and Documentation. We use Swagger UI at `/docs`. Each call shows the request, the response, and the HTTP status code.

`/prefect/details` returned 200, with the four Prefect groups in the body. Predict also returns 200. Prediction 1 means heart disease is present, and the label is `heart_disease`. `educational_use_only` is true.

Age must be from 1 to 120. Age 0 fails schema validation and returns 422.

**Show:** `api/schemas.py`, `PatientInput`, with `age` ge 1 and le 120. Then `src/model.py`, `predict_patient`.

**Say:** Swagger rejects age 0 before the model runs. `PatientInput` sets the field limits, and FastAPI returns 422 when a value is outside them. A valid body reaches `predict_patient`. That function uses a scikit-learn pipeline: standard-scale the numeric columns, one-hot the categorical columns, then a random forest of 200 trees, max depth 8. The response always sets `educational_use_only` to true.

**Show:** `tests/test_api.py`. Point at `TestClient(app)`, then `test_health`, `test_predict_valid`, and `test_predict_invalid_age`. Then `tests/test_data_ops.py`, `test_load_dataset` and `test_impute_when_missing_injected`.

**Say:** The same checks also run as unit tests, without Swagger. `tests/test_api.py` uses FastAPI's `TestClient` on the app in this process. It does not call Prefect Cloud. `test_health` expects 200, group id 103, and no roll number. `test_predict_valid` expects 200 and `educational_use_only` true. `test_predict_invalid_age` posts age 0 and expects 422. `test_dataset_summary`, `test_preprocess_endpoint`, `test_eda_endpoint`, and the figure tests cover the other routes we executed.

`tests/test_data_ops.py` calls the functions directly. `test_load_dataset` expects 303 rows and 14 columns. `test_impute_when_missing_injected` blanks one cholesterol value and expects the median fill. `test_normalize_and_encode_and_bin` checks min-max, one-hot, and four age bins.

**Show:** a terminal in the `assignment` folder. Run `python -m pytest tests -q`. Leave the summary on screen.

**Say:** That is the full unit-test run. Eleven tests are in `tests/test_api.py` and five are in `tests/test_data_ops.py`. The summary is 16 passed.

## Close

**Show:** the top of Swagger.

**Say:** That covers sub objective 1, activities 1.1 to 1.5, and sub objective 2, activities 3.1 to 3.3.

We are Group 103: Kiran Kumar Devara, Sangeeth Kumar R, Kadarmohideen N, and Tarun Singhal. Each of us contributed 100 percent.
