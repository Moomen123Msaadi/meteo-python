import json
from pathlib import Path
from urllib.parse import urlencode

from flask import Flask, render_template, request

from locations import (
    LOCATIONS, get_governorates, get_cities, get_regions, get_region,
    resolve_location, nearby_cities,
)
from conditions import get_latest_record, describe_condition, get_indicators
from forecast import build_forecast
from alerts import (
    RULES, parse_thresholds, threshold_params, evaluate, active_alerts, top_severity,
)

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


@app.context_processor
def inject_location():
    # location, current reading and its alerts reach every template
    governorate, city = resolve_location(request.args, allow_all=True)

    record = get_latest_record(WEATHER, governorate) if governorate != "all" else None
    condition = describe_condition(record) if record else None

    thresholds = parse_thresholds(request.args)          # recomputed on every request
    hits = active_alerts(evaluate(record, thresholds))   # so a new city means new alerts

    return {
        "loc_governorate": governorate,
        "loc_city": city,
        "loc_cities": get_cities(governorate),
        "loc_nearby": nearby_cities(governorate, city),
        "loc_regions": get_regions(),
        "loc_region": get_region(governorate) if governorate != "all" else "National view",
        "loc_all_governorates": get_governorates(),
        "loc_switched": request.args.get("switched") == "1",
        "loc_record": record,
        "loc_condition": condition,
        "loc_alerts": hits,
        "loc_alert_count": len(hits),
        "loc_alert_top": top_severity(hits),
    }


@app.route("/")
def home():
    return render_template("index.html", summary=get_summary())


@app.route("/locations")
def locations():
    governorate, city = resolve_location(request.args)
    return render_template("locations.html", keep={})


@app.route("/current")
def current():
    governorate, city = resolve_location(request.args)

    record = get_latest_record(WEATHER, governorate)
    condition = describe_condition(record) if record else None
    indicators = get_indicators(record) if record else []

    return render_template(
        "current.html",
        governorate=governorate,
        city=city,
        record=record,
        condition=condition,
        indicators=indicators,
        keep={},
    )


@app.route("/forecast")
def forecast():
    governorate, city = resolve_location(request.args)
    days = request.args.get("days", 7, type=int)

    if days not in (3, 5, 7):
        days = 7

    forecast_days = build_forecast(WEATHER, governorate, days, city)

    return render_template(
        "forecast.html",
        governorate=governorate,
        city=city,
        days=days,
        forecast_days=forecast_days,
        keep={"days": days},
    )


@app.route("/alerts")
def alerts():
    governorate, city = resolve_location(request.args)
    thresholds = parse_thresholds(request.args)

    record = get_latest_record(WEATHER, governorate)   # latest available reading
    results = evaluate(record, thresholds)             # one line per monitored rule
    hits = active_alerts(results)

    # same engine applied to the coming days
    watch = []
    for day in build_forecast(WEATHER, governorate, 7, city):
        day_hits = active_alerts(evaluate(day, thresholds))
        if day_hits:
            watch.append({"date": day["date"], "dayOfWeek": day["dayOfWeek"], "hits": day_hits})

    monitored = len([r for r in results if r["enabled"]])
    missing = len([r for r in results if r["status"] == "no-data"])

    return render_template(
        "alerts.html",
        governorate=governorate,
        city=city,
        record=record,
        results=results,
        active=hits,
        top=top_severity(hits),
        watch=watch,
        monitored=monitored,
        missing=missing,
        rules=RULES,
        keep=threshold_params(thresholds),  # configuration survives a location change
    )


@app.route("/weather")
def weather():
    governorate, city = resolve_location(request.args, allow_all=True)
    season = request.args.get("season", "all")
    month = request.args.get("month", "all")
    page = max(1, request.args.get("page", 1, type=int))

    rows = WEATHER
    if governorate != "all":
        rows = [r for r in rows if r["governorate"] == governorate]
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
        params["city"] = city
    if season != "all":
        params["season"] = season
    if month != "all":
        params["month"] = month

    return render_template(
        "weather.html",
        page_rows=page_rows,
        summary=get_summary(),
        selected={"season": season, "month": month},
        filtered_count=total,
        page=page,
        total_pages=total_pages,
        query_string=urlencode(params),
        keep={"season": season, "month": month},
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)