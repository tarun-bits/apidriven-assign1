# Screen-recording script

**Do** lines are cues for you. Do not read them aloud.

Read only the highlighted paragraphs. Read each one straight through.

## Before you start

**Do:** Open http://127.0.0.1:8081/docs. Keep Prefect Cloud open in another tab. Leave `python flows\heart_pipeline.py` running, with one completed run. Do not open `.env`, and do not show the API key.

## Objective

**Do:** Show the top of Swagger: the title and the Group 103 table. The address bar should show `127.0.0.1:8081`.

> This is Group 103. This is our Assignment 1 demo for API Driven Cloud Native Solutions.
>
> The API and the pipeline are running on this machine. Prefect Cloud keeps the deployment, the run history, and the logs. The work has two parts. First, the data pipeline: ingestion, preprocessing, exploratory analysis, and the scheduled run. Second, API access to that running application.

## Sub-objective 1. Design and Development of a Data Pipeline

### 1.1 Business Understanding

**Do:** Under **1. Introduction**, execute **GET /health**. Leave the response up.

> Activity 1.1 is business understanding.
>
> The problem is early screening for heart disease. The question is whether heart disease is present, given age, chest pain, blood pressure, cholesterol, and the related fields. The scores support a decision about who to look at more closely in a screening setting. Target 1 means heart disease. Target 0 means no heart disease.
>
> The status is ok, the group id is 103, and the status code is 200.

**Do:** Open `src/config.py` and show `BUSINESS_PROBLEM`. Then open `api/main.py` and show the `health` function.

> The question, the decision, and the label are stored in `BUSINESS_PROBLEM` in `src/config.py`. `GET /health` returns that text as it is, with status ok and group id 103 from `GROUP_ID`.

### Project setup, structure, and stack

**Do:** Show the `assignment` folder. Point along `api`, `src`, `flows`, `data`, `tests`, `outputs`, and `requirements.txt`. Do not open `.env`.

> Before data ingestion, this is how the project is set up.
>
> We use a local virtual environment, `.venv`, and we install from `requirements.txt`. Two processes are running on this machine. `python -m api.main` is this Swagger page, on localhost, port 8081. `python flows\heart_pipeline.py` registers the schedule with Prefect Cloud and runs the flow locally. The API key is in a local environment file, and we are not opening that file.
>
> The code is split by job. `api` is the FastAPI app and the request schemas. `src` is the shared logic: config, the dataset and EDA functions, the model, and the Prefect Cloud client. `flows` is the scheduled pipeline. `data` holds `heart.csv`. `tests` are the unit tests. `outputs` holds the charts and the JSON reports.
>
> The stack is Python. FastAPI, with Uvicorn and Pydantic, serves the API, checks the request body, and generates this Swagger page. pandas reads and transforms the CSV. scikit-learn fits the models. matplotlib and seaborn draw the charts. Prefect records the runs and the logs in Prefect Cloud. pytest runs the tests.

### 1.2 Data Ingestion

**Do:** Under **2. Data ingestion**, execute **GET /dataset/summary**.

> Activity 1.2 is data ingestion.
>
> The file is `data/heart.csv`, a UCI Cleveland-style table stored in this project. It has 303 rows and 14 columns. Target 1 has 165 records, and target 0 has 138. The status code is 200.

**Do:** Open `src/config.py` at `DATA_FILE`, then `src/data_ops.py` at `load_dataset`.

> `DATA_FILE` points at `data/heart.csv`. `load_dataset` reads that file with pandas on every call. It strips spaces and a leading BOM from the column names, so the header is stable. The API route and the Prefect task both call this same function.

### 1.3 Data Pre-processing

**Do:** Under **3. Preprocessing**, execute **POST /pipeline/preprocess**. Scroll through summary statistics, missing values, imputation, data types, and normalization.

> Activity 1.3 is preprocessing.
>
> Age runs from 29 to 77. Cholesterol runs from 126 to 564. Total missing is 0. This file has no missing cells, so the median step records a count of 0. We still use the median, because cholesterol has a long upper tail and a mean would follow those outliers. `oldpeak` is a float, and the other columns are integers. The scaling method is min-max, and the range is 0 to 1. The status code is 200.

**Do:** Open `src/data_ops.py` at `run_preprocessing`.

> `POST /pipeline/preprocess` calls `run_preprocessing`. That function loads the CSV, then runs five steps in order: summary statistics, the missing-value report, median imputation, the data-types report, and normalization. Imputation uses the median, and only on age, trestbps, chol, thalach, and oldpeak. Min-max scaling describes the dataset in this report. The prediction model is a separate pipeline, and it standard-scales inside that pipeline. The original file is not overwritten.

### 1.4 Exploratory Data Analysis (EDA)

**Do:** Under **4. Exploratory analysis**, execute **POST /pipeline/eda**. Scroll correlation, encoding, binning, and feature importance. Then execute **GET /figures**.

> Activity 1.4 is exploratory analysis.
>
> Maximum heart rate with the target is about 0.42. Oldpeak with the target is about minus 0.43. That matrix is Pearson correlation, and only on the continuous columns plus target, so a category code is not treated as a scale.
>
> Age is cut into four equal-width bins. The bin above 53 up to 65 has 142 records. Age 53 is in the previous bin. The eight categorical columns become 25 one-hot columns.
>
> For feature importance, cp is first, about 0.151, then maximum heart rate, oldpeak, ca, and thal. This forest is a separate fit on the original 13 columns, so cp is still one numeric code and gets one score. The prediction model one-hot encodes cp instead.
>
> The charts are the age distribution and the cholesterol box plot, age against maximum heart rate by target, and the correlation heatmap. The status code is 200.

**Do:** Open `src/data_ops.py` at `run_eda`. Show `correlation_matrix`, `encode_categoricals`, `bin_age`, `feature_importance`, and the three `save_` functions.

> `POST /pipeline/eda` calls `run_eda`. Those functions produce the blocks we just went through. The three save functions write the PNGs that `GET /figures` returns.

### 1.5 DataOps

**Do:** Under **5. Pipeline report**, execute **POST /pipeline/run**, then **GET /pipeline/report**. Then switch to Prefect Cloud. Show deployment `heart-disease-pipeline-every-2-min`, the 120-second interval, one Completed run, and that run's logs.

> Activity 1.5 is DataOps.
>
> The report contains the preprocessing and the EDA. The status code is 200. This Swagger call writes one local report. It does not start the schedule.
>
> On the dashboard, the deployment interval is 120 seconds. The logs for this completed run show ingest, preprocessing, and EDA.

**Do:** Open `flows/heart_pipeline.py`. Show the four `@task` functions, the `@flow`, and `heart_disease_pipeline.serve` at the bottom.

> The schedule is this file. `POST /pipeline/run` writes one local report. The every-two-minutes run is `heart_disease_pipeline.serve`. The deployment name is `heart-disease-pipeline-every-2-min`, and the interval is 120 seconds.
>
> The flow has four tasks. `ingest-data` calls `load_dataset` and retries once. `preprocess-data` calls `run_preprocessing`. `run-eda` calls `run_eda`. `persist-report` writes `outputs/reports/pipeline_report.json`, including the business problem. Each task logs through Prefect's run logger, and those lines are what we saw on the dashboard. `serve` runs the flow in this process and sends the logs to Prefect Cloud. It does not hand the run to a work pool.

## Sub-objective 2. API Access

**Do:** Go back to Swagger, group **6. Prefect Cloud details**.

> Sub-objective 2 is API access. This FastAPI route reads the running application from Prefect Cloud's REST API.

### 3.1 Retrieve Key Application Details

**Do:** Execute **GET /prefect/details**. Scroll the four counts, then the flow name. Keep the API key out of view.

> Activity 3.1 is retrieving the application details.
>
> Every call reads Prefect Cloud live. We send the workspace URL and a Bearer API key. The key is not part of this response. We also save the response as a local JSON file.
>
> The call sends four POST filters: flows, deployments, flow runs, and work pools. Each filter asks for up to 20 records. Flow runs are sorted by start time, newest first.
>
> The flow name is `heart-disease-data-pipeline`. That is the flow in `flows/heart_pipeline.py`. The deployment is `heart-disease-pipeline-every-2-min`. The status code is 200.

**Do:** Open `src/prefect_client.py` at `fetch_application_details`, then `api/main.py` at `prefect_details`.

> The route is a thin wrapper. `prefect_details` calls `fetch_application_details`. That function reads the Prefect URL and API key, then POSTs the four filters with a Bearer token. Flows keep id and name. Deployments keep paused and schedule. Runs keep state type. Each list is trimmed to 5. It writes `outputs/reports/prefect_details.json`. If the URL or the key is missing, the route returns 503. The key is not copied into the JSON.

### 3.2 Display Application Details

**Do:** Stay on the same response. Show `deployments`, then `recent_flow_runs`, then `work_pools`. If `paused`, the run state, or the work-pool count differ from the words below, say the value in the response instead.

> Activity 3.2 is displaying those details.
>
> The four details are flows, deployments, recent flow runs, and work pools. The counts above the lists are how many Prefect returned, up to 20. Each list here is the first 5.
>
> On the deployment, `flow_id` matches the flow, so the schedule is attached to that flow. Paused is false, so the schedule is active. The interval is 120 seconds, timezone UTC. That interval comes from the serve call. The flow runs in this local process every 2 minutes. A separate worker is not pulling the job.
>
> On the flow run, the state is COMPLETED. That means the run finished ingest, preprocessing, and EDA. The run name is generated by Prefect. It is not our flow name.
>
> Work pools are the fourth detail. The work-pool count is 0. A work pool is what a Prefect worker polls. This deployment does not use one, because serve executes the runs itself. An empty list is still a successful read of that API.
>
> If the Prefect URL or API key were missing, this same route would return 503. The key is never in the body.

### 3.3 API Testing and Documentation

**Do:** Keep the finished `/prefect/details` call visible, with status 200. Under **7. Prediction**, execute **POST /predict** with the sample body. Then set `age` to 0 and execute again, so the status is 422.

> Activity 3.3 is API testing and documentation. This page is Swagger, at `/docs`. Each call shows the request, the response, and the HTTP status code.
>
> The Prefect details call returned 200, with the four Prefect groups in the body. Predict returns 200. For this sample, the prediction is 1, so heart disease is present, and the label is `heart_disease`. The body also has the two class probabilities.
>
> Age must be from 1 to 120. Age 0 returns 422.

**Do:** Open `api/schemas.py` at `PatientInput`, age from 1 to 120. Then open `src/model.py` at `predict_patient` and `build_model`.

> Pydantic on `PatientInput` rejects age 0 before the model runs. FastAPI returns 422. Swagger only displays that result. A valid body reaches `predict_patient`. That pipeline standard-scales the numeric columns, one-hot encodes the categorical columns, then runs a random forest of 200 trees, max depth 8. This is separate from the min-max scaling in the preprocessing report.

**Do:** Open `tests/test_api.py`. Show `TestClient`, `test_health`, `test_predict_valid`, and `test_predict_invalid_age`. Then open `tests/test_data_ops.py` at `test_load_dataset` and `test_impute_when_missing_injected`.

> These routes are also covered by unit tests, in this process, without calling Prefect Cloud. `tests/test_api.py` uses FastAPI's `TestClient`. `test_health` expects 200, group id 103, and no roll number. `test_predict_valid` expects 200, a prediction of 0 or 1, and probabilities in the body. `test_predict_invalid_age` posts age 0 and expects 422. The dataset, preprocess, EDA, and figure tests cover the other routes we executed.
>
> `tests/test_data_ops.py` calls the functions directly. `test_load_dataset` expects 303 rows and 14 columns. `test_impute_when_missing_injected` blanks one cholesterol value and expects the median fill. That is how we know imputation works on a file that currently has no missing cells. `test_normalize_and_encode_and_bin` checks min-max, one-hot encoding, and four age bins.

**Do:** In a terminal in the `assignment` folder, run `python -m pytest tests -q`. Leave the summary visible.

> This is the full unit-test run. Eleven tests are in `tests/test_api.py` and five are in `tests/test_data_ops.py`. The summary is 16 passed.

## Close

**Do:** Show the top of Swagger.

> That covers sub-objective 1, activities 1.1 to 1.5, and sub-objective 2, activities 3.1 to 3.3.
>
> We are Group 103: Kiran Kumar Devara, Sangeeth Kumar R, Kadarmohideen N, and Tarun Singhal. Each of us contributed 100 percent.
