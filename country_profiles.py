"""Starting country profiles (1934-1936 borders) and daily growth rates.

Every country starts with a non-zero stock of money, political power, troops,
manpower, food, oil and raw materials. Values scale with the historical land
area, population and industrial level of the country at that time, plus its
known natural resources (e.g. Iranian/Venezuelan oil, Swedish iron,
Chinese tungsten, Turkish chromium, Czechoslovak uranium).
"""
import math

POLITICAL_POWER_CAP = 250

# code: (area in thousand km², population in millions, industry tier 1-5)
COUNTRY_SIZE = {
    "DE": (470, 67, 5), "IT": (310, 43, 4), "JP": (680, 90, 4), "HU": (93, 9, 2), "RO": (295, 19, 2),
    "BG": (103, 6, 1), "FI": (383, 3.7, 2), "TH": (514, 14, 1), "GB": (244, 47, 5), "US": (7840, 128, 5),
    "FR": (551, 42, 4), "PL": (389, 34, 2), "CN": (4500, 450, 1), "CA": (9980, 11, 3), "AU": (7690, 6.8, 2),
    "NZ": (268, 1.6, 2), "IN": (4100, 350, 2), "ZA": (1220, 9.6, 2), "NL": (34, 8.5, 3), "BE": (30, 8.3, 3),
    "NO": (324, 2.9, 2), "DK": (43, 3.7, 2), "GR": (130, 7, 1), "YU": (248, 15, 1), "CZ": (140, 15, 3),
    "LU": (2.6, 0.3, 2), "BR": (8510, 40, 1), "MX": (1970, 19, 1), "SU": (21700, 170, 4), "MN": (1560, 0.8, 1),
    "IR": (1650, 15, 1), "TR": (783, 16, 1), "ES": (505, 25, 2), "PT": (92, 7.3, 1), "SE": (449, 6.3, 3),
    "CH": (41, 4.1, 3), "IE": (70, 3, 1), "AF": (650, 10, 1), "SA": (2150, 3, 1), "IQ": (438, 3.5, 1),
    "EG": (1000, 16, 1), "ET": (1100, 12, 1), "AR": (2780, 13, 2), "CL": (756, 4.6, 1), "CO": (1140, 8.7, 1),
    "PE": (1285, 6.5, 1), "VE": (916, 3.4, 1), "CU": (110, 4.2, 1), "EE": (47, 1.1, 1), "LV": (65, 1.95, 1),
    "LT": (55, 2.4, 1), "TB": (1200, 1.2, 1), "NP": (147, 6, 1), "BT": (38, 0.3, 1), "YE": (195, 3.5, 1),
    "OM": (300, 0.5, 1), "IS": (103, 0.12, 1), "AL": (28.7, 1, 1), "UY": (176, 2, 1), "PY": (406, 1, 1),
    "BO": (1100, 3, 1), "EC": (280, 2.6, 1), "GT": (109, 2.2, 1), "HN": (112, 1, 1), "SV": (21, 1.6, 1),
    "NI": (130, 0.8, 1), "CR": (51, 0.6, 1), "PA": (75, 0.5, 1), "DO": (48, 1.5, 1), "HT": (27.7, 2.5, 1),
    "LR": (111, 1.5, 1), "PH": (300, 14, 1), "SK": (38, 2.6, 2), "CP": (300, 10, 1), "TU": (170, 0.1, 1),
    "MZ": (1300, 35, 2), "AT": (84, 6.8, 2), "RU": (21700, 170, 4),
}

# Historical natural resources: resource -> richness 1 (some) .. 3 (major producer)
COUNTRY_RESOURCES = {
    "DE": {"coal": 3, "iron": 1}, "IT": {"bauxite": 2}, "JP": {"coal": 2, "copper": 1}, "HU": {"bauxite": 3, "oil": 1},
    "RO": {"oil": 3}, "BG": {"coal": 1}, "FI": {"copper": 2}, "TH": {"rubber": 2, "tungsten": 1},
    "GB": {"coal": 3, "iron": 2}, "US": {"oil": 3, "coal": 3, "iron": 3, "copper": 3, "uranium": 1},
    "FR": {"iron": 3, "bauxite": 2, "coal": 2}, "PL": {"coal": 3}, "CN": {"tungsten": 3, "coal": 2},
    "CA": {"gold": 2, "copper": 2, "iron": 1, "uranium": 1}, "AU": {"gold": 2, "iron": 2, "coal": 1}, "NZ": {"gold": 1},
    "IN": {"iron": 2, "coal": 2, "chromium": 1}, "ZA": {"gold": 3, "chromium": 2, "coal": 2}, "NL": {"coal": 1},
    "BE": {"coal": 2, "uranium": 1}, "NO": {"copper": 1, "iron": 1}, "DK": {}, "GR": {"chromium": 1, "bauxite": 1},
    "YU": {"bauxite": 2, "copper": 2, "chromium": 1}, "CZ": {"coal": 2, "iron": 1, "uranium": 2}, "LU": {"iron": 2},
    "BR": {"iron": 2, "rubber": 2, "gold": 1}, "MX": {"oil": 2, "copper": 1}, "SU": {"oil": 3, "coal": 3, "iron": 3, "chromium": 2, "gold": 2, "uranium": 1},
    "RU": {"oil": 3, "coal": 3, "iron": 3, "chromium": 2, "gold": 2, "uranium": 1},
    "MN": {"coal": 1}, "IR": {"oil": 3, "copper": 1}, "TR": {"chromium": 3, "coal": 1}, "ES": {"tungsten": 2, "iron": 2, "copper": 1},
    "PT": {"tungsten": 2}, "SE": {"iron": 3}, "CH": {}, "IE": {}, "AF": {"copper": 1}, "SA": {"oil": 2}, "IQ": {"oil": 3},
    "EG": {"oil": 1}, "ET": {"gold": 1}, "AR": {"oil": 1}, "CL": {"copper": 3}, "CO": {"oil": 2, "gold": 1},
    "PE": {"copper": 2, "oil": 1}, "VE": {"oil": 3}, "CU": {"chromium": 1}, "EE": {"oil": 1}, "LV": {}, "LT": {},
    "TB": {"gold": 1}, "NP": {}, "BT": {}, "YE": {}, "OM": {"oil": 1}, "IS": {}, "AL": {"chromium": 1, "oil": 1},
    "UY": {}, "PY": {}, "BO": {"tungsten": 2}, "EC": {"oil": 1}, "GT": {}, "HN": {}, "SV": {}, "NI": {}, "CR": {},
    "PA": {}, "DO": {"bauxite": 1}, "HT": {"bauxite": 1}, "LR": {"rubber": 2}, "PH": {"chromium": 1, "gold": 1},
    "SK": {"iron": 1}, "CP": {"coal": 1}, "TU": {"gold": 1}, "MZ": {"coal": 2, "iron": 1}, "AT": {"iron": 1},
}

MINE_FOR_RESOURCE = {
    "iron": "mine_iron", "coal": "mine_coal", "copper": "mine_copper", "bauxite": "mine_bauxite",
    "rubber": "mine_rubber", "chromium": "mine_chromium", "tungsten": "mine_tungsten", "gold": "mine_gold",
    "oil": "mine_oil",
}
MATERIALS = ("gold", "iron", "coal", "copper", "bauxite", "rubber", "chromium", "tungsten", "uranium")


def _size(code):
    return COUNTRY_SIZE.get(str(code or "").upper(), (150, 3, 1))


def daily_rates(code):
    area, pop, tier = _size(code)
    manpower = int(max(500, min(120_000, round(pop * 1_000_000 * 0.0006, -2))))
    return {
        "political_power": 16 + 4 * tier,
        "manpower": manpower,
        "manpower_cap": manpower * 30,
        "political_power_cap": POLITICAL_POWER_CAP,
    }


def starting_profile(code):
    code = str(code or "").upper()
    area, pop, tier = _size(code)
    res = COUNTRY_RESOURCES.get(code, {})
    root_area, root_pop = math.sqrt(area), math.sqrt(pop)
    income = int(round(4000 + 2600 * root_pop * (0.5 + 0.3 * tier), -2))
    money = int(round(income * 5 + 40_000 + root_area * 600, -3))
    infantry = int(round(min(2_000_000, max(8_000, pop * 1_000_000 * 0.006 * (0.7 + 0.15 * tier))), -3))
    rates = daily_rates(code)
    oil = int(round(3_000 + area * 2 + res.get("oil", 0) * (6_000 + root_area * 120), -2))
    food = int(round(min(200_000, 8_000 + pop * 800 + area * 3), -2))
    materials = {}
    for key in MATERIALS:
        level = res.get(key, 0)
        if key == "uranium":
            materials[key] = level * 40
            continue
        base = 120 + area * 0.25 + tier * 60
        if key == "gold":
            base = 20 + area * 0.02
        bonus = level * (900 + root_area * 45) * (0.15 if key == "gold" else 1)
        materials[key] = int(round(base + bonus, -1))
    buildings = {}
    for key, level in res.items():
        mine = MINE_FOR_RESOURCE.get(key)
        if mine and level >= 2:
            buildings[mine] = level - 1
    buildings["farm_s"] = int(max(1, min(4, 1 + pop // 25)))
    return {
        "power": int(min(POLITICAL_POWER_CAP, 40 + 12 * tier + (10 if pop >= 30 else 0))),
        "money": money,
        "income": income,
        "infantry": infantry,
        "manpower": rates["manpower"] * 8,
        "satisfaction": 58 + tier * 3 + (4 if pop < 20 else 0),
        "oil": oil,
        "food": food,
        "materials": materials,
        "buildings": buildings,
        "area": area,
        "population": pop,
        "industry": tier,
    }


def public_profiles(codes):
    out = {}
    for code in codes:
        p = starting_profile(code)
        out[code] = {k: p[k] for k in ("power", "money", "income", "infantry", "manpower", "satisfaction", "oil", "food", "area", "population")}
    return out
