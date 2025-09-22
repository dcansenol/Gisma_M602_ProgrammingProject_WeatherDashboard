PROJECT: Weather Forecast Application

WHAT DOES IT DO?
- finds the location from the city name and retrives weather data based on latitude and longitude.
- displays current temprature and today's min-max values.
- lists weather coditions and precipitation probability for the next 3 days.
- Adds, removes, and uploads favorite cities.
- Draws a 24-hour temperature graph.

HOW TO RUN?
four files (weather_api.py - weather_tools.py - storage.py - storage.py) are located in the same folder and are run via app.py.

APIS USED
- Geocoding: https://geocoding-api.open-meteo.com/v1/search
- Forecast: https://api.open-meteo.com/v1/forecast

RECORDING/WRITE
- data/favorites.txt: favorite cities (one city per line)
- data/last_weather.json: last fetched raw API output

ABBREVIAMENTS
- q: query string (URL parameters)
- r: respnse (HTTP response)
- res: results (geocoding result list)
- f: first result (first record)
- h: hourly block
- ts: times
- tm: temperatures
- vals: values
- FAV: favorites file path
- tki: tkinter
- cur: current weather block
- cond_now: cndition now (current condition text)
- mins/maxs: daily min–max arrays
- codes: daily weathercode array
- probs: daily precipitation probability
- list_next3days / next3: summary of the next thee days
- dt/lo/hi/cd/pr: date/low/high/code/probaility
- p/L: padding/left margin (chart)
- pts: points (chart points)
- idx: index (curent time location)