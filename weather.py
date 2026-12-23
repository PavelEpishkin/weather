import requests
from datetime import datetime, timezone, timedelta


class Weather:
    def __init__(self, api_key):
        if not api_key:
            raise ValueError("Нужен API-ключ")
        self.api_key = api_key
        self.geo_url = "https://api.openweathermap.org/geo/1.0/direct"
        self.current_url = "https://api.openweathermap.org/data/4.0/onecall/current"
        self.hourly_url = "https://api.openweathermap.org/data/4.0/onecall/timeline/1h"
        self.daily_url = "https://api.openweathermap.org/data/4.0/onecall/timeline/1day"

    def _coords(self, city):
        r = requests.get(self.geo_url, params={"q": city, "limit": 1, "appid": self.api_key})
        data = r.json()
        if not data:
            raise ValueError("Город не найден: " + city)
        return data[0]["lat"], data[0]["lon"]

    def temperature(self, city, date=None):
        """Температура в °C. date: 'ГГГГ-ММ-ДД' или 'ГГГГ-ММ-ДД ЧЧ:ММ', либо None — сейчас."""
        lat, lon = self._coords(city)

        if date is None:
            r = requests.get(self.current_url, params={
                "lat": lat, "lon": lon, "units": "metric", "appid": self.api_key
            })
            return r.json()["data"][0]["temp"]

        dt = datetime.strptime(date, "%Y-%m-%d") if len(date) == 10 \
            else datetime.strptime(date, "%Y-%m-%d %H:%M")
        ts = int(dt.replace(tzinfo=timezone.utc).timestamp())

        r = requests.get(self.hourly_url, params={
            "lat": lat, "lon": lon, "units": "metric", "start": ts, "appid": self.api_key
        })
        records = r.json().get("data", [])
        if not records:
            raise ValueError("Нет данных на " + date)
        closest = min(records, key=lambda x: abs(x["dt"] - ts))
        return closest["temp"]

    def summary_7days(self, city):
        """Сводка за последние 7 дней."""
        lat, lon = self._coords(city)
        start = int((datetime.now(timezone.utc) - timedelta(days=7)).timestamp())

        r = requests.get(self.daily_url, params={
            "lat": lat, "lon": lon, "units": "metric", "start": start, "appid": self.api_key
        })
        result = []
        for rec in r.json().get("data", []):
            d = datetime.fromtimestamp(rec["dt"], tz=timezone.utc).strftime("%Y-%m-%d")
            t = rec.get("temp", {})
            w = (rec.get("weather") or [{}])[0].get("description", "")
            result.append({
                "date": d,
                "day": t.get("day"),
                "min": t.get("min"),
                "max": t.get("max"),
                "weather": w,
            })
        result.sort(key=lambda x: x["date"])
        return result


# --- использование ---
API_KEY = "22198caa0125dc26ef528b234754080c"   # 32 символа

w = Weather(API_KEY)

print("Сейчас в Москве:", w.temperature("Moscow"), "°C")
print("На 2026-01-15:", w.temperature("Moscow", "2026-01-15"), "°C")

print("\nСводка за 7 дней:")
for day in w.summary_7days("Moscow"):
    print(day["date"], "день", day["day"], "мин", day["min"], "макс", day["max"], day["weather"])