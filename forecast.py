# Upcoming-days forecast built from the governorate's own historical rows.

import random
from datetime import date, timedelta

from conditions import describe_condition, get_indicators
from data_source import normalize

MIN_KEYS = ["temperature_min_C", "min_temperature_C", "temp_min_C"]
MAX_KEYS = ["temperature_max_C", "max_temperature_C", "temp_max_C"]

# demo min/max used only when the source has no min/max fields
DEMO_MIN_MAX = [
    (8.5, 17.2), (9.1, 18.0), (7.8, 16.4), (10.2, 19.1),
    (11.0, 20.3), (9.6, 18.7), (8.3, 17.5),
]


def find_key(row, names):
    for name in names:
        if row.get(name) is not None:
            return name
    return None


def place_offset(place):
    total = sum(ord(c) for c in normalize(place))
    return (total % 9) - 4


def get_season(month):
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Autumn"


def build_forecast(rows, governorate, days=7, city=""):
    # rows = the records of this governorate, already indexed
    if not rows:
        return []

    place = governorate + city
    offset = place_offset(place)

    history = []
    for r in rows:
        d = date.fromisoformat(r["date"])
        history.append((d.timetuple().tm_yday, r))

    forecast = []
    today = date.today()

    for i in range(1, days + 1):  # future days only
        target = today + timedelta(days=i)
        target_yday = target.timetuple().tm_yday
        demo_min, demo_max = DEMO_MIN_MAX[(i - 1) % len(DEMO_MIN_MAX)]

        temps, hums, winds, mins, maxs, rains = [], [], [], [], [], []

        for yday, r in history:
            diff = abs(yday - target_yday)
            diff = min(diff, 366 - diff)
            if diff <= 4:
                temps.append(r["temperature_C"])
                if r.get("humidity_percent") is not None:
                    hums.append(r["humidity_percent"])
                if r.get("wind_kmh") is not None:
                    winds.append(r["wind_kmh"])
                if r.get("precipitation_mm") is not None:
                    rains.append(r["precipitation_mm"])
                min_key = find_key(r, MIN_KEYS)
                max_key = find_key(r, MAX_KEYS)
                if min_key:
                    mins.append(r[min_key])
                if max_key:
                    maxs.append(r[max_key])

        if not temps:  # fallback to the whole year
            temps = [r["temperature_C"] for r in rows]
            hums = [r["humidity_percent"] for r in rows if r.get("humidity_percent") is not None]
            winds = [r["wind_kmh"] for r in rows if r.get("wind_kmh") is not None]
            rains = [r["precipitation_mm"] for r in rows if r.get("precipitation_mm") is not None]

        avg_t = sum(temps) / len(temps)
        avg_h = sum(hums) / len(hums) if hums else None
        avg_w = sum(winds) / len(winds) if winds else None

        rng = random.Random(normalize(place) + target.isoformat())

        day = {
            "date": target.isoformat(),
            "dayOfWeek": target.strftime("%A"),
            "season": get_season(target.month),
            "temperature_C": round(avg_t + rng.uniform(-1.5, 1.5), 1),
            "humidity_percent": None if avg_h is None else max(0, min(100, int(round(avg_h + rng.uniform(-6, 6))))),
            "wind_kmh": None if avg_w is None else round(max(0.0, avg_w + rng.uniform(-4, 4)), 1),
            "temp_min_C": round(sum(mins) / len(mins), 1) if mins else round(demo_min + offset, 1),
            "temp_max_C": round(sum(maxs) / len(maxs), 1) if maxs else round(demo_max + offset, 1),
            "demo_minmax": not (mins and maxs),
        }

        if rains:
            day["precipitation_mm"] = round(max(0.0, sum(rains) / len(rains) + rng.uniform(-1.0, 3.0)), 1)

        day["temperature_C"] = max(day["temp_min_C"], min(day["temp_max_C"], day["temperature_C"]))
        day["condition"] = describe_condition(day)
        day["indicators"] = get_indicators(day)
        forecast.append(day)

    lo = min(d["temperature_C"] for d in forecast)
    hi = max(d["temperature_C"] for d in forecast)
    for d in forecast:
        d["bar"] = round(20 + 80 * (d["temperature_C"] - lo) / (hi - lo)) if hi > lo else 60

    has_range = all(d["temp_min_C"] is not None and d["temp_max_C"] is not None for d in forecast)
    if has_range:
        rlo = min(d["temp_min_C"] for d in forecast)
        rhi = max(d["temp_max_C"] for d in forecast)
        span = rhi - rlo
        for d in forecast:
            if span > 0:
                d["range_bottom"] = round(100 * (d["temp_min_C"] - rlo) / span)
                d["range_height"] = max(4, round(100 * (d["temp_max_C"] - d["temp_min_C"]) / span))
                d["range_height"] = min(d["range_height"], 100 - d["range_bottom"])
            else:
                d["range_bottom"] = 0
                d["range_height"] = 100
            day_span = d["temp_max_C"] - d["temp_min_C"]
            d["mean_pos"] = round(100 * (d["temperature_C"] - d["temp_min_C"]) / day_span) if day_span > 0 else 50

    for d in forecast:
        d["range_mode"] = has_range

    return forecast