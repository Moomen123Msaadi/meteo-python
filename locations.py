# Governorates of Tunisia, the cities inside each one, and the region grouping.
# Governorate names must match the "governorate" values in the JSON exactly.

LOCATIONS = {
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

# the 7 regions of Tunisia, used to group the governorate select
REGIONS = {
    "Grand Tunis":  ["Tunis", "Ariana", "Ben Arous", "Manouba"],
    "Nord-Est":     ["Bizerte", "Nabeul", "Zaghouan"],
    "Nord-Ouest":   ["Beja", "Jendouba", "Le Kef", "Siliana"],
    "Centre-Est":   ["Sousse", "Monastir", "Mahdia", "Sfax"],
    "Centre-Ouest": ["Kairouan", "Kasserine", "Sidi Bouzid"],
    "Sud-Est":      ["Gabes", "Medenine", "Tataouine"],
    "Sud-Ouest":    ["Gafsa", "Tozeur", "Kebili"],
}

# the app always opens on a real location, never on an empty state
DEFAULT_GOVERNORATE = "Tunis"
DEFAULT_CITY = "Tunis"


def get_governorates():
    # list of all governorates, sorted A-Z
    return sorted(LOCATIONS.keys())


def get_cities(governorate):
    # cities of one governorate, empty list if unknown
    return LOCATIONS.get(governorate, [])


def get_regions():
    # regions with their governorates, keeping only names present in LOCATIONS
    result = {}
    for region, members in REGIONS.items():
        kept = [g for g in members if g in LOCATIONS]
        if kept:
            result[region] = kept
    return result


def get_region(governorate):
    # region name of a governorate
    for region, members in REGIONS.items():
        if governorate in members:
            return region
    return "Tunisia"


def resolve_location(args, allow_all=False):
    # read governorate + city from the URL and make them valid
    governorate = args.get("governorate", "")
    city = args.get("city", "")

    if allow_all and governorate == "all":
        return "all", ""

    if governorate not in LOCATIONS:
        governorate = DEFAULT_GOVERNORATE
        city = DEFAULT_CITY

    # a city outside the governorate is replaced by that governorate's first city
    if city not in LOCATIONS[governorate]:
        city = LOCATIONS[governorate][0]

    return governorate, city


def nearby_cities(governorate, city, limit=8):
    # other cities of the same governorate, for the one-click switch chips
    others = [c for c in get_cities(governorate) if c != city]
    return others[:limit]