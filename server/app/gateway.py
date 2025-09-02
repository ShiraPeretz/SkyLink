import requests

def get_weather(city: str, api_key: str):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    resp = requests.get(url)
    if resp.status_code != 200:
        return {"error": "Failed to fetch weather"}
    data = resp.json()
    return {"city": city, "temp": data["main"]["temp"], "desc": data["weather"][0]["description"]}
