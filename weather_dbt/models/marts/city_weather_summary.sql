SELECT 
city,
COUNT(*) AS DAYS,
ROUND(AVG(temp_max), 1) AS avg_max_temp,
ROUND(AVG(temp_min), 1) AS avg_min_temp,
SUM(rain_mm) AS total_rain_mm,
COUNT(*) FILTER (WHERE is_rainy_day) as rainy_days
FROM {{ ref('stg_weather') }}
GROUP BY city
ORDER BY city