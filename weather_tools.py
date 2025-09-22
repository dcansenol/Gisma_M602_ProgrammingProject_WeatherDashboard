# we pulled the current temperature from curent_weather with the now_temp(data) function.
# We retrieved our hourl series and calculated the minimum and maximum values for the day with the today_minmax(data) function.
# We saved_last(data) and wrote our final JSON data to the data/last_weather.json file.
# we resolved file and JSON errors with try-except. This ensures the application continues without interruption.

import json
import os


class WeatherTools:
    def now_temp(self, data):
        return (data.get("current_weather") or {}).get("temperature")

    def today_minmax(self, data):
        h = data.get("hourly") or {}
        ts, tm = h.get("time") or [], h.get("temperature_2m") or []
        if not ts or not tm:
            return None, None
        day = ((data.get("current_weather") or {}).get("time") or ts[0])[:10]
        vals = [t for x, t in zip(ts, tm) if x.startswith(day)]

        return (min(vals), max(vals)) if vals else (None, None)

    def save_last(self, data):
        try:
            os.makedirs("data", exist_ok=True)
            with open("data/last_weather.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except:
            pass
