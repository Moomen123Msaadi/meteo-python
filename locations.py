# City catalogue bound to the governorates that actually exist in the data.

from data_source import normalize

# canonical name -> cities (the data's own spelling wins at bind time)
CATALOGUE = {
    "Tunis":      ["Tunis", "La Marsa", "Carthage", "Le Bardo", "Sidi Bou Said", "Le Kram", "La Goulette"],
    "Ariana":     ["Ariana", "Raoued", "La Soukra", "Ettadhamen", "Mnihla", "Sidi Thabet", "Kalaat El Andalous"],
    "Ben Arous":  ["Ben Arous", "Radès", "Mégrine", "Ezzahra", "Hammam Lif", "Hammam Chott", "Mornag", "Fouchana", "Bou Mhel"],
    "Manouba":    ["Manouba", "Douar Hicher", "Oued Ellil", "Tebourba", "Jedaida", "Mornaguia", "Borj El Amri", "El Battan"],
    "Nabeul":     ["Nabeul", "Hammamet", "Kelibia", "Korba", "Menzel Temime", "Grombalia", "Soliman", "Dar Chaabane", "Beni Khiar"],
    "Zaghouan":   ["Zaghouan", "El Fahs", "Bir Mcherga", "Nadhour", "Zriba", "Saouaf"],
    "Bizerte":    ["Bizerte", "Menzel Bourguiba", "Mateur", "Ras Jebel", "Menzel Jemil", "Sejnane", "Ghar El Melh", "Utique"],
    "Beja":       ["Beja", "Medjez el-Bab", "Testour", "Teboursouk", "Nefza", "Amdoun", "Goubellat", "Thibar"],
    "Jendouba":   ["Jendouba", "Tabarka", "Ain Draham", "Bou Salem", "Ghardimaou", "Fernana", "Oued Meliz", "Balta-Bou Aouane"],
    "Le Kef":     ["Le Kef", "Dahmani", "Tajerouine", "Sakiet Sidi Youssef", "Nebeur", "Kalaat Senan", "Jerissa", "Sers"],
    "Siliana":    ["Siliana", "Bou Arada", "Gaafour", "Makthar", "Kesra", "Bargou", "Rouhia", "El Krib"],
    "Sousse":     ["Sousse", "Msaken", "Hammam Sousse", "Akouda", "Kalaâ Kebira", "Kalaâ Seghira", "Enfidha", "Kondar", "Sidi Bou Ali", "Hergla"],
    "Monastir":   ["Monastir", "Moknine", "Jemmal", "Ksar Hellal", "Sayada", "Teboulba", "Bekalta", "Sahline", "Ksibet el-Médiouni"],
    "Mahdia":     ["Mahdia", "El Jem", "Chebba", "Ksour Essef", "Rejiche", "Bou Merdes", "Sidi Alouane", "Melloulèche", "Ouled Chamekh"],
    "Sfax":       ["Sfax", "Sakiet Ezzit", "Sakiet Eddaier", "Chihia", "Gremda", "Thyna", "Agareb", "Jebiniana", "El Hencha", "Menzel Chaker", "Kerkennah"],
    "Kairouan":   ["Kairouan", "Chebika", "Sbikha", "Haffouz", "Oueslatia", "Bou Hajla", "Nasrallah", "Hajeb El Ayoun"],
    "Kasserine":  ["Kasserine", "Sbeitla", "Feriana", "Thala", "Foussana", "Sbiba", "Majel Bel Abbes", "Hassi El Ferid"],
    "Sidi Bouzid": ["Sidi Bouzid", "Regueb", "Jelma", "Meknassy", "Menzel Bouzaiane", "Bir El Hafey", "Souk Jedid", "Ouled Haffouz"],
    "Gabes":      ["Gabes", "Mareth", "El Hamma", "Matmata", "Ghannouch", "Metouia", "Oudhref", "Nouvelle Matmata"],
    "Medenine":   ["Medenine", "Houmt Souk", "Midoun", "Ajim", "Zarzis", "Ben Guerdane", "Beni Khedache", "Sidi Makhlouf"],
    "Tataouine":  ["Tataouine", "Ghomrassen", "Bir Lahmar", "Remada", "Dhehiba", "Smar"],
    "Gafsa":      ["Gafsa", "Metlaoui", "Redeyef", "Moularès", "El Guettar", "Mdhilla", "Sned", "Sidi Aich"],
    "Tozeur":     ["Tozeur", "Nefta", "Degache", "Tameghza", "Hazoua"],
    "Kebili":     ["Kebili", "Douz", "Souk Lahad", "Jemna", "El Golaa", "Faouar"],
}

# other spellings the source may use
ALIASES = {
    "kef": "Le Kef", "el kef": "Le Kef", "el keff": "Le Kef",
    "gabes sud": "Gabes", "gabes ouest": "Gabes",
    "kebilli": "Kebili", "kebeli": "Kebili",
    "beja nord": "Beja", "jendouba nord": "Jendouba",
    "medenine sud": "Medenine", "tatawin": "Tataouine", "tataouin": "Tataouine",
    "bizerte nord": "Bizerte", "nabeul hammamet": "Nabeul",
    "sidi bou zid": "Sidi Bouzid", "sidibouzid": "Sidi Bouzid",
    "ben arous sud": "Ben Arous", "la manouba": "Manouba", "mannouba": "Manouba",
    "sousse ville": "Sousse", "sfax ville": "Sfax", "tunis ville": "Tunis",
    "grand tunis": "Tunis", "ariana ville": "Ariana",
}

REGION_OF = {
    "Tunis": "Grand Tunis", "Ariana": "Grand Tunis", "Ben Arous": "Grand Tunis", "Manouba": "Grand Tunis",
    "Bizerte": "Nord-Est", "Nabeul": "Nord-Est", "Zaghouan": "Nord-Est",
    "Beja": "Nord-Ouest", "Jendouba": "Nord-Ouest", "Le Kef": "Nord-Ouest", "Siliana": "Nord-Ouest",
    "Sousse": "Centre-Est", "Monastir": "Centre-Est", "Mahdia": "Centre-Est", "Sfax": "Centre-Est",
    "Kairouan": "Centre-Ouest", "Kasserine": "Centre-Ouest", "Sidi Bouzid": "Centre-Ouest",
    "Gabes": "Sud-Est", "Medenine": "Sud-Est", "Tataouine": "Sud-Est",
    "Gafsa": "Sud-Ouest", "Tozeur": "Sud-Ouest", "Kebili": "Sud-Ouest",
}

REGION_ORDER = [
    "Grand Tunis", "Nord-Est", "Nord-Ouest", "Centre-Est",
    "Centre-Ouest", "Sud-Est", "Sud-Ouest", "Autres régions",
]

# filled by bind_locations()
LOCATIONS = {}
REGIONS = {}
REGION_BY_GOV = {}
MATCH_REPORT = []
MISSING_CATALOGUE = []
DATA_GOVERNORATES = []
DEFAULT_GOVERNORATE = ""
DEFAULT_CITY = ""


def bind_locations(data_governorates):
    # attach the catalogue to the names that really exist in the dataset
    global LOCATIONS, REGIONS, REGION_BY_GOV, MATCH_REPORT
    global MISSING_CATALOGUE, DATA_GOVERNORATES, DEFAULT_GOVERNORATE, DEFAULT_CITY

    lookup = {}
    for canonical in CATALOGUE:
        lookup[normalize(canonical)] = canonical
    for alias, canonical in ALIASES.items():
        lookup[normalize(alias)] = canonical

    locations = {}
    regions = {}
    region_by_gov = {}
    report = []
    used = set()

    for gov in data_governorates:
        canonical = lookup.get(normalize(gov))

        if canonical:
            used.add(canonical)
            cities = []
            for city in CATALOGUE[canonical]:
                # keep the dataset's own spelling for the main city
                cities.append(gov if normalize(city) == normalize(gov) else city)
            if gov not in cities:
                cities.insert(0, gov)
            region = REGION_OF.get(canonical, "Autres régions")
        else:
            cities = [gov]  # unknown name still selectable, never hidden
            region = "Autres régions"

        locations[gov] = cities
        region_by_gov[gov] = region
        regions.setdefault(region, []).append(gov)
        report.append({
            "name": gov,
            "canonical": canonical or "—",
            "matched": canonical is not None,
            "cities": len(cities),
            "region": region,
        })

    ordered = {}
    for region in REGION_ORDER:
        if region in regions:
            ordered[region] = sorted(regions[region])

    LOCATIONS = locations
    REGIONS = ordered
    REGION_BY_GOV = region_by_gov
    MATCH_REPORT = sorted(report, key=lambda r: r["name"])
    MISSING_CATALOGUE = sorted(set(CATALOGUE) - used)
    DATA_GOVERNORATES = sorted(locations)

    # open on Gabès when present, otherwise the first available governorate
    preferred = None
    for gov in DATA_GOVERNORATES:
        if normalize(gov) == "gabes":
            preferred = gov
            break
    DEFAULT_GOVERNORATE = preferred or (DATA_GOVERNORATES[0] if DATA_GOVERNORATES else "")
    DEFAULT_CITY = LOCATIONS[DEFAULT_GOVERNORATE][0] if DEFAULT_GOVERNORATE else ""


def get_governorates():
    return list(DATA_GOVERNORATES)


def get_cities(governorate):
    return LOCATIONS.get(governorate, [])


def get_regions():
    return REGIONS


def get_region(governorate):
    return REGION_BY_GOV.get(governorate, "Tunisia")


def resolve_location(args, allow_all=False):
    # read governorate + city from the URL and make them valid
    governorate = args.get("governorate", "")
    city = args.get("city", "")

    if allow_all and governorate == "all":
        return "all", ""

    if governorate not in LOCATIONS:
        governorate = DEFAULT_GOVERNORATE
        city = DEFAULT_CITY

    if not governorate:
        return "", ""

    cities = LOCATIONS[governorate]
    if city not in cities:
        city = cities[0]

    return governorate, city


def nearby_cities(governorate, city, limit=8):
    others = [c for c in get_cities(governorate) if c != city]
    return others[:limit]