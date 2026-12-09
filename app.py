import json
from pathlib import Path
from urllib.parse import urlencode

from flask import Flask, render_template, request

from locations import LOCATIONS, get_governorates, get_cities  # governorate -> cities
from conditions import get_latest_record, describe_condition, get_indicators  # current weather logic
from forecast import build_forecast  # upcoming-days logic

app = Flask(__name__)

DATA_FILE = Path(__file__).parent / "tunisia_weather_2024.json"
PAGE_SIZE = 100

with DATA_FILE.open(encoding="utf-8") as f:
    WEATHER = json.load(f)


def get_summary():
    temps = [r["temperature_C"] for r in WEATHER]
    return {
        "count": len(WEATHER),
        "governorates": sorted({r["governorate"] for r in WEATHER}),
        "seasons": sorted({r["season"] for r in WEATHER}),
        "months": sorted({r["date"][:7] for r in WEATHER}),
        "avg_temp": round(sum(temps) / len(temps), 1),
        "max_temp": max(temps),
        "min_temp": min(temps),
        "hottest": max(WEATHER, key=lambda r: r["temperature_C"]),
        "coldest": min(WEATHER, key=lambda r: r["temperature_C"]),
        "date_from": min(r["date"] for r in WEATHER),
        "date_to": max(r["date"] for r in WEATHER),
    }


@app.route("/")
def home():
    return render_template("index.html", summary=get_summary())


@app.route("/locations")
def locations():
    governorate = request.args.get("governorate", "")  # chosen governorate

    # ignore unknown governorates
    if governorate not in LOCATIONS:
        governorate = ""

    cities = get_cities(governorate)  # empty until a governorate is chosen

    return render_template(
        "locations.html",
        governorates=get_governorates(),
        selected_governorate=governorate,
        cities=cities,
    )


@app.route("/current")
def current():
    governorate = request.args.get("governorate", "")
    city = request.args.get("city", "")  # chosen city

    # ignore unknown governorates
    if governorate not in LOCATIONS:
        governorate = ""

    # keep the city only if it belongs to the chosen governorate
    if city not in get_cities(governorate):
        city = ""

    record = None
    condition = None
    indicators = []

    if governorate:
        record = get_latest_record(WEATHER, governorate)  # latest day for this city's governorate
        if record:
            condition = describe_condition(record)   # text description + icon + theme
            indicators = get_indicators(record)      # humidity, wind... only if provided

    return render_template(
        "current.html",
        governorate=governorate,
        city=city,
        record=record,
        condition=condition,
        indicators=indicators,
    )


@app.route("/forecast")
def forecast():
    governorate = request.args.get("governorate", "")
    city = request.args.get("city", "")
    days = request.args.get("days", 7, type=int)  # forecast horizon

    # only future horizons are allowed
    if days not in (3, 5, 7):
        days = 7

    # ignore unknown governorates
    if governorate not in LOCATIONS:
        governorate = ""

    # keep the city only if it belongs to the chosen governorate
    if city not in get_cities(governorate):
        city = ""

    cities = get_cities(governorate)

    forecast_days = []
    if governorate:
        forecast_days = build_forecast(WEATHER, governorate, days)  # tomorrow -> +days

    return render_template(
        "forecast.html",
        governorates=get_governorates(),
        cities=cities,
        governorate=governorate,
        city=city,
        days=days,
        forecast_days=forecast_days,
    )


@app.route("/weather")
def weather():
    governorate = request.args.get("governorate", "all")
    city = request.args.get("city", "")  # chosen city
    season = request.args.get("season", "all")
    month = request.args.get("month", "all")
    page = max(1, request.args.get("page", 1, type=int))

    # ignore unknown governorates
    if governorate != "all" and governorate not in LOCATIONS:
        governorate = "all"

    # keep the city only if it belongs to the chosen governorate
    if city not in get_cities(governorate):
        city = ""

    rows = WEATHER
    if governorate != "all":
        rows = [r for r in rows if r["governorate"] == governorate]  # city weather = its governorate data
    if season != "all":
        rows = [r for r in rows if r["season"] == season]
    if month != "all":
        rows = [r for r in rows if r["date"].startswith(month)]

    total = len(rows)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(page, total_pages)
    start = (page - 1) * PAGE_SIZE
    page_rows = rows[start:start + PAGE_SIZE]

    params = {}
    if governorate != "all":
        params["governorate"] = governorate
    if city:
        params["city"] = city  # keep city when switching pages
    if season != "all":
        params["season"] = season
    if month != "all":
        params["month"] = month

    return render_template(
        "weather.html",
        page_rows=page_rows,
        summary=get_summary(),
        selected={"governorate": governorate, "city": city, "season": season, "month": month},
        filtered_count=total,
        page=page,
        total_pages=total_pages,
        query_string=urlencode(params),
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
    #app mise a jour