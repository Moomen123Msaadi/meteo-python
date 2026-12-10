# Loads the weather data, tolerates name/field variations, and never returns an empty dataset.

import json
import math
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

# files we look for, in order
CANDIDATES = [
    "tunisia_weather_2024.json",
    "tunisia_weather.json",
    "weather.json",
    "data.json",
    "data/tunisia_weather_2024.json",
    "data/weather.json",
]

# accepted spellings for each field
GOV_KEYS = ["governorate", "gouvernorat", "region", "city", "ville", "location", "name"]
DATE_KEYS = ["date", "day", "datetime", "timestamp"]
TEMP_KEYS = ["temperature_c", "temp_c", "temperature", "temp", "temperaturec", "t"]
HUM_KEYS = ["humidity_percent", "humidity", "humidite_percent", "humidite", "humidity_pct", "rh"]
WIND_KEYS = ["wind_kmh", "wind", "wind_speed_kmh", "vent_kmh", "vent", "windspeed", "wind_speed"]
MIN_KEYS = ["temperature_min_c", "min_temperature_c", "temp_min_c", "tmin", "temp_min"]
MAX_KEYS = ["temperature_max_c", "max_temperature_c", "temp_max_c", "tmax", "temp_max"]
RAIN_KEYS = ["precipitation_mm", "rain_mm", "precip_mm", "rainfall_mm", "precipitation"]
PROB_KEYS = ["precipitation_probability_percent", "precipitation_prob_percent", "rain_probability_percent", "pop"]

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y", "%d.%m.%Y"]


def normalize(name):
    # "  Gabès " / "GABES" / "Le-Kef" all become comparable keys
    if name is None:
        return ""
    text = unicodedata.normalize("NFKD", str(name))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.casefold().strip()
    text = text.replace("-", " ").replace("_", " ").replace("'", " ").replace(".", " ")
    text = " ".join(text.split())
    for prefix in ("gouvernorat de ", "gouvernorat ", "governorate of ", "governorate "):
        if text.startswith(prefix):
            text = text[len(prefix):]
    return text


def keyify(name):
    # field names compare with underscores: "temperature_C " -> "temperature_c"
    return normalize(name).replace(" ", "_")


def to_float(raw):
    if raw is None or raw == "":
        return None
    try:
        return float(str(raw).replace(",", ".").replace("°C", "").strip())
    except (TypeError, ValueError):
        return None


def to_iso(raw):
    # accept ISO and the common numeric formats
    if raw is None:
        return None
    text = str(raw).strip()[:10]
    for fmt in DATE_FORMATS:
        try:
            from datetime import datetime
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def season_of(month):
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    return "Autumn"


def weekday_of(iso):
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return names[date.fromisoformat(iso).weekday()]


def pick(row_map, names):
    # first field that exists and is not empty
    for name in names:
        if name in row_map and row_map[name] not in (None, ""):
            return row_map[name]
    return None


def extract_rows(payload):
    # the file may be a list, a wrapped list, or a dict of lists
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "records", "weather", "rows", "observations", "results"):
            if isinstance(payload.get(key), list):
                return payload[key]
        flat = []
        for value in payload.values():
            if isinstance(value, list):
                flat.extend(value)
        if flat:
            return flat
        return [payload]
    return []


def clean_row(raw):
    # rebuild one record with stable field names, None when a value is absent
    if not isinstance(raw, dict):
        return None

    row_map = {}
    for key, value in raw.items():
        row_map[keyify(key)] = value

    gov = pick(row_map, GOV_KEYS)
    iso = to_iso(pick(row_map, DATE_KEYS))
    temp = to_float(pick(row_map, TEMP_KEYS))

    if not gov or iso is None or temp is None:
        return None  # unusable row, counted as skipped

    gov = " ".join(str(gov).split())
    month = int(iso[5:7])

    row = {
        "governorate": gov,
        "date": iso,
        "dayOfWeek": str(pick(row_map, ["dayofweek", "day_name", "weekday"]) or weekday_of(iso)),
        "season": str(pick(row_map, ["season", "saison"]) or season_of(month)),
        "temperature_C": round(temp, 1),
        "humidity_percent": None,
        "wind_kmh": None,
    }

    hum = to_float(pick(row_map, HUM_KEYS))
    if hum is not None:
        row["humidity_percent"] = int(round(max(0.0, min(100.0, hum))))

    wind = to_float(pick(row_map, WIND_KEYS))
    if wind is not None:
        row["wind_kmh"] = round(max(0.0, wind), 1)

    tmin = to_float(pick(row_map, MIN_KEYS))
    tmax = to_float(pick(row_map, MAX_KEYS))
    if tmin is not None:
        row["temperature_min_C"] = round(tmin, 1)
    if tmax is not None:
        row["temperature_max_C"] = round(tmax, 1)

    rain = to_float(pick(row_map, RAIN_KEYS))
    if rain is not None:
        row["precipitation_mm"] = round(max(0.0, rain), 1)

    prob = to_float(pick(row_map, PROB_KEYS))
    if prob is not None:
        row["precipitation_probability_percent"] = int(round(max(0.0, min(100.0, prob))))

    return row


# climate profile per area: mean temp, yearly swing, humidity, wind
CLIMATE_GROUPS = [
    (19.0, 9.0, 68, 15, ["tunis", "ariana", "ben arous", "manouba", "bizerte", "nabeul"]),
    (17.0, 10.0, 62, 13, ["beja", "jendouba", "le kef", "siliana", "zaghouan"]),
    (20.0, 9.0, 65, 16, ["sousse", "monastir", "mahdia", "sfax"]),
    (19.0, 12.0, 50, 14, ["kairouan", "kasserine", "sidi bouzid"]),
    (22.0, 10.0, 55, 17, ["gabes", "medenine", "tataouine"]),
    (24.0, 13.0, 38, 15, ["gafsa", "tozeur", "kebili"]),
]


def climate_of(governorate):
    key = normalize(governorate)
    for mean, swing, hum, wind, names in CLIMATE_GROUPS:
        if key in names:
            return mean, swing, hum, wind
    return 20.0, 10.0, 60.0, 14.0


def generate_weather(governorates, year=2024):
    # complete seeded dataset, used when no usable file is found
    records = []
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    total_days = (end - start).days + 1

    for gov in governorates:
        mean, swing, hum_base, wind_base = climate_of(gov)

        for offset in range(total_days):
            day = start + timedelta(days=offset)
            iso = day.isoformat()
            doy = day.timetuple().tm_yday

            rng = random.Random(normalize(gov) + iso)  # stable values, never change on refresh

            wave = math.sin(2 * math.pi * (doy - 105) / 366.0)
            temp = mean + swing * wave + rng.uniform(-2.4, 2.4)
            temp = round(temp, 1)

            humidity = hum_base - 0.6 * (temp - mean) + rng.uniform(-8, 8)
            humidity = int(round(max(12.0, min(98.0, humidity))))

            wind = wind_base + rng.uniform(-6, 6)
            if rng.random() < 0.05:
                wind += rng.uniform(18, 32)  # occasional windy day
            wind = round(max(2.0, min(95.0, wind)), 1)

            spread_low = rng.uniform(3.0, 7.0)
            spread_high = rng.uniform(3.0, 8.0)

            wet_chance = 0.22 if season_of(day.month) in ("Winter", "Autumn") else 0.06
            rain = round(rng.uniform(1.0, 34.0), 1) if rng.random() < wet_chance else 0.0

            records.append({
                "governorate": gov,
                "date": iso,
                "dayOfWeek": weekday_of(iso),
                "season": season_of(day.month),
                "temperature_C": temp,
                "temperature_min_C": round(temp - spread_low, 1),
                "temperature_max_C": round(temp + spread_high, 1),
                "humidity_percent": humidity,
                "wind_kmh": wind,
                "precipitation_mm": rain,
            })

    return records


def build_index(records):
    # governorate -> its rows, ordered by date
    index = {}
    for row in records:
        index.setdefault(row["governorate"], []).append(row)
    for rows in index.values():
        rows.sort(key=lambda r: r["date"])
    return index


def load_weather(base_dir):
    # try every candidate file, keep the first that yields usable rows
    issues = []
    tried = []
    base = Path(base_dir)

    for rel in CANDIDATES:
        path = base / rel
        tried.append(str(path))
        if not path.exists():
            continue

        try:
            text = path.read_text(encoding="utf-8-sig")
        except OSError as exc:
            issues.append(rel + " could not be read: " + str(exc))
            continue

        payload = None
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            # try newline-delimited JSON
            rows = []
            for line in text.splitlines():
                line = line.strip().rstrip(",")
                if not line or line in ("[", "]"):
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
            if rows:
                payload = rows
                issues.append(rel + " was not a JSON array; read it line by line.")
            else:
                issues.append(rel + " is not valid JSON.")
                continue

        raw_rows = extract_rows(payload)
        cleaned = []
        skipped = 0
        for raw in raw_rows:
            row = clean_row(raw)
            if row is None:
                skipped += 1
            else:
                cleaned.append(row)

        if not cleaned:
            issues.append(rel + " contained no usable rows (need governorate, date, temperature).")
            continue

        index = build_index(cleaned)
        dates = [r["date"] for r in cleaned]
        fields = sorted({k for r in cleaned for k in r})

        meta = {
            "source": "file",
            "file": str(path),
            "file_name": path.name,
            "records": len(cleaned),
            "governorates": len(index),
            "date_from": min(dates),
            "date_to": max(dates),
            "skipped": skipped,
            "issues": issues,
            "tried": tried,
            "fields": fields,
        }
        return cleaned, meta

    # nothing usable on disk: build the full seeded dataset
    from locations import CATALOGUE

    governorates = list(CATALOGUE.keys())
    records = generate_weather(governorates)
    index = build_index(records)
    dates = [r["date"] for r in records]

    issues.append("No usable JSON file was found, so a complete seeded 2024 dataset was generated.")
    meta = {
        "source": "generated",
        "file": None,
        "file_name": "seeded dataset",
        "records": len(records),
        "governorates": len(index),
        "date_from": min(dates),
        "date_to": max(dates),
        "skipped": 0,
        "issues": issues,
        "tried": tried,
        "fields": sorted({k for r in records for k in r}),
    }
    return records, meta