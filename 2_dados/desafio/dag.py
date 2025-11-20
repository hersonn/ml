from datetime import datetime
import os
import shutil
import kagglehub

from airflow import DAG
from airflow.operators.python import PythonOperator

def extract(**_):
    print("Extracting data...")
    folder_path = "tmp"

    # If the tmp folder exists, delete it
    if os.path.exists(folder_path):
        shutil.rmtree(folder_path)

    # Create a fresh directory
    os.makedirs(folder_path)
    print(f"Recreated directory: {os.path.abspath(folder_path)}")

    # Set KAGGLEHUB_CACHE to the current directory
    os.environ["KAGGLEHUB_CACHE"] = os.path.join(os.getcwd(), "tmp")

    # Download dataset
    path = kagglehub.dataset_download(dataset)
    print("Path to dataset files:", path)

    return path


def transform(**_):
    """Replace with real transformation logic."""
    print("Transforming data...")


def load(**_):
    """Replace with real load logic."""
    print("Loading data...")


with DAG(
    dag_id="etl_movies",
    start_date=datetime(2025, 11, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["etl"],
) as dag:
    extract_task = PythonOperator(task_id="extract", python_callable=extract)
    transform_task = PythonOperator(task_id="transform", python_callable=transform)
    load_task = PythonOperator(task_id="load", python_callable=load)

    extract_task >> transform_task >> load_task
