import requests
from app import config

class WeatherService:
    def __init__(self):
        self.api_key = config.OPENWEATHER_API_KEY
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"

    def get_weather(self, city: str):
        if not self.api_key:
            return {"error": "Missing API key for OpenWeather"}

        try:
            resp = requests.get(self.base_url, params={
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            })

            if resp.status_code != 200:
                return {"error": f"Failed to fetch weather: {resp.text}"}

            data = resp.json()
            return {
                "city": data["name"],
                "temp": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "condition": data["weather"][0]["description"],
            }

        except Exception as e:
            return {"error": str(e)}
