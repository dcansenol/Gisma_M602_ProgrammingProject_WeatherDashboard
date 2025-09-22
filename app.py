# Here, we are creating a canvas with Tkinter that includes an input box, buttons, a favorites menu, and text fields.
# Using the handle_city() function, we're pulling the coordinates and weather data based on the city name entered, and compiling data for today and the next three days.
# Using the on-fetch() function, we're updating our text fieds and printing the values here.
# using the draw_plot() function, we're plotting the graph.
# in this section, we're also performing operations like adding, loading, and deleting favorites.


import tkinter as tki
from tkinter import messagebox
from datetime import datetime

from weather_api import WeatherAPI
from weather_tools import WeatherTools
from storage import Storage

def convertor_num_to_str(num):
    try: c = int(num)
    except: return "Unknown"
    if c == 0: return "Clear"
    if 1 <= c <= 3: return "Cloudy"
    if 45 <= c <= 48: return "Foggy"
    if 51 <= c <= 57: return "Drizzle"
    if 61 <= c <= 67: return "Rain"
    if 71 <= c <= 77: return "Snow"
    if 80 <= c <= 82: return "Shwers"
    if 85 <= c <= 86: return "Snow showers"
    if 95 <= c <= 99: return "Thundrstorm"
    return "Unkown"

def handle_city(api, tools, cityname): # We collect the data from the UI based on the city name and produce the dictionary that will be displayed on the screen.
    name = (cityname or "").strip()

    if not name:
        return None, "Enter a city"
    c = api.fetch_coords(name)

    if not c:
        return None, "City not Found"
    w = api.fetch_weather(c["lat"], c["lon"])

    if not w:
        return None, "No data"

    tmin, tmax = tools.today_minmax(w)
    tools.save_last(w)

    h = w.get("hourly") or {}
    cur = w.get("current_weather") or {}
    cond_now = convertor_num_to_str((cur or {}).get("weathercode"))
    daily = (w.get("daily") or {})
    days = daily.get("time") or []
    mins = daily.get("temperature_2m_min") or []
    maxs = daily.get("temperature_2m_max") or []
    codes = daily.get("weathercode") or []
    probs = daily.get("precipitation_probability_max") or []

    list_next3days = []

    for i in range(1, 4):
        if i < len(days):
            lo = mins[i] if i < len(mins) else None
            hi = maxs[i] if i < len(maxs) else None
            cd = codes[i] if i < len(codes) else None
            pr = probs[i] if i < len(probs) else None
            list_next3days.append((days[i], lo, hi, cd, pr))
    return {
        "place": f"{c['name']} - {c.get('country','')}",
        "cur": tools.now_temp(w), "tmin": tmin, "tmax": tmax,
        "temps": h.get("temperature_2m") or [], "times": h.get("time") or [],
        "city_time": cur.get("time"),
        "cond_now": cond_now,
        "next3": list_next3days
    }, None

def draw_plot(canvas, times, temps, now_txt): # Here we draw a 24 hour temperature graph.
    canvas.delete("all")

    if not times or not temps: return
    temps, times = temps[:24], times[:24]
    w, h, p, L = 480, 220, 30, 55
    canvas.create_line(L, h - p, w - p, h - p, fill="black")
    canvas.create_line(L, p, L, h - p, fill="black")
    canvas.create_text(w // 2, h - 10, text="Time", font=("Arial", 9), fill="black")
    canvas.create_text(15, h // 2, text="Heat (°C)", angle=90, font=("Arial", 9), fill="black")
    lo, hi = min(temps), max(temps)

    if hi == lo: hi = lo + 1
    step = (w - L - p) / max(1, len(temps) - 1)
    pts = [(L + i * step, (h - p) - (v - lo) / (hi - lo) * (h - 2 * p)) for i, v in enumerate(temps)]
    canvas.create_text(L - 6, h - p, text=str(round(lo, 1)), anchor="e", fill="black")
    canvas.create_text(L - 6, p, text=str(round(hi, 1)), anchor="e", fill="black")

    if now_txt:
        hhmm = (now_txt if ":" in now_txt else now_txt + ":00").strip()
        hh, mm = (hhmm.split(":") + ["0"])[:2]
        hh = hh.zfill(2)

        try: mm = int(mm[:2])
        except: mm = 0
        idx = next((i for i, t in enumerate(times) if t[11:13] == hh), None)

        if idx is not None:
            x = L + (idx + mm / 60) * step
            x = max(L, min(w - p, x))
            canvas.create_line(x, h - p, x, p, fill="#555", dash=(3, 2))
            canvas.create_text(x, h - p + 22, text=f"{hh}:{mm:02d}", anchor="n", font=("Arial", 8), fill="black")

    for (x1, y1), (x2, y2) in zip(pts, pts[1:]): canvas.create_line(x1, y1, x2, y2, fill="blue")
    for x, y in pts: canvas.create_oval(x - 2, y - 2, x + 2, y + 2, fill="red", outline="")

def make_ui(root): # Here we set up all the widgets in the window and return their references as a dictionary.
    root.title("Weather Forecast Application")
    root.geometry("500x430")
    top = tki.Frame(root); top.pack(pady=5)
    tki.Label(top, text="City:").pack(side="left")
    ent = tki.Entry(top, width=25); ent.pack(side="left", padx=5)

    b_fetch = tki.Button(top, text="Search"); b_fetch.pack(side="left", padx=3)
    b_add = tki.Button(top, text="Add Favorites"); b_add.pack(side="left")
    fav_var = tki.StringVar(value=""); opt = tki.OptionMenu(root, fav_var, ()); opt.pack(pady=5)
    b_load = tki.Button(root, text="Load from Favorites"); b_load.pack()
    b_rm = tki.Button(root, text="Remove from Favorites"); b_rm.pack()

    lbl_place = tki.Label(root, text="-", font=("Arial", 12, "bold")); lbl_place.pack(pady=5)
    lbl_cur = tki.Label(root, text="Current: -"); lbl_cur.pack()
    txt = tki.Text(root, height=11, width=50, bg="black", fg="white", insertbackground="white"); txt.pack(pady=5)
    canv = tki.Canvas(root, width=480, height=220, bg="white"); canv.pack(pady=5)

    return {"city": ent, "btn_fetch": b_fetch, "btn_add": b_add, "fav_var": fav_var, "opt": opt,
            "btn_load": b_load, "btn_rm": b_rm, "place": lbl_place, "cur": lbl_cur, "txt": txt, "canvas": canv}

def refresh_favors(store, w): # We read favorites.txt, reset OptionMenu and add add_command for each city.
    m = w["opt"]["menu"]; m.delete(0, "end")
    items = store.read_favors()
    for c in items: m.add_command(label=c, command=lambda x=c: w["fav_var"].set(x))
    w["fav_var"].set(items[0] if items else "")

# With the three functions below, we can add cities to our favorite list, bring a city from the list, and remove the relevant city from the list.
def on_add(store, w):
    c = (w["city"].get() or "").strip()
    if not c: return messagebox.showinfo("Info", "Type a city first")
    messagebox.showinfo("Info", (f"{c} added" if store.save_fav(c) else "Not added"))
    refresh_favors(store, w); w["fav_var"].set(c)

def on_load(w, on_fetch_fn):
    s = (w["fav_var"].get() or "").strip()
    if not s: return
    w["city"].delete(0, tki.END); w["city"].insert(0, s)
    on_fetch_fn()

def on_rm(store, w):
    s = (w["fav_var"].get() or "").strip()
    if not s:
        return messagebox.showinfo("Info", "Select a favorite first")
    messagebox.showinfo("Info", (f"{s} removed" if store.remove_fav(s) else "Could not remove"))
    refresh_favors(store, w)

def on_fetch(api, tools, w): # We pull the data for the relevant city and update the UI.
    data, err = handle_city(api, tools, w["city"].get())
    if err:
        return messagebox.showerror("Error", err)
    if data["cur"] is not None: w["cur"].config(text=f"Current: {data['cur']} °C — {data.get('cond_now','')}")
    else: w["cur"].config(text="Current: -")
    w["place"].config(text=data["place"])
    w["txt"].delete("1.0", tki.END)

    ts = (data.get("city_time") or "").replace("T", " ")[:16]
    local_now = datetime.now().strftime("%Y-%m-%d %H:%M")
    w["txt"].insert(tki.END, f"Data time (City): {ts}\n"); w["txt"].insert(tki.END, f"Local time: {local_now}\n"); w["txt"].insert(tki.END, "\n")

    if data["tmin"] is not None: w["txt"].insert(tki.END, f"Today min: {data['tmin']} °C\n")
    if data["tmax"] is not None: w["txt"].insert(tki.END, f"Today max: {data['tmax']} °C\n")
    w["txt"].insert(tki.END, "\n")

    if data.get("next3"):
        w["txt"].insert(tki.END, "Next 3 days (min/max °C):\n")

        for dt, lo, hi, cd, pr in data["next3"]:
            desc = convertor_num_to_str(cd); extra = f" — {desc}"

            if pr is not None: extra += f" ({pr}%)"
            w["txt"].insert(tki.END, f"  {dt}: {lo} / {hi}{extra}\n")
    draw_plot(w["canvas"], data.get("times", [])[:24], data.get("temps", [])[:24], datetime.now().strftime("%H:%M"))

# We bind the buttons to events and start the application.
if __name__ == "__main__":
    root = tki.Tk()
    api, tools, store = WeatherAPI(), WeatherTools(), Storage()
    w = make_ui(root)
    w["btn_fetch"]["command"] = lambda: on_fetch(api, tools, w)
    w["btn_add"]["command"]   = lambda: on_add(store, w)
    w["btn_load"]["command"]  = lambda: on_load(w, lambda: on_fetch(api, tools, w))
    w["btn_rm"]["command"]    = lambda: on_rm(store, w)
    refresh_favors(store, w)
    root.mainloop()
