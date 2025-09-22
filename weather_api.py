# In this part of the project, we sent a request to the open meteo gecoding service and retrieved the cordinate information from JSON.
# then, based on this coordinate inforation, we sent a request to the forecast service. this way, we obtained the current temperature, weather, and minimum and maximum temperature values.
# We resolved any erors that occurred with try/except and returned None upon error.
# We returned Python dictionaries from the functions used, thus obtainig data we can use in other layers.


import json
from urllib import request, parse

location = "https://geocoding-api.open-meteo.com/v1/search"
meteorology = "https://api.open-meteo.com/v1/forecast"


class WeatherAPI:
    def fetch_coords(self, city):
        try:
            q = parse.urlencode({"name": city, "count": 1, "language": "eng", "format": "json"})
            with request.urlopen(location + "?" + q, timeout=10) as r:
                res = json.loads(r.read().decode()).get("results") or []
            if not res:
                return None
            f = res[0]
            return {"name": f.get("name"), "lat": f.get("latitude"), "lon": f.get("longitude"), "country": f.get("country")}
        except:
            return None

    def fetch_weather(self, lat, lon):
        try:
            q = parse.urlencode({
                "latitude": lat, "longitude": lon,
                "current_weather": "true",
                "hourly": "temperature_2m",
                "daily": "weathercode,temperature_2m_min,temperature_2m_max,precipitation_probability_max",
                "forecast_days": 4,
                "timezone": "auto"
            })
            with request.urlopen(meteorology + "?" + q, timeout=10) as r:
                return json.loads(r.read().decode())
        except:
            return None
