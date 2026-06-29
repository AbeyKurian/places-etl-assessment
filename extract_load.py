import os

import pandas as pd
import requests
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

API_URL = "https://services2.arcgis.com/5I7u4SJE1vUr79JC/arcgis/rest/services/UniversityChapters_Public/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=json"

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("BQ_DATASET_ID", "raw")
TABLE_ID = os.getenv("BQ_TABLE_ID", "du_university_chapters_raw")
LOCATION = os.getenv("BQ_LOCATION", "EU")


def fetch_api_data():
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    return response.json()


def transform_features(data):
    rows = []

    for feature in data.get("features", []):
        attributes = feature.get("attributes", {})
        geometry = feature.get("geometry", {})

        chapter_id = attributes.get("ChapterID")
        chapter_name = attributes.get("University_Chapter")

        if not chapter_id or not chapter_name:
            continue

        row = {
            "chapter_id": chapter_id,
            "chapter_name": chapter_name,
            "city": attributes.get("City"),
            "state": attributes.get("State"),
            "longitude": geometry.get("x"),
            "latitude": geometry.get("y"),
        }

        rows.append(row)

    return rows


def load_to_bigquery(rows):
    if not PROJECT_ID:
        raise ValueError("GCP_PROJECT_ID is missing. Please set it in your .env file.")

    df = pd.DataFrame(rows)

    client = bigquery.Client(project=PROJECT_ID)

    dataset = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset.location = LOCATION
    client.create_dataset(dataset, exists_ok=True)

    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE"
    )

    job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
    job.result()

    print(f"Loaded {len(df)} rows into {table_ref}")


def main():
    print("Fetching data from Ducks Unlimited API...")
    data = fetch_api_data()

    print("Transforming API response...")
    rows = transform_features(data)

    print(f"Transformed {len(rows)} rows.")

    print("Loading data into BigQuery...")
    load_to_bigquery(rows)


if __name__ == "__main__":
    main()