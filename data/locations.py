
LOCATIONS = {
    "Tunis": [
        "Tunis",
        "La Marsa",
        "Carthage",
        "Le Bardo",
        "Sidi Bou Said",
        "Le Kram",
        "La Goulette",
    ],

    "Ariana": [
        "Ariana",
        "Raoued",
        "La Soukra",
        "Ettadhamen",
        "Mnihla",
        "Sidi Thabet",
        "Kalaat El Andalous",
    ],

    "Ben Arous": [
        "Ben Arous",
        "Radès",
        "Mégrine",
        "Ezzahra",
        "Hammam Lif",
        "Hammam Chott",
        "Mornag",
        "Fouchana",
        "Bou Mhel",
    ],

    "Manouba": [
        "Manouba",
        "Douar Hicher",
        "Oued Ellil",
        "Tebourba",
        "Jedaida",
        "Mornaguia",
        "Borj El Amri",
        "El Battan",
    ],

    "Nabeul": [
        "Nabeul",
        "Hammamet",
        "Kelibia",
        "Korba",
        "Menzel Temime",
        "Grombalia",
        "Soliman",
        "Dar Chaabane",
        "Beni Khiar",
    ],

    "Zaghouan": [
        "Zaghouan",
        "El Fahs",
        "Bir Mcherga",
        "Nadhour",
        "Zriba",
        "Saouaf",
    ],

    "Bizerte": [
        "Bizerte",
        "Menzel Bourguiba",
        "Mateur",
        "Ras Jebel",
        "Menzel Jemil",
        "Sejnane",
        "Ghar El Melh",
        "Utique",
    ],

    "Beja": [
        "Beja",
        "Medjez el-Bab",
        "Testour",
        "Teboursouk",
        "Nefza",
        "Amdoun",
        "Goubellat",
        "Thibar",
    ],

    "Jendouba": [
        "Jendouba",
        "Tabarka",
        "Ain Draham",
        "Bou Salem",
        "Ghardimaou",
        "Fernana",
        "Oued Meliz",
        "Balta-Bou Aouane",
    ],

    "Le Kef": [
        "Le Kef",
        "Dahmani",
        "Tajerouine",
        "Sakiet Sidi Youssef",
        "Nebeur",
        "Kalaat Senan",
        "Jerissa",
        "Sers",
    ],

    "Siliana": [
        "Siliana",
        "Bou Arada",
        "Gaafour",
        "Makthar",
        "Kesra",
        "Bargou",
        "Rouhia",
        "El Krib",
    ],

    "Sousse": [
        "Sousse",
        "Msaken",
        "Hammam Sousse",
        "Akouda",
        "Kalaâ Kebira",
        "Kalaâ Seghira",
        "Enfidha",
        "Kondar",
        "Sidi Bou Ali",
        "Hergla",
    ],

    "Monastir": [
        "Monastir",
        "Moknine",
        "Jemmal",
        "Ksar Hellal",
        "Sayada",
        "Teboulba",
        "Bekalta",
        "Sahline",
        "Ksibet el-Médiouni",
    ],

    "Mahdia": [
        "Mahdia",
        "El Jem",
        "Chebba",
        "Ksour Essef",
        "Rejiche",
        "Bou Merdes",
        "Sidi Alouane",
        "Melloulèche",
        "Ouled Chamekh",
    ],

    "Sfax": [
        "Sfax",
        "Sakiet Ezzit",
        "Sakiet Eddaier",
        "Chihia",
        "Gremda",
        "Thyna",
        "Agareb",
        "Jebiniana",
        "El Hencha",
        "Menzel Chaker",
        "Kerkennah",
    ],

    "Kairouan": [
        "Kairouan",
        "Chebika",
        "Sbikha",
        "Haffouz",
        "Oueslatia",
        "Bou Hajla",
        "Nasrallah",
        "Hajeb El Ayoun",
    ],

    "Kasserine": [
        "Kasserine",
        "Sbeitla",
        "Feriana",
        "Thala",
        "Foussana",
        "Sbiba",
        "Majel Bel Abbes",
        "Hassi El Ferid",
    ],

    "Sidi Bouzid": [
        "Sidi Bouzid",
        "Regueb",
        "Jelma",
        "Meknassy",
        "Menzel Bouzaiane",
        "Bir El Hafey",
        "Souk Jedid",
        "Ouled Haffouz",
    ],

    "Gabes": [
        "Gabes",
        "Mareth",
        "El Hamma",
        "Matmata",
        "Ghannouch",
        "Metouia",
        "Oudhref",
        "Nouvelle Matmata",
    ],

    "Medenine": [
        "Medenine",
        "Houmt Souk",
        "Midoun",
        "Ajim",
        "Zarzis",
        "Ben Guerdane",
        "Beni Khedache",
        "Sidi Makhlouf",
    ],

    "Tataouine": [
        "Tataouine",
        "Ghomrassen",
        "Bir Lahmar",
        "Remada",
        "Dhehiba",
        "Smar",
    ],

    "Gafsa": [
        "Gafsa",
        "Metlaoui",
        "Redeyef",
        "Moularès",
        "El Guettar",
        "Mdhilla",
        "Sned",
        "Sidi Aich",
    ],

    "Tozeur": [
        "Tozeur",
        "Nefta",
        "Degache",
        "Tameghza",
        "Hazoua",
    ],

    "Kebili": [
        "Kebili",
        "Douz",
        "Souk Lahad",
        "Jemna",
        "El Golaa",
        "Faouar",
    ],
}


def get_governorates():
    """Retourne la liste des gouvernorats disponibles."""
    return sorted(LOCATIONS.keys())


def get_cities(governorate):
    """Retourne les villes d'un gouvernorat donné."""
    return LOCATIONS.get(governorate, [])
