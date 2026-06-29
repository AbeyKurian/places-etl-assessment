# Ducks Unlimited University Chapters ETL Pipeline

This repository contains a simple end-to-end ETL pipeline developed as part of the Places for People Data Engineer technical assessment.
The pipeline extracts university chapter data from the Ducks Unlimited University Chapters REST API, transforms the JSON response into a structured format, loads the raw data into Google BigQuery, and uses dbt to build a cleaned analytics table with built-in data quality tests.


## Architecture


                     Ducks Unlimited API
                              │
                              ▼
                  Python ETL (Extract & Load)
                              │
                              ▼
                  BigQuery Raw Dataset (raw)
                              │
                              ▼
                    dbt Staging Model
                              │
                              ▼
              BigQuery Analytics Dataset
                              │
                              ▼
                  dbt Data Quality Tests
```

---

## Features

* Extracts university chapter data from the Ducks Unlimited REST API
* Parses nested JSON into a tabular structure
* Loads raw data into Google BigQuery
* Uses dbt for SQL-based transformations
* Performs data quality validation using dbt tests
* Removes duplicate Chapter IDs using SQL window functions
* Uses environment variables to avoid hardcoded configuration
* Can be executed locally by any reviewer using their own Google Cloud project

---

## Technologies Used

* Python 3
* Requests
* Pandas
* Google Cloud BigQuery
* google-cloud-bigquery
* dbt
* dbt-bigquery
* Git / GitHub

---

## Data Extracted

The pipeline extracts the following fields from the API:

* Chapter ID
* Chapter Name
* City
* State
* Longitude
* Latitude

---

## BigQuery Structure

The Python ETL loads data into the raw layer:


<PROJECT_ID>.raw.du_university_chapters_raw


dbt builds the cleaned analytics table:


<PROJECT_ID>.analytics.stg_chapters

## Project Structure

places-etl/
│
├── extract_load.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
└── dbt_project/
    ├── dbt_project.yml
    ├── profiles.yml.example
    └── models/
        ├── sources.yml
        ├── schema.yml
        └── stg_chapters.sql
```

# Setup Instructions

## 1. Clone the repository

```bash
git clone <repository-url>
cd places-etl
```

---

## 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

---

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Authenticate with Google Cloud

```bash
gcloud auth application-default login
```

---

## 5. Create a `.env` file

Create a file named `.env` in the project root.

Example:

```env
GCP_PROJECT_ID=<your-gcp-project-id>
BQ_DATASET_ID=raw
BQ_TABLE_ID=du_university_chapters_raw
BQ_LOCATION=EU
```

---

## 6. Configure dbt

Copy dbt_project/profiles.yml.example to your local dbt profiles directory (~/.dbt/profiles.yml) and replace <your-gcp-project-id> with your own Google Cloud project ID.

Update the project ID and any required settings for your own Google Cloud environment.

---

# Running the Pipeline

## Execute the Python ETL

From the project root:

```bash
python extract_load.py
```

This will:

* Call the Ducks Unlimited REST API
* Extract the required fields
* Transform the JSON response
* Create the raw BigQuery dataset (if it does not already exist)
* Load the data into the raw BigQuery table

---

## Execute dbt

Navigate to the dbt project:

```bash
cd dbt_project
```

Validate the connection:

```bash
dbt debug
```

Run the transformation:

```bash
dbt run
```

Execute the data quality tests:

```bash
dbt test
```

---

## Data Quality

The following dbt tests are implemented:

* `chapter_id` is not null
* `chapter_id` is unique
* `chapter_name` is not null
* `state` is not null
* `latitude` is not null
* `longitude` is not null

During development, the unique test detected a duplicate `chapter_id` (`WI-0351`) in the source API data.

The staging model resolves this by deduplicating records using:

* `ROW_NUMBER()`
* `QUALIFY`

before loading the analytics table.

---

## Design Decisions

* Python is used for API extraction and loading because dbt is designed primarily for warehouse transformations rather than REST API ingestion.
* dbt is used for the transformation layer because it provides modular SQL models, dependency management, source definitions, and built-in testing.
* Raw and analytics datasets are separated to maintain a clear distinction between ingested source data and transformed reporting-ready data.
* Environment variables are used instead of hardcoded project values, allowing the solution to run in any Google Cloud project.

---

## Future Improvements

Given additional time, I would consider adding:

* Structured application logging
* Unit tests for the Python transformation functions
* GitHub Actions for CI/CD
* Incremental dbt models
* Retry logic for API failures
* Additional dbt source freshness checks
* Automated documentation generation using `dbt docs`

---

## Notes

This project was developed to demonstrate a simple, reproducible ETL workflow using Python, Google BigQuery, and dbt. The solution prioritises clarity, maintainability, and ease of execution for reviewers while remaining within the scope of the assessment.
