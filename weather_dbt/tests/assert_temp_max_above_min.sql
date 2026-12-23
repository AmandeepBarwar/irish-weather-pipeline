SELECT *
FROM {{ ref('stg_weather') }}
WHERE temp_max < temp_min