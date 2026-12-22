import json

from datetime import date
import requests
from pathlib import Path

URL = "https://api.open-meteo.com/v1/forecast"

CITIES = {
    "Dublin": (53.35, -6.26),
    "Cork": (51.90, -8.47),
    "Galway": (53.27, -9.05),
    "Limerick": (52.66, -8.63),
    "Waterford": (52.26, -7.11), 
}

RAW_DIR = Path("data/raw")

def fetch_weather(lat, lon):
    parameters = {
        'latitude': lat,
        'longitude': lon,
        'daily': 'temperature_2m_max,temperature_2m_min,sunrise,sunset,rain_sum',
        'hourly': 'temperature_2m',
        'timezone': 'Europe/London',
        'past_days': 7,
        'forecast_days': 1,
    }

    response = requests.get(URL, params=parameters, timeout=30)
    response.raise_for_status()
    return response.json()

def save_raw(city, data):
    RAW_DIR.mkdir(parents = True, exist_ok = True)
    file_path = RAW_DIR / f"{city.lower()}_{date.today()}.json"
    file_path.write_text(json.dumps(data, indent = 2))
    return file_path

if __name__ == "__main__":
    for city, (lat,lon) in CITIES.items():
        data = fetch_weather(lat, lon)
        path = save_raw(city, data)
        daily = data['daily']
        print(f"\n{city} -> saved to {path}")
        for i, day in enumerate(daily['time']):
            print(f"{day}: max {daily['temperature_2m_max'][i]}°C   "
                  f"min {daily['temperature_2m_min'][i]}°C   "
                  f"rain {daily['rain_sum'][i]}mm   "
                  f"sunrise {daily['sunrise'][i]}   "
                  f"sunset {daily['sunset'][i]}"
            )
