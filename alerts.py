# Threshold engine: compares the available weather values to defined limits.
# A missing value is NEVER treated as an exceedance.

# each rule = one monitored phenomenon
RULES = [
    {
        "id": "heat", "label": "Extreme heat", "phenomenon": "Temperature",
        "key": "temperature_C", "op": ">=", "unit": "°C", "icon": "🔥",
        "default": 38.0, "step": 0.5, "min": 0.0, "max": 50.0,
        "scale_min": 0.0, "scale_max": 50.0,
        "base": "warning", "escalate": 4.0,
        "advice": "Avoid outdoor activity at midday, drink water regularly, check on vulnerable people.",
    },
    {
        "id": "cold", "label": "Severe cold", "phenomenon": "Temperature",
        "key": "temperature_C", "op": "<=", "unit": "°C", "icon": "❄️",
        "default": 3.0, "step": 0.5, "min": -15.0, "max": 30.0,
        "scale_min": -10.0, "scale_max": 20.0,
        "base": "warning", "escalate": 4.0,
        "advice": "Protect crops and pipes, cover up outdoors, watch for frost at night.",
    },
    {
        "id": "wind", "label": "Strong wind", "phenomenon": "Wind",
        "key": "wind_kmh", "op": ">=", "unit": "km/h", "icon": "💨",
        "default": 45.0, "step": 1.0, "min": 5.0, "max": 120.0,
        "scale_min": 0.0, "scale_max": 120.0,
        "base": "warning", "escalate": 20.0,
        "advice": "Secure loose objects, avoid the coast and exposed roads, expect dust.",
    },
    {
        "id": "humidity", "label": "Oppressive humidity", "phenomenon": "Humidity",
        "key": "humidity_percent", "op": ">=", "unit": "%", "icon": "💧",
        "default": 92.0, "step": 1.0, "min": 30.0, "max": 100.0,
        "scale_min": 0.0, "scale_max": 100.0,
        "base": "watch", "escalate": 6.0,
        "advice": "Heat feels heavier than measured, ventilate indoor spaces.",
    },
    {
        "id": "dryness", "label": "Critical dryness", "phenomenon": "Humidity",
        "key": "humidity_percent", "op": "<=", "unit": "%", "icon": "🌵",
        "default": 18.0, "step": 1.0, "min": 5.0, "max": 60.0,
        "scale_min": 0.0, "scale_max": 100.0,
        "base": "watch", "escalate": 8.0,
        "advice": "Elevated fire risk in dry vegetation, avoid open flames outdoors.",
    },
    {
        "id": "rain", "label": "Heavy rainfall", "phenomenon": "Precipitation",
        "key": "precipitation_mm", "op": ">=", "unit": "mm", "icon": "🌧️",
        "default": 20.0, "step": 1.0, "min": 1.0, "max": 100.0,
        "scale_min": 0.0, "scale_max": 60.0,
        "base": "warning", "escalate": 20.0,
        "advice": "Localised flooding possible, avoid low points and underpasses.",
    },
]

# one-click threshold profiles
PRESETS = {
    "default": {},
    "strict": {"heat": 33.0, "cold": 6.0, "wind": 35.0, "humidity": 85.0, "dryness": 25.0, "rain": 10.0},
    "lenient": {"heat": 42.0, "cold": 0.0, "wind": 65.0, "humidity": 96.0, "dryness": 12.0, "rain": 40.0},
}

SEVERITY_RANK = {"watch": 1, "warning": 2, "danger": 3}
SEVERITY_LABEL = {"watch": "Watch", "warning": "Warning", "danger": "Danger"}


def to_number(raw):
    # returns None when the value is absent or not numeric
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def percent(value, lo, hi):
    # position of a value inside its gauge scale, in %
    if hi <= lo:
        return 0.0
    p = (value - lo) / (hi - lo) * 100
    return round(max(0.0, min(100.0, p)), 1)


def preset_thresholds(name):
    # all rules enabled, limits taken from the chosen profile
    overrides = PRESETS.get(name, {})
    result = {}
    for rule in RULES:
        limit = overrides.get(rule["id"], rule["default"])
        result[rule["id"]] = {"limit": float(limit), "enabled": True}
    return result


def parse_thresholds(args):
    # read the limits and toggles from the URL, with safe fallbacks
    preset = args.get("preset", "")
    if preset in PRESETS:
        return preset_thresholds(preset)

    configured = args.get("configured") == "1"  # the panel was submitted
    result = {}
    for rule in RULES:
        limit = rule["default"]
        enabled = True
        if configured:
            asked = to_number(args.get(rule["id"]))
            if asked is not None:
                limit = asked
            enabled = args.get("on_" + rule["id"]) == "1"  # unchecked box = rule off
        limit = max(rule["min"], min(rule["max"], limit))
        result[rule["id"]] = {"limit": round(limit, 1), "enabled": enabled}
    return result


def threshold_params(thresholds):
    # rebuild URL params so a location change keeps the configuration
    params = {"configured": "1"}
    for rule in RULES:
        cfg = thresholds[rule["id"]]
        params[rule["id"]] = cfg["limit"]
        if cfg["enabled"]:
            params["on_" + rule["id"]] = "1"
    return params


def evaluate(record, thresholds):
    # compare every rule against the record, one result per rule
    results = []
    for rule in RULES:
        cfg = thresholds[rule["id"]]
        limit = cfg["limit"]
        value = to_number(record.get(rule["key"])) if record else None

        mark = percent(limit, rule["scale_min"], rule["scale_max"])
        if rule["op"] == ">=":
            danger_left, danger_width = mark, round(100.0 - mark, 1)
        else:
            danger_left, danger_width = 0.0, mark

        item = {
            "id": rule["id"],
            "label": rule["label"],
            "phenomenon": rule["phenomenon"],
            "icon": rule["icon"],
            "unit": rule["unit"],
            "op": rule["op"],
            "advice": rule["advice"],
            "step": rule["step"],
            "min": rule["min"],
            "max": rule["max"],
            "limit": limit,
            "enabled": cfg["enabled"],
            "value": value,
            "mark": mark,
            "danger_left": danger_left,
            "danger_width": danger_width,
            "fill": percent(value, rule["scale_min"], rule["scale_max"]) if value is not None else 0.0,
            "severity": None,
            "margin": None,
            "message": "",
        }

        if not cfg["enabled"]:
            item["status"] = "off"
            item["message"] = "Rule disabled — not monitored."
        elif value is None:
            # missing data is reported, never counted as an exceedance
            item["status"] = "no-data"
            item["message"] = "Not provided by the data source — no alert raised."
        else:
            exceeded = value >= limit if rule["op"] == ">=" else value <= limit
            gap = round(value - limit, 1)
            item["margin"] = round(abs(gap), 1)
            if exceeded:
                item["status"] = "alert"
                item["severity"] = "danger" if item["margin"] >= rule["escalate"] else rule["base"]
                item["message"] = (
                    "Measured " + str(value) + " " + rule["unit"]
                    + " — threshold " + str(limit) + " " + rule["unit"]
                    + " exceeded by " + str(item["margin"]) + " " + rule["unit"] + "."
                )
            else:
                item["status"] = "ok"
                item["message"] = (
                    "Measured " + str(value) + " " + rule["unit"]
                    + " — " + str(item["margin"]) + " " + rule["unit"] + " from the threshold."
                )

        item["severity_label"] = SEVERITY_LABEL.get(item["severity"], "")
        results.append(item)

    return results


def active_alerts(results):
    # only real exceedances, most severe first
    hits = [r for r in results if r["status"] == "alert"]
    return sorted(hits, key=lambda r: SEVERITY_RANK[r["severity"]], reverse=True)


def top_severity(hits):
    # severity of the worst active alert, None when there is none
    if not hits:
        return None
    return hits[0]["severity"]