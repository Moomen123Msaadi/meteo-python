# Logic for the "current conditions" page.
# "Current" = the latest available record in the 2024 JSON for the chosen governorate.


def get_latest_record(weather, governorate):
    # keep only the rows of this governorate
    rows = [r for r in weather if r["governorate"] == governorate]
    if not rows:
        return None
    # ISO dates sort correctly as text, so max() gives the most recent day
    return max(rows, key=lambda r: r["date"])


def describe_condition(record):
    # build a weather description from the values the source provides
    temp = record["temperature_C"]
    humidity = record.get("humidity_percent", 0)
    wind = record.get("wind_kmh", 0)

    # extreme situations first, then milder ones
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


# indicator key in the JSON -> label, unit, icon
INDICATORS = [
    ("humidity_percent", "Humidity", "%", "💧"),
    ("wind_kmh", "Wind speed", "km/h", "💨"),
    ("precipitation_probability_percent", "Precipitation", "%", "🌧️"),
    ("precipitation_mm", "Rainfall", "mm", "🌧️"),
]


def get_indicators(record):
    result = []
    for key, label, unit, icon in INDICATORS:
        if key in record:  # show an indicator ONLY if the source provides it
            result.append({"label": label, "value": record[key], "unit": unit, "icon": icon})
    return result
