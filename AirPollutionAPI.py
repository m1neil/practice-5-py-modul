import requests
import pandas as pd
from datetime import datetime

class AirPollutionAPI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.url = "http://api.openweathermap.org/data/2.5/air_pollution/history"

    def get_data(self, lat, lon, start, end):
        params = {
            "lat": lat,
            "lon": lon,
            "start": start,
            "end": end,
            "appid": self.api_key
        }

        response = requests.get(self.url, params=params)

        if response.status_code != 200:
            print("Помилка API:", response.status_code)
            print(response.text)
            return None

        return response.json()

    def to_dataframe(self, data):
        rows = []

        for item in data["list"]:
            row = {
                "datetime": datetime.fromtimestamp(item["dt"]),
                "aqi": item["main"]["aqi"]
            }

            row.update(item["components"])
            rows.append(row)

        return pd.DataFrame(rows)
