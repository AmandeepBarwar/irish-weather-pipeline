import os

import pandas as pd
import psycopg
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Irish Weather Pipeline", layout = "wide")

@st.cache_data(ttl=600)
def run_query(sql):
    with psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            columns = [col.name for col in cur.description]
            return pd.DataFrame(cur.fetchall(), columns=columns)


daily = run_query("""
    SELECT city, date, temp_max::float, temp_min::float, rain_mm::float
    FROM analytics.stg_weather
    ORDER BY date
""")

st.title("Irish Weather Dashboard")
st.caption(f"Data up to {daily['date'].max()} · refreshed daily by Airflow")

cities = st.multiselect("Choose cities", sorted(daily["city"].unique()),
                        default=sorted(daily["city"].unique()))
daily = daily[daily["city"].isin(cities)]

st.subheader("Max temperature per day (°C)")
temp_chart = daily.pivot(index="date", columns="city", values="temp_max")
st.line_chart(temp_chart)

st.subheader("Wettest city per day (mm)")
st.bar_chart(daily, x = "date", y = "rain_mm", color = "city")

rain_total = run_query("""
    SELECT city, total_rain_mm::float
    FROM analytics.city_weather_summary
""")

rain_total = rain_total[rain_total["city"].isin(cities)]

st.subheader("Total rain per city (mm)")
st.bar_chart(rain_total, x = "city", y = "total_rain_mm")

st.subheader("City Summary")
summary = run_query("SELECT * FROM analytics.city_weather_summary ORDER BY CITY")
st.dataframe(summary, hide_index=True)