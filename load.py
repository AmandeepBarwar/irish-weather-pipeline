import os

import psycopg
from dotenv import load_dotenv

from transform import run_transform

load_dotenv()   # read .env in the environment

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS weather_daily(
    city          TEXT NOT NULL,
    date          DATE NOT NULL,
    temp_max      NUMERIC,
    temp_min      NUMERIC,
    rain_mm       NUMERIC,
    extracted_on  DATE,
    loaded_at     TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (city, date)
)
"""


UPSERT = """
INSERT INTO weather_daily (city, date, temp_max, temp_min, rain_mm, extracted_on)
VALUES (%s, %s, %s, %s, %s, %s)
ON CONFLICT (city, date) DO UPDATE SET
    temp_max     = EXCLUDED.temp_max,
    temp_min     = EXCLUDED.temp_min,
    rain_mm      = EXCLUDED.rain_mm,
    extracted_on = EXCLUDED.extracted_on,
    loaded_at    = NOW();
"""



def get_connection():
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def load(df):
    df = df.copy()
    df['date'] = df['date'].dt.date
    df['extracted_on'] = df['extracted_on'].dt.date

    rows = list(df[["city", "date", "temp_max", "temp_min", "rain_mm", "extracted_on"]].itertuples(index=False, name=None))

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE)
            cur.executemany(UPSERT, rows)
            cur.execute("SELECT COUNT(*) FROM weather_daily")
            print("Rows in Table: ", cur.fetchone()[0])

if __name__ == "__main__":
    weather = run_transform()
    print("Rows of Table: ", len(weather))
    load(weather)