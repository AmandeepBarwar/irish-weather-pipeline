SELECT
    city || '_' || date::text          AS weather_id,
    city,
    date,
    temp_max,
    temp_min,
    temp_max - temp_min                AS temp_range,
    rain_mm,
    CASE
        WHEN rain_mm >= 1 THEN TRUE
        ELSE FALSE
    END                                AS is_rainy_day,
    extracted_on,
    loaded_at
FROM {{ source('raw', 'weather_daily') }}