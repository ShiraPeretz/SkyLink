import requests
import os

AMADEUS_API_KEY = os.getenv("AMADEUS_CLIENT_ID", "🔑 הכניסי כאן את ה-API KEY שלך")
AMADEUS_API_SECRET = os.getenv("AMADEUS_CLIENT_SECRET", "🔒 הכניסי כאן את ה-API SECRET שלך")
AMADEUS_BASE_URL = "https://test.api.amadeus.com"  # סנדבוקס

class AmadeusService:
    def __init__(self):
        self.token = None

    def authenticate(self):
        url = f"{AMADEUS_BASE_URL}/v1/security/oauth2/token"
        data = {
            "grant_type": "client_credentials",
            "client_id": AMADEUS_API_KEY,
            "client_secret": AMADEUS_API_SECRET
        }
        resp = requests.post(url, data=data, timeout=10)
        resp.raise_for_status()
        self.token = resp.json()["access_token"]

    def search_flights(self, origin: str, dest: str, date: str, adults: int = 1):
        if not self.token:
            self.authenticate()

        url = f"{AMADEUS_BASE_URL}/v2/shopping/flight-offers"
        params = {
            "originLocationCode": origin.upper(),
            "destinationLocationCode": dest.upper(),
            "departureDate": date,
            "adults": adults,
            "currencyCode": "EUR",
            "max": 5
        }
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = requests.get(url, params=params, headers=headers, timeout=15)

        if resp.status_code != 200:
            return {"error": resp.text}

        data = resp.json()
        results = []
        for f in data.get("data", []):
            itineraries = f["itineraries"][0]["segments"]
            results.append({
                "airline": itineraries[0]["carrierCode"],
                "origin": itineraries[0]["departure"]["iataCode"],
                "dest": itineraries[-1]["arrival"]["iataCode"],
                "date": itineraries[0]["departure"]["at"].split("T")[0],
                "price": f["price"]["total"]
            })
        return results
