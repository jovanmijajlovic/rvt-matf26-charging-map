import unicodedata

from functions.cities import city_from_coordinates

CYRILLIC_TO_LATIN = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e", "ж": "z",
    "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj", "м": "m", "н": "n",
    "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "ћ": "c", "у": "u",
    "ф": "f", "х": "h", "ц": "c", "ч": "c", "џ": "dz", "ш": "s", "đ": "dj",
}

# Words OCM adds around a town name: "Novi Sad Municipality", "Градска општина Гроцка".
NOISE_WORDS = ("urban municipality", "municipality", "gradska opstina")

TOWN_ALIASES = {"belgrade": "beograd", "belgrad": "beograd"}

# Serbian postal codes 11000-11999 belong to the City of Belgrade.
BELGRADE_POSTCODE_PREFIX = "11"


def normalize_town(text):
    """'  Београд ', 'Belgrade', 'BEOGRAD' -> 'beograd'. Used both when writing and when searching."""
    town = (text or "").strip().lower()
    # Cyrillic (and đ) to plain Latin, letter by letter.
    town = "".join(CYRILLIC_TO_LATIN.get(letter, letter) for letter in town)
    # NFKD splits "č" into "c" + a mark; the marks are then dropped.
    town = "".join(
        letter for letter in unicodedata.normalize("NFKD", town)
        if not unicodedata.combining(letter)
    )
    town = " ".join(town.split())
    for words in NOISE_WORDS:
        town = town.replace(words, "")
    town = " ".join(town.split())
    return TOWN_ALIASES.get(town, town)


def town_from_address(address):
    """The town we store for a charger: OCM's town text, normalized.
    Only when the text is missing do we look for a larger town by the coordinates."""
    town = normalize_town(address.get("Town"))
    if town:
        return town
    city = city_from_coordinates(address.get("Latitude"), address.get("Longitude"))
    if city:
        return city
    postcode = str(address.get("Postcode") or "").strip()
    if postcode.startswith(BELGRADE_POSTCODE_PREFIX):
        return "beograd"
    return ""