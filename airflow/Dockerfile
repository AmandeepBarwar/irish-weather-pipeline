FROM apache/airflow:3.4.1-python3.12

RUN pip install --no-cache-dir pandas requests "psycopg[binary]" python-dotenv

RUN python -m venv /opt/airflow/dbt_venv && \
    /opt/airflow/dbt_venv/bin/pip install --no-cache-dir dbt-postgres
