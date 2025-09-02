import requests
from app import config

# מיפוי בין קוד IATA -> שם עיר
CITY_MAPPING = {
    # ישראל
    "TLV": "Tel Aviv",
    "VDA": "Eilat",

    # אירופה
    "FCO": "Rome",
    "MXP": "Milan",
    "LIN": "Milan",
    "CDG": "Paris",
    "ORY": "Paris",
    "LHR": "London",
    "LGW": "London",
    "MAN": "Manchester",
    "AMS": "Amsterdam",
    "BCN": "Barcelona",
    "MAD": "Madrid",
    "ATH": "Athens",
    "VIE": "Vienna",
    "FRA": "Frankfurt",
    "MUC": "Munich",
    "BRU": "Brussels",
    "ZRH": "Zurich",
    "GVA": "Geneva",
    "CPH": "Copenhagen",
    "OSL": "Oslo",
    "ARN": "Stockholm",
    "HEL": "Helsinki",
    "DUB": "Dublin",
    "PRG": "Prague",
    "BUD": "Budapest",
    "WAW": "Warsaw",

    # ארה"ב
    "JFK": "New York",
    "LGA": "New York",
    "EWR": "Newark",
    "MIA": "Miami",
    "ORD": "Chicago",
    "LAX": "Los Angeles",
    "SFO": "San Francisco",
    "SEA": "Seattle",
    "BOS": "Boston",
    "DFW": "Dallas",
    "ATL": "Atlanta",
    "IAD": "Washington",
    "DCA": "Washington",

    # אסיה
    "DXB": "Dubai",
    "AUH": "Abu Dhabi",
    "DOH": "Doha",
    "DEL": "Delhi",
    "BOM": "Mumbai",
    "HKG": "Hong Kong",
    "SIN": "Singapore",
    "BKK": "Bangkok",
    "ICN": "Seoul",
    "NRT": "Tokyo",
    "HND": "Tokyo",
    "KUL": "Kuala Lumpur",
    "TPE": "Taipei",
    "MNL": "Manila",

    # אמריקה הדרומית
    "GRU": "Sao Paulo",
    "GIG": "Rio de Janeiro",
    "EZE": "Buenos Aires",
    "SCL": "Santiago",
    "LIM": "Lima",
    "BOG": "Bogota",

    # אפריקה
    "CAI": "Cairo",
    "CMN": "Casablanca",
    "ADD": "Addis Ababa",
    "JNB": "Johannesburg",
    "CPT": "Cape Town",
    "NBO": "Nairobi"
}


class WeatherService:
    def __init__(self):
        self.api_key = config.OPENWEATHER_API_KEY
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"

    def get_weather(self, city: str):
        if not self.api_key:
            return {"error": "Missing API key for OpenWeather"}

        # אם הכניסו קוד שדה תעופה – נתרגם לעיר
        city = city.upper()
        if city in CITY_MAPPING:
            city = CITY_MAPPING[city]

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
