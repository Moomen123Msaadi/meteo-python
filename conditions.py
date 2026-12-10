# Current conditions from the latest available record.


def latest_of(rows):
    # rows are already ordered by date at load time
    return rows[-1] if rows else None


def get_latest_record(weather, governorate):
    # kept for direct filtering when no index is available
    rows = [r for r in weather if r.get("governorate") == governorate]
    if not rows:
        return None
    return max(rows, key=lambda r: r["date"])


def number(record, key, fallback=0.0):
    # a missing measurement never becomes a fake number in the description
    value = record.get(key)
    if value is None:
        return fallback
    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def describe_condition(record):
    temp = number(record, "temperature_C")
    humidity = number(record, "humidity_percent")
    wind = number(record, "wind_kmh")

    if temp >= 35:
        return {"label": "Very hot and dry", "icon": "🔥", "theme": "hot"}
    if temp <= 5:
        return {"label": "Very cold", "icon": "🥶", "theme": "cold"}
    if wind >= 40:
        return {"label": "Strong winds", "icon": "💨", "theme": "windy"}
    if humidity >= 85:
        return {"label": "Overcast and humid", "icon": "☁️", "theme": "humid"}
    if temp >= 28:
        return {"label": "Hot and sunny", "icon": "☀️", "theme": "hot"}
    if temp <= 12:
        return {"label": "Cold", "icon": "❄️", "theme": "cold"}
    if humidity >= 70:
        return {"label": "Partly cloudy", "icon": "⛅", "theme": "cloudy"}
    if temp >= 22:
        return {"label": "Warm and clear", "icon": "🌤️", "theme": "warm"}
    return {"label": "Mild and clear", "icon": "☀️", "theme": "clear"}


INDICATORS = [
    ("humidity_percent", "Humidity", "%", "💧"),
    ("wind_kmh", "Wind speed", "km/h", "💨"),
    ("precipitation_probability_percent", "Precipitation", "%", "🌧️"),
    ("precipitation_mm", "Rainfall", "mm", "🌧️"),
]


def get_indicators(record):
    result = []
    for key, label, unit, icon in INDICATORS:
        if record.get(key) is not None:  # only what the source really provides
            result.append({"label": label, "value": record[key], "unit": unit, "icon": icon})
    return result