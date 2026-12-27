from datetime import datetime, timedelta
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

PROJECT = "/opt/airflow/project"
DBT = "/opt/airflow/dbt_venv/bin/dbt"
DBT_ARGS = f"--project-dir {PROJECT}/weather_dbt --profiles-dir {PROJECT}/weather_dbt"

default_args = {
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id = "irish_weather_pipeline",
    description = "Extract weather from API, load to postgres and transform and test from dbt",
    start_date = datetime(2026, 12, 1),
    schedule = "0 7 * * *",
    catchup = False,
    default_args = default_args,
    tags = ["weather", "portfolio"]
) as dag:

    extract = BashOperator(
        task_id = "extract",
        bash_command = f"cd {PROJECT} && python extract.py",
    )

    load = BashOperator(
        task_id = "load",
        bash_command = f"cd {PROJECT} && python load.py",
    )

    dbt_run = BashOperator(
        task_id = "dbt_run",
        bash_command = f"{DBT} run {DBT_ARGS}",
    )

    dbt_test = BashOperator(
        task_id = "dbt_test",
        bash_command = f"{DBT} test {DBT_ARGS}"
    )

    extract>>load>>dbt_run>>dbt_test