import math

EARTH_RADIUS_KM = 6371

CITIES = [
    ("beograd", 44.8176, 20.4633, 38),
    ("novi sad", 45.2671, 19.8335, 15),
    ("nis", 43.3209, 21.8958, 20),
    ("kragujevac", 44.0128, 20.9114, 12),
    ("subotica", 46.1000, 19.6667, 15),
    ("zrenjanin", 45.3836, 20.3819, 12),
    ("pancevo", 44.8708, 20.6403, 10),
    ("cacak", 43.8914, 20.3497, 10),
    ("krusevac", 43.5800, 21.3339, 10),
    ("kraljevo", 43.7258, 20.6894, 10),
    ("novi pazar", 43.1367, 20.5122, 10),
    ("smederevo", 44.6628, 20.9272, 10),
    ("leskovac", 42.9981, 21.9461, 10),
    ("uzice", 43.8556, 19.8425, 10),
    ("valjevo", 44.2751, 19.8903, 10),
    ("vranje", 42.5514, 21.9003, 10),
    ("sabac", 44.7550, 19.7100, 10),
    ("sombor", 45.7742, 19.1122, 10),
    ("pozarevac", 44.6213, 21.1878, 10),
    ("zajecar", 43.9036, 22.2647, 10),
    ("sremska mitrovica", 44.9764, 19.6122, 15),
    ("jagodina", 43.9772, 21.2611, 8),
    ("paracin", 43.8606, 21.4072, 8),
    ("vrsac", 45.1167, 21.3000, 8),
    ("kikinda", 45.8297, 20.4653, 8),
    ("pirot", 43.1531, 22.5861, 8),
    ("loznica", 44.5333, 19.2250, 8),
    ("vrnjacka banja", 43.6167, 20.8967, 6),
    ("zlatibor", 43.7283, 19.7006, 10),
    ("kopaonik", 43.2850, 20.8100, 8),
    ("ruma", 45.0081, 19.8222, 12),
    ("backa topola", 45.8139, 19.6336, 8),
    ("bajina basta", 43.9719, 19.5675, 8),
    ("svrljig", 43.4167, 22.1167, 6),
    ("ivanjica", 43.5810, 20.2290, 8),
    ("dimitrovgrad", 43.0128, 22.7778, 6),
    ("kladovo", 44.6050, 22.6128, 8),
    ("trstenik", 43.6167, 20.9994, 8),
]

def distance_km(lat1, lon1, lat2, lon2):
    """Distance between two points on Earth in km (haversine formula)."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = phi2 - phi1
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def city_from_coordinates(latitude, longitude):
    """The larger town whose radius covers the point, or '' if there is none.
    When several cover it, the one the point is relatively closest to wins (distance / radius)."""
    if latitude is None or longitude is None:
        return ""
    best_name, best_score = "", None
    for name, lat, lon, radius in CITIES:
        score = distance_km(latitude, longitude, lat, lon) / radius
        if score <= 1 and (best_score is None or score < best_score):
            best_name, best_score = name, score
    return best_name