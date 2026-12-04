# Builds the upcoming-days forecast from the 2024 historical patterns.
# Prototype estimate: the same city + the same date always give the same values.

import random
from datetime import date, timedelta

from conditions import describe_condition  # reuse the description logic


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

        # collect historical days close to the same calendar day (±4 days)
        temps, hums, winds = [], [], []
        for yday, r in history:
            diff = abs(yday - target_yday)
            diff = min(diff, 366 - diff)  # wrap around the end of the year
            if diff <= 4:
                temps.append(r["temperature_C"])
                hums.append(r["humidity_percent"])
                winds.append(r["wind_kmh"])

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
        }
        day["condition"] = describe_condition(day)  # icon + label + theme
        forecast.append(day)

    # bar heights for the trend chart (percent of the track height)
    lo = min(d["temperature_C"] for d in forecast)
    hi = max(d["temperature_C"] for d in forecast)
    for d in forecast:
        if hi > lo:
            d["bar"] = round(20 + 80 * (d["temperature_C"] - lo) / (hi - lo))
        else:
            d["bar"] = 60

    return forecast