from pathlib import Path
from urllib.parse import urlencode

from flask import Flask, redirect, render_template, request, url_for

import locations as places  # read the bound data at call time, never a stale copy
from data_source import load_weather, build_index, normalize
from locations import (
    bind_locations, get_governorates, get_cities, get_regions, get_region,
    resolve_location, nearby_cities,
)
from conditions import latest_of, describe_condition, get_indicators
from forecast import build_forecast
from alerts import RULES, parse_thresholds, threshold_params, evaluate, active_alerts, top_severity
from formatting import long_date, short_date, weekday_short

app = Flask(__name__)

BASE_DIR = Path(__file__).parent
PAGE_SIZE = 100

WEATHER = []
DATA_META = {}
BY_GOV = {}


def reload_data():
    # read the source again and rebind every name-dependent structure
    global WEATHER, DATA_META, BY_GOV
    WEATHER, DATA_META = load_weather(BASE_DIR)
    BY_GOV = build_index(WEATHER)
    bind_locations(sorted(BY_GOV))


reload_data()


def rows_of(governorate):
    return BY_GOV.get(governorate, [])


@app.template_filter("longdate")
def longdate_filter(value):
    return long_date(value)


@app.template_filter("shortdate")
def shortdate_filter(value):
    return short_date(value)


@app.template_filter("dow")
def dow_filter(value):
    return weekday_short(value)


def get_summary():
    temps = [r["temperature_C"] for r in WEATHER if r.get("temperature_C") is not None]
    if not temps:
        return {
            "count": 0, "governorates": [], "seasons": [], "months": [],
            "avg_temp": 0, "max_temp": 0, "min_temp": 0,
            "hottest": None, "coldest": None, "date_from": "—", "date_to": "—",
        }
    return {
        "count": len(WEATHER),
        "governorates": sorted(BY_GOV),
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
    governorate, city = resolve_location(request.args, allow_all=True)

    record = latest_of(rows_of(governorate)) if governorate != "all" else None
    condition = describe_condition(record) if record else None

    thresholds = parse_thresholds(request.args)
    hits = active_alerts(evaluate(record, thresholds))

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
        "data_meta": DATA_META,
    }


@app.route("/")
def home():
    return render_template("index.html", summary=get_summary())


@app.route("/dashboard")
def dashboard():
    governorate, city = resolve_location(request.args)
    thresholds = parse_thresholds(request.args)
    rows = rows_of(governorate)

    record = latest_of(rows)
    condition = describe_condition(record) if record else None
    indicators = get_indicators(record) if record else []

    forecast_days = build_forecast(rows, governorate, 7, city)

    results = evaluate(record, thresholds)
    hits = active_alerts(results)
    missing = [r for r in results if r["status"] == "no-data"]
    monitored = len([r for r in results if r["enabled"]])

    return render_template(
        "dashboard.html",
        governorate=governorate, city=city,
        record=record, condition=condition, indicators=indicators,
        forecast_days=forecast_days,
        active=hits, top=top_severity(hits), missing=missing, monitored=monitored,
        keep=threshold_params(thresholds),
    )


@app.route("/locations")
def locations():
    resolve_location(request.args)
    return render_template("locations.html", keep={})


@app.route("/current")
def current():
    governorate, city = resolve_location(request.args)
    record = latest_of(rows_of(governorate))

    return render_template(
        "current.html",
        governorate=governorate, city=city,
        record=record,
        condition=describe_condition(record) if record else None,
        indicators=get_indicators(record) if record else [],
        keep={},
    )


@app.route("/forecast")
def forecast():
    governorate, city = resolve_location(request.args)
    days = request.args.get("days", 7, type=int)
    if days not in (3, 5, 7):
        days = 7

    forecast_days = build_forecast(rows_of(governorate), governorate, days, city)

    return render_template(
        "forecast.html",
        governorate=governorate, city=city, days=days,
        forecast_days=forecast_days, keep={"days": days},
    )


@app.route("/alerts")
def alerts():
    governorate, city = resolve_location(request.args)
    thresholds = parse_thresholds(request.args)
    rows = rows_of(governorate)

    record = latest_of(rows)
    results = evaluate(record, thresholds)
    hits = active_alerts(results)

    watch = []
    for day in build_forecast(rows, governorate, 7, city):
        day_hits = active_alerts(evaluate(day, thresholds))
        if day_hits:
            watch.append({"date": day["date"], "dayOfWeek": day["dayOfWeek"], "hits": day_hits})

    return render_template(
        "alerts.html",
        governorate=governorate, city=city, record=record,
        results=results, active=hits, top=top_severity(hits), watch=watch,
        monitored=len([r for r in results if r["enabled"]]),
        missing=len([r for r in results if r["status"] == "no-data"]),
        rules=RULES, keep=threshold_params(thresholds),
    )


@app.route("/weather")
def weather():
    governorate, city = resolve_location(request.args, allow_all=True)
    season = request.args.get("season", "all")
    month = request.args.get("month", "all")
    page = max(1, request.args.get("page", 1, type=int))

    rows = WEATHER if governorate == "all" else rows_of(governorate)
    if season != "all":
        rows = [r for r in rows if r["season"] == season]
    if month != "all":
        rows = [r for r in rows if r["date"].startswith(month)]

    total = len(rows)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(page, total_pages)
    start = (page - 1) * PAGE_SIZE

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
        page_rows=rows[start:start + PAGE_SIZE],
        summary=get_summary(),
        selected={"season": season, "month": month},
        filtered_count=total, page=page, total_pages=total_pages,
        query_string=urlencode(params),
        keep={"season": season, "month": month},
    )


@app.route("/data")
def data_status():
    # diagnostics: what loaded, from where, and which names matched
    if request.args.get("reload") == "1":
        reload_data()
        return redirect(url_for("data_status", reloaded=1))

    query = request.args.get("q", "").strip()
    sort = request.args.get("sort", "name")

    stats = []
    for gov, rows in BY_GOV.items():
        temps = [r["temperature_C"] for r in rows if r.get("temperature_C") is not None]
        stats.append({
            "name": gov,
            "region": get_region(gov),
            "records": len(rows),
            "coverage": min(100, round(len(rows) / 366 * 100)),
            "first": rows[0]["date"],
            "last": rows[-1]["date"],
            "avg": round(sum(temps) / len(temps), 1) if temps else None,
            "low": min(temps) if temps else None,
            "high": max(temps) if temps else None,
            "cities": len(get_cities(gov)),
            "matched": get_region(gov) != "Autres régions",
        })

    if query:
        needle = normalize(query)
        stats = [s for s in stats if needle in normalize(s["name"]) or needle in normalize(s["region"])]

    if sort == "records":
        stats.sort(key=lambda s: s["records"], reverse=True)
    elif sort == "avg":
        stats.sort(key=lambda s: (s["avg"] is None, -(s["avg"] or 0)))
    elif sort == "region":
        stats.sort(key=lambda s: (s["region"], s["name"]))
    else:
        stats.sort(key=lambda s: s["name"])

    return render_template(
        "data.html",
        meta=DATA_META,
        stats=stats,
        total_governorates=len(BY_GOV),
        total_cities=sum(len(v) for v in places.LOCATIONS.values()),
        match_report=places.MATCH_REPORT,
        missing_catalogue=places.MISSING_CATALOGUE,
        catalogue_size=len(places.CATALOGUE),
        query=query,
        sort=sort,
        reloaded=request.args.get("reloaded") == "1",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)