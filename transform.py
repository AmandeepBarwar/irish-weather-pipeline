import json
import pandas as pd
from pathlib import Path


files = Path('data/raw').glob('*.json')

all_dfs = []

for file in files:
    city = file.stem.split('_')[0]
    extracted_on = file.stem.split('_')[1]

    with open (file) as f:
        daata = json.load(f)


    df_ = pd.DataFrame(daata['daily'])
    df_["city"] = city
    df_["extracted_on"] = extracted_on

    all_dfs.append(df_)

weather = pd.concat(all_dfs, ignore_index=True)
print(weather.shape)
print(weather[['city', 'time', 'extracted_on']].head(20))


# data cleaning

weather = weather.rename(columns = {
    "time": "date",
    "temperature_2m_max": "temp_max",
    "temperature_2m_min": "temp_min",
    "rain_sum": "rain_mm",
})

weather['date'] = pd.to_datetime(weather['date'])
weather['rain_mm'] = weather['rain_mm'].fillna(weather['precipitation_sum'])
weather['extracted_on'] = pd.to_datetime(weather['extracted_on'])

weather = weather[["city", "date", "temp_max", "temp_min", "rain_mm", "extracted_on"]]

weather['city'] = weather['city'].str.title()
print(weather.columns)

# Removing Duplicates

print('Duplicates Before: ', weather.duplicated(subset=["city", "date"]).sum())


weather = weather.sort_values('extracted_on')
weather = weather.drop_duplicates(subset = ['city', 'date'], keep = 'last')
weather = weather.sort_values(['city', 'date'])

print('Duplicates After: ', weather.duplicated(subset = ('city', 'date'), keep = 'last').sum())
print("Cleaned Rows: ", len(weather))
print(weather[weather['city'] =='Cork'])