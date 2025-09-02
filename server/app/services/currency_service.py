import requests

class CurrencyService:
    def __init__(self):
        self.api_url = "https://open.er-api.com/v6/latest/USD"  # שירות חינמי

    def convert(self, amount_usd: float):
        try:
            resp = requests.get(self.api_url)
            data = resp.json()
            rates = data.get("rates", {})
            ils = round(amount_usd * rates.get("ILS", 3.6), 2)
            eur = round(amount_usd * rates.get("EUR", 0.9), 2)
            return {"USD": amount_usd, "ILS": ils, "EUR": eur}
        except Exception:
            return {"USD": amount_usd, "ILS": "N/A", "EUR": "N/A"}
