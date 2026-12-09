# Builds the upcoming-days forecast from the 2024 historical patterns.
# DEMO: min/max temperatures are hardcoded below when the source does not provide them.

import random
from datetime import date, timedelta

from conditions import describe_condition, get_indicators  # description + indicator logic

# field names the source may use for min/max temperatures
MIN_KEYS = ["temperature_min_C", "min_temperature_C", "temp_min_C"]
MAX_KEYS = ["temperature_max_C", "max_temperature_C", "temp_max_C"]

# DEMO VALUES: (min °C, max °C) for the 7 upcoming days, winter-typical for Tunisia
DEMO_MIN_MAX = [
    (8.5, 17.2),   # day 1 = tomorrow
    (9.1, 18.0),   # day 2
    (7.8, 16.4),   # day 3
    (10.2, 19.1),  # day 4
    (11.0, 20.3),  # day 5
    (9.6, 18.7),   # day 6
    (8.3, 17.5),   # day 7
]


def find_key(row, names):
    # return the first field that exists in the row, else None
    for name in names:
        if name in row:
            return name
    return None


def get_season(month):
    # same season convention as the JSON
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Autumn"


def build_forecast(weather, governorate, days=7):
    # historical rows of this governorate only
    rows = [r for r in weather if r["governorate"] == governorate]
    if not rows:
        return []

    # read the historical day-of-year numbers once
    history = []
    for r in rows:
        d = date.fromisoformat(r["date"])
        history.append((d.timetuple().tm_yday, r))

    forecast = []
    today = date.today()

    for i in range(1, days + 1):  # start tomorrow: future days only
        target = today + timedelta(days=i)
        target_yday = target.timetuple().tm_yday

        # hardcoded pair for this position in the 7-day list
        demo_min, demo_max = DEMO_MIN_MAX[(i - 1) % len(DEMO_MIN_MAX)]

        # collect historical days close to the same calendar day (±4 days)
        temps, hums, winds = [], [], []
        mins, maxs = [], []
        for yday, r in history:
            diff = abs(yday - target_yday)
            diff = min(diff, 366 - diff)  # wrap around the end of the year
            if diff <= 4:
                temps.append(r["temperature_C"])
                hums.append(r["humidity_percent"])
                winds.append(r["wind_kmh"])
                min_key = find_key(r, MIN_KEYS)  # only if the source really has it
                max_key = find_key(r, MAX_KEYS)
                if min_key is not None:
                    mins.append(r[min_key])
                if max_key is not None:
                    maxs.append(r[max_key])

        if not temps:  # safety fallback: whole-year average
            temps = [r["temperature_C"] for r in rows]
            hums = [r["humidity_percent"] for r in rows]
            winds = [r["wind_kmh"] for r in rows]

        avg_t = sum(temps) / len(temps)
        avg_h = sum(hums) / len(hums)
        avg_w = sum(winds) / len(winds)

        # fixed seed = stable forecast, values do not change on refresh
        rng = random.Random(governorate + target.isoformat())

        day = {
            "date": target.isoformat(),
            "dayOfWeek": target.strftime("%A"),
            "season": get_season(target.month),
            "temperature_C": round(avg_t + rng.uniform(-1.5, 1.5), 1),
            "humidity_percent": max(0, min(100, int(round(avg_h + rng.uniform(-6, 6))))),
            "wind_kmh": round(max(0.0, avg_w + rng.uniform(-4, 4)), 1),
            # real source values first, hardcoded demo values otherwise
            "temp_min_C": round(sum(mins) / len(mins), 1) if mins else demo_min,
            "temp_max_C": round(sum(maxs) / len(maxs), 1) if maxs else demo_max,
            "demo_minmax": not (mins and maxs),  # True = the hardcoded pair is displayed
        }

        # keep the estimated mean inside the min/max range
        day["temperature_C"] = max(day["temp_min_C"], min(day["temp_max_C"], day["temperature_C"]))

        day["condition"] = describe_condition(day)  # icon + label + theme
        day["indicators"] = get_indicators(day)     # wind, humidity... only if provided
        forecast.append(day)

    # mean-bar heights (kept for the fallback chart)
    lo = min(d["temperature_C"] for d in forecast)
    hi = max(d["temperature_C"] for d in forecast)
    for d in forecast:
        if hi > lo:
            d["bar"] = round(20 + 80 * (d["temperature_C"] - lo) / (hi - lo))
        else:
            d["bar"] = 60

    # range chart geometry, only when EVERY day has both min and max
    has_range = all(d["temp_min_C"] is not None and d["temp_max_C"] is not None for d in forecast)
    if has_range:
        rlo = min(d["temp_min_C"] for d in forecast)
        rhi = max(d["temp_max_C"] for d in forecast)
        span = rhi - rlo
        for d in forecast:
            if span > 0:
                d["range_bottom"] = round(100 * (d["temp_min_C"] - rlo) / span)
                d["range_height"] = max(4, round(100 * (d["temp_max_C"] - d["temp_min_C"]) / span))
                d["range_height"] = min(d["range_height"], 100 - d["range_bottom"])  # never overflow
            else:
                d["range_bottom"] = 0
                d["range_height"] = 100
            day_span = d["temp_max_C"] - d["temp_min_C"]
            if day_span > 0:
                d["mean_pos"] = round(100 * (d["temperature_C"] - d["temp_min_C"]) / day_span)
            else:
                d["mean_pos"] = 50

    for d in forecast:
        d["range_mode"] = has_range  # the template switches chart type with this flag

    return forecast