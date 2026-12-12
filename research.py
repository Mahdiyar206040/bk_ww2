"""Research & technology tree (HOI4-style) for Burnt Kingdoms WW2.

Every technology belongs to a branch, needs its prerequisites, costs money and
real hours to research, and cannot be started before its historical year.
Some military equipment (and the advanced, tech-only items below) cannot be
produced until the technology that unlocks it has been researched.
"""
import os
import time

from national_focus import focus_research_slots, research_bonus as focus_research_bonus
from datetime import datetime, timedelta, timezone

GAME_START_YEAR = 1934
GAME_END_YEAR = 1950
try:
    GAME_DAYS_PER_YEAR = max(1, int(os.getenv("GAME_DAYS_PER_YEAR", "2")))
except ValueError:
    GAME_DAYS_PER_YEAR = 2
BASE_RESEARCH_SLOTS = 2

TEHRAN_TZ = timezone(timedelta(hours=3, minutes=30))

TECH_BRANCHES = [
    {"id": "infantry", "fa": "پیاده‌نظام", "desc": "سلاح‌های سبک، مسلسل و تجهیزات سرباز"},
    {"id": "artillery", "fa": "توپخانه", "desc": "توپخانهٔ صحرایی و راکت‌انداز"},
    {"id": "armor", "fa": "زرهی", "desc": "موتوریزه‌سازی، تانک سبک تا سنگین"},
    {"id": "air", "fa": "نیروی هوایی", "desc": "جنگنده، بمب‌افکن و موتور جت"},
    {"id": "naval", "fa": "نیروی دریایی", "desc": "ناوشکن، رزمناو، ناو جنگی و هواپیمابر"},
    {"id": "electronics", "fa": "الکترونیک و موشک", "desc": "رادار، محاسبه و موشک‌سازی"},
    {"id": "nuclear", "fa": "فناوری هسته‌ای", "desc": "پژوهش اتمی، راکتور و بمب اتمی"},
]

# id: name, branch, year (cannot start earlier), prereqs, money cost, hours, description, bonus
TECHS = {
    # پیاده‌نظام
    "inf_weapons_1": {"fa": "سلاح پیاده‌نظام ۱", "en": "Infantry Weapons I", "branch": "infantry", "year": 1934, "prereqs": [], "cost": 6000, "hours": 4,
                      "desc": "استانداردسازی مسلسل‌های سبک و متوسط و تولید انبوه آن‌ها."},
    "inf_weapons_2": {"fa": "سلاح پیاده‌نظام ۲", "en": "Infantry Weapons II", "branch": "infantry", "year": 1936, "prereqs": ["inf_weapons_1"], "cost": 12000, "hours": 8,
                      "desc": "تفنگ‌های خودکار و مسلسل‌های سنگین نسل جدید."},
    "inf_weapons_3": {"fa": "تفنگ تهاجمی", "en": "Assault Rifles", "branch": "infantry", "year": 1943, "prereqs": ["inf_weapons_2"], "cost": 30000, "hours": 16,
                      "desc": "نخستین تفنگ‌های تهاجمی با فشنگ میانی؛ تولید StG 44 را باز می‌کند."},
    # توپخانه
    "artillery_1": {"fa": "توپخانهٔ صحرایی", "en": "Field Artillery", "branch": "artillery", "year": 1934, "prereqs": [], "cost": 8000, "hours": 6,
                    "desc": "هویتزرها و توپ‌های صحرایی برای پشتیبانی آتش لشکرها."},
    "artillery_2": {"fa": "توپخانهٔ پیشرفته", "en": "Improved Artillery", "branch": "artillery", "year": 1938, "prereqs": ["artillery_1"], "cost": 16000, "hours": 10,
                    "desc": "برد بیشتر، کالیبر بزرگ‌تر و هدایت آتش بهتر."},
    "rocket_artillery": {"fa": "راکت‌انداز چندلول", "en": "Rocket Artillery", "branch": "artillery", "year": 1939, "prereqs": ["artillery_2"], "cost": 22000, "hours": 12,
                         "desc": "آتش انبوه راکت روی کامیون؛ تولید کاتیوشا را باز می‌کند."},
    # زرهی
    "motorization": {"fa": "موتوریزه‌سازی", "en": "Motorization", "branch": "armor", "year": 1934, "prereqs": [], "cost": 7000, "hours": 5,
                     "desc": "خودروهای زرهی و تانکت‌ها برای شناسایی و تحرک."},
    "armor_light": {"fa": "تانک سبک", "en": "Light Tanks", "branch": "armor", "year": 1934, "prereqs": ["motorization"], "cost": 10000, "hours": 6,
                    "desc": "طراحی و تولید تانک‌های سبک و سریع."},
    "armor_medium": {"fa": "تانک متوسط", "en": "Medium Tanks", "branch": "armor", "year": 1936, "prereqs": ["armor_light"], "cost": 18000, "hours": 10,
                     "desc": "تانک‌های متوسط و تانک پیاده‌نظام با زره و توپ قوی‌تر."},
    "armor_heavy": {"fa": "تانک سنگین", "en": "Heavy Tanks", "branch": "armor", "year": 1937, "prereqs": ["armor_medium"], "cost": 26000, "hours": 14,
                    "desc": "تانک‌های سنگین چندبرجکی برای شکستن خطوط دفاعی."},
    "armor_modern": {"fa": "تانک سنگین مدرن", "en": "Modern Heavy Tanks", "branch": "armor", "year": 1942, "prereqs": ["armor_heavy"], "cost": 40000, "hours": 20,
                     "desc": "زره ضخیم و توپ ۸۸ میلی‌متری؛ تولید تانک کلاس تایگر را باز می‌کند."},
    # نیروی هوایی
    "fighter_1": {"fa": "جنگندهٔ پایه", "en": "Interwar Fighter", "branch": "air", "year": 1934, "prereqs": [], "cost": 9000, "hours": 6,
                  "desc": "جنگنده‌های دوباله و تک‌بالهٔ نخستین."},
    "bomber_1": {"fa": "بمب‌افکن پایه", "en": "Interwar Bomber", "branch": "air", "year": 1934, "prereqs": [], "cost": 9000, "hours": 6,
                 "desc": "بمب‌افکن‌های سبک و متوسط برای پشتیبانی نزدیک."},
    "naval_bomber": {"fa": "بمب‌افکن اژدرافکن", "en": "Naval Bomber", "branch": "air", "year": 1935, "prereqs": ["bomber_1"], "cost": 14000, "hours": 8,
                     "desc": "هواپیماهای اژدرافکن برای حمله به ناوگان دشمن."},
    "strat_bomber": {"fa": "بمب‌افکن راهبردی", "en": "Strategic Bomber", "branch": "air", "year": 1936, "prereqs": ["bomber_1"], "cost": 24000, "hours": 12,
                     "desc": "بمب‌افکن‌های سنگین چندموتوره برای بمباران صنایع دشمن."},
    "fighter_2": {"fa": "جنگندهٔ مدرن", "en": "Modern Fighter", "branch": "air", "year": 1939, "prereqs": ["fighter_1"], "cost": 18000, "hours": 10,
                  "desc": "جنگنده‌های تک‌بالهٔ سریع با موتور قوی؛ جنگنده‌های ملی پیشرفته را باز می‌کند."},
    "bomber_2": {"fa": "بمب‌افکن مدرن", "en": "Modern Bomber", "branch": "air", "year": 1939, "prereqs": ["bomber_1"], "cost": 18000, "hours": 10,
                 "desc": "بمب‌افکن‌های سریع دوموتوره و هواپیماهای پشتیبانی نزدیک."},
    "jet_engine": {"fa": "موتور جت", "en": "Jet Engine", "branch": "air", "year": 1943, "prereqs": ["fighter_1", "electronics_1"], "cost": 45000, "hours": 22,
                   "desc": "پیشرانهٔ توربوجت؛ تولید جنگندهٔ جت را باز می‌کند."},
    # نیروی دریایی
    "destroyer_1": {"fa": "ناوشکن", "en": "Destroyers", "branch": "naval", "year": 1934, "prereqs": [], "cost": 9000, "hours": 6,
                    "desc": "ناوشکن‌ها و ناوهای اژدرافکن برای اسکورت و ضد زیردریایی."},
    "submarine_1": {"fa": "زیردریایی", "en": "Submarines", "branch": "naval", "year": 1934, "prereqs": [], "cost": 10000, "hours": 6,
                    "desc": "جنگ زیر سطح آب و قطع خطوط تدارکاتی."},
    "cruiser_1": {"fa": "رزمناو", "en": "Cruisers", "branch": "naval", "year": 1934, "prereqs": ["destroyer_1"], "cost": 14000, "hours": 8,
                  "desc": "رزمناوهای سبک، سنگین و ناوهای دفاع ساحلی."},
    "battleship_1": {"fa": "ناو جنگی", "en": "Battleships", "branch": "naval", "year": 1934, "prereqs": ["cruiser_1"], "cost": 22000, "hours": 12,
                     "desc": "ناوهای جنگی و رزم‌ناوها، ستون اصلی ناوگان."},
    "carrier_1": {"fa": "ناو هواپیمابر", "en": "Aircraft Carriers", "branch": "naval", "year": 1935, "prereqs": ["cruiser_1"], "cost": 26000, "hours": 14,
                  "desc": "پایگاه هوایی شناور در دریا."},
    "submarine_2": {"fa": "زیردریایی مدرن", "en": "Modern Submarines", "branch": "naval", "year": 1940, "prereqs": ["submarine_1"], "cost": 20000, "hours": 12,
                    "desc": "زیردریایی‌های اقیانوس‌پیما با برد و سرعت زیر آب بیشتر."},
    "battleship_2": {"fa": "ناو جنگی مدرن", "en": "Modern Battleships", "branch": "naval", "year": 1939, "prereqs": ["battleship_1"], "cost": 34000, "hours": 18,
                     "desc": "ناوهای جنگی سریع با توپ‌های ۱۵ اینچی به بالا؛ ناوهای جنگی ملی پیشرفته را باز می‌کند."},
    "carrier_2": {"fa": "ناو هواپیمابر مدرن", "en": "Modern Carriers", "branch": "naval", "year": 1941, "prereqs": ["carrier_1", "carrier_aviation"], "cost": 34000, "hours": 18,
                  "desc": "ناوهای هواپیمابر بزرگ با گروه هوایی کامل."},
    "carrier_aviation": {"fa": "هوانوردی ناو", "en": "Carrier Aviation", "branch": "naval", "year": 1936, "prereqs": ["carrier_1", "fighter_1"], "cost": 16000, "hours": 8,
                         "desc": "جنگنده‌ها و بمب‌افکن‌های مخصوص عرشهٔ ناو هواپیمابر."},
    # الکترونیک و موشک
    "electronics_1": {"fa": "مهندسی الکترونیک", "en": "Electronic Engineering", "branch": "electronics", "year": 1934, "prereqs": [], "cost": 10000, "hours": 8,
                      "desc": "پایهٔ همهٔ فناوری‌های رادار، محاسبه و هدایت."},
    "radar": {"fa": "رادار", "en": "Radar", "branch": "electronics", "year": 1937, "prereqs": ["electronics_1"], "cost": 20000, "hours": 12,
              "desc": "شناسایی هواپیما و ناو از فاصلهٔ دور؛ ایستگاه رادار را باز می‌کند."},
    "computing": {"fa": "ماشین‌های محاسبه", "en": "Computing Machines", "branch": "electronics", "year": 1940, "prereqs": ["electronics_1"], "cost": 28000, "hours": 14,
                  "desc": "رمزگشایی و محاسبات علمی سریع‌تر.", "bonus": "+۱ ظرفیت پژوهش هم‌زمان"},
    "rocketry": {"fa": "موشک‌سازی", "en": "Rocketry", "branch": "electronics", "year": 1939, "prereqs": ["electronics_1"], "cost": 26000, "hours": 14,
                 "desc": "موتورهای سوخت مایع و پژوهش موشکی."},
    "rocket_v2": {"fa": "موشک بالستیک", "en": "Ballistic Missiles", "branch": "electronics", "year": 1944, "prereqs": ["rocketry"], "cost": 60000, "hours": 24,
                  "desc": "موشک‌های دوربرد؛ تولید موشک V-2 را باز می‌کند."},
    # فناوری هسته‌ای
    "atomic_research": {"fa": "پژوهش اتمی", "en": "Atomic Research", "branch": "nuclear", "year": 1939, "prereqs": ["electronics_1"], "cost": 50000, "hours": 24,
                        "desc": "شکافت هسته‌ای و پژوهش روی اورانیوم.", "bonus": "ساخت معدن اورانیوم باز می‌شود"},
    "nuclear_reactor": {"fa": "راکتور هسته‌ای", "en": "Nuclear Reactor", "branch": "nuclear", "year": 1942, "prereqs": ["atomic_research"], "cost": 90000, "hours": 36,
                        "desc": "واکنش زنجیره‌ای کنترل‌شده و غنی‌سازی مواد شکافت‌پذیر."},
    "nuclear_bomb": {"fa": "بمب اتمی", "en": "Nuclear Bomb", "branch": "nuclear", "year": 1945, "prereqs": ["nuclear_reactor", "rocketry"], "cost": 200000, "hours": 48,
                     "desc": "قدرتمندترین سلاح جهان؛ تولید بمب اتمی را باز می‌کند."},
}

# Advanced, research-only equipment. Each item is exclusive to the countries in "countries":
# only those nations can build factories for it, after researching its technology.
def _adv(name, en, role, year, cat, price, attack, unit, wiki, tech, countries, recipe=None):
    item = {"name": name, "en": en, "role": role, "year": year, "category": cat, "price": price, "attack": attack,
            "unit_label": unit, "wiki": wiki, "tech": tech, "countries": countries}
    if recipe:
        item["recipe"] = recipe
    return item


_TANK = "هر دستگاه"
_PLANE = "هر فروند"
_SHIP = "هر فروند"
_BOMB = "هر بمب"
_NUKE_RECIPE = {"uranium": 60, "tungsten": 200, "chromium": 200, "copper": 400, "bauxite": 300}

TECH_ITEMS = {
    # آلمان
    "tech_stg44": _adv("تفنگ تهاجمی StG 44", "Sturmgewehr 44", "تفنگ تهاجمی", "۱۹۴۳", "land", 1400, 55, "هر محموله: ۱٬۰۰۰ قبضه", "StG 44", "inf_weapons_3", ["DE"],
                       {"iron": 90, "coal": 40, "copper": 20, "chromium": 5}),
    "tech_tiger": _adv("تانک سنگین تایگر ۱", "Tiger I", "تانک سنگین مدرن", "۱۹۴۲", "land", 9000, 110, _TANK, "Tiger I", "armor_modern", ["DE"],
                       {"iron": 600, "coal": 230, "rubber": 55, "chromium": 30, "tungsten": 10, "oil": 90}),
    "tech_de_panther": _adv("تانک متوسط پلنگ (پانتر)", "Panther Ausf. G", "تانک متوسط مدرن", "۱۹۴۳", "land", 8000, 95, _TANK, "Panther tank", "armor_modern", ["DE"]),
    "tech_jet": _adv("جنگندهٔ جت مسرشمیت Me 262", "Messerschmitt Me 262", "جنگندهٔ جت", "۱۹۴۴", "air", 12000, 120, _PLANE, "Messerschmitt Me 262", "jet_engine", ["DE"],
                     {"bauxite": 260, "copper": 80, "rubber": 40, "chromium": 20, "tungsten": 10, "oil": 140}),
    "tech_de_fw190": _adv("جنگندهٔ فوکه‌ولف Fw 190", "Focke-Wulf Fw 190", "جنگندهٔ مدرن", "۱۹۴۱", "air", 11500, 70, _PLANE, "Focke-Wulf Fw 190", "fighter_2", ["DE"]),
    "tech_de_v1": _adv("بمب پرنده V-1", "V-1 flying bomb", "موشک کروز", "۱۹۴۴", "special", 5000, 60, "هر فروند", "V-1 flying bomb", "rocketry", ["DE"]),
    "tech_v2": _adv("موشک بالستیک V-2", "V-2 rocket", "موشک بالستیک دوربرد", "۱۹۴۴", "special", 15000, 150, "هر فروند", "V-2 rocket", "rocket_v2", ["DE"],
                    {"iron": 300, "bauxite": 200, "copper": 90, "tungsten": 15, "oil": 200}),
    "tech_de_bismarck": _adv("ناو جنگی بیسمارک", "Bismarck-class battleship", "ناو جنگی مدرن", "۱۹۴۰", "sea", 100000, 520, _SHIP, "German battleship Bismarck", "battleship_2", ["DE"]),
    "tech_de_type21": _adv("زیردریایی تیپ XXI", "Type XXI U-boat", "زیردریایی مدرن", "۱۹۴۴", "sea", 28000, 120, _SHIP, "Type XXI submarine", "submarine_2", ["DE"]),
    "tech_de_nuke": _adv("بمب اتمی اورانفراین", "Uranverein device", "سلاح هسته‌ای", "۱۹۴۵", "special", 250000, 5000, _BOMB, "German nuclear weapons program", "nuclear_bomb", ["DE"], _NUKE_RECIPE),
    # شوروی
    "tech_katyusha": _adv("راکت‌انداز کاتیوشا", "BM-13 Katyusha", "راکت‌انداز چندلول", "۱۹۳۹", "land", 3000, 70, "هر آتشبار", "Katyusha rocket launcher", "rocket_artillery", ["SU"],
                          {"iron": 220, "coal": 90, "copper": 40, "rubber": 20, "oil": 30}),
    "tech_su_ppsh": _adv("مسلسل دستی PPSh-41", "PPSh-41", "مسلسل دستی پیشرفته", "۱۹۴۱", "land", 1100, 40, "هر محموله: ۱۰۰ قبضه", "PPSh-41", "inf_weapons_2", ["SU"]),
    "tech_su_t34": _adv("تانک متوسط T-34", "T-34", "تانک متوسط مدرن", "۱۹۴۰", "land", 7500, 85, _TANK, "T-34", "armor_medium", ["SU"]),
    "tech_su_kv1": _adv("تانک سنگین KV-1", "KV-1", "تانک سنگین", "۱۹۳۹", "land", 9000, 95, _TANK, "KV-1", "armor_heavy", ["SU"]),
    "tech_su_is2": _adv("تانک سنگین IS-2", "IS-2", "تانک سنگین مدرن", "۱۹۴۴", "land", 10000, 120, _TANK, "IS-2", "armor_modern", ["SU"]),
    "tech_su_il2": _adv("هواپیمای تهاجمی ایل-۲ استورموویک", "Ilyushin Il-2 Sturmovik", "هواپیمای پشتیبانی نزدیک", "۱۹۴۱", "air", 12000, 80, _PLANE, "Ilyushin Il-2", "bomber_2", ["SU"]),
    "tech_su_yak3": _adv("جنگندهٔ یاک-۳", "Yakovlev Yak-3", "جنگندهٔ مدرن", "۱۹۴۴", "air", 11000, 70, _PLANE, "Yakovlev Yak-3", "fighter_2", ["SU"]),
    "tech_su_soyuz": _adv("ناو جنگی سووتسکی سایوز", "Sovetsky Soyuz-class battleship", "ناو جنگی مدرن", "۱۹۴۱", "sea", 100000, 500, _SHIP, "Sovetsky Soyuz-class battleship", "battleship_2", ["SU"]),
    "tech_su_nuke": _adv("بمب اتمی RDS-1", "RDS-1", "سلاح هسته‌ای", "۱۹۴۹", "special", 250000, 5000, _BOMB, "RDS-1", "nuclear_bomb", ["SU"], _NUKE_RECIPE),
    # آمریکا
    "tech_us_sherman": _adv("تانک متوسط M4 شرمن", "M4 Sherman", "تانک متوسط مدرن", "۱۹۴۲", "land", 7500, 85, _TANK, "M4 Sherman", "armor_medium", ["US"]),
    "tech_us_pershing": _adv("تانک سنگین M26 پرشینگ", "M26 Pershing", "تانک سنگین مدرن", "۱۹۴۵", "land", 9500, 110, _TANK, "M26 Pershing", "armor_modern", ["US"]),
    "tech_us_bazooka": _adv("راکت‌انداز ضدتانک بازوکا", "M1 Bazooka", "سلاح ضدتانک", "۱۹۴۲", "land", 1200, 45, "هر محموله: ۱۰۰ قبضه", "Bazooka", "rocket_artillery", ["US"]),
    "tech_us_p51": _adv("جنگندهٔ P-51 ماستنگ", "North American P-51 Mustang", "جنگندهٔ مدرن", "۱۹۴۲", "air", 11500, 75, _PLANE, "North American P-51 Mustang", "fighter_2", ["US"]),
    "tech_us_p80": _adv("جنگندهٔ جت P-80 شوتینگ استار", "Lockheed P-80 Shooting Star", "جنگندهٔ جت", "۱۹۴۵", "air", 12500, 115, _PLANE, "Lockheed P-80 Shooting Star", "jet_engine", ["US"]),
    "tech_us_b29": _adv("بمب‌افکن راهبردی B-29", "Boeing B-29 Superfortress", "بمب‌افکن سنگین راهبردی", "۱۹۴۴", "air", 30000, 140, _PLANE, "Boeing B-29 Superfortress", "strat_bomber", ["US"]),
    "tech_us_iowa": _adv("ناو جنگی کلاس آیووا", "Iowa-class battleship", "ناو جنگی مدرن", "۱۹۴۳", "sea", 105000, 540, _SHIP, "Iowa-class battleship", "battleship_2", ["US"]),
    "tech_us_essex": _adv("ناو هواپیمابر کلاس اسکس", "Essex-class aircraft carrier", "ناو هواپیمابر مدرن", "۱۹۴۲", "sea", 100000, 380, _SHIP, "Essex-class aircraft carrier", "carrier_2", ["US"]),
    "tech_us_gato": _adv("زیردریایی کلاس گاتو", "Gato-class submarine", "زیردریایی مدرن", "۱۹۴۱", "sea", 26000, 110, _SHIP, "Gato-class submarine", "submarine_2", ["US"]),
    "tech_atomic_bomb": _adv("بمب اتمی فت‌من", "Fat Man", "سلاح هسته‌ای", "۱۹۴۵", "special", 250000, 5000, _BOMB, "Fat Man", "nuclear_bomb", ["US"], _NUKE_RECIPE),
    # بریتانیا
    "tech_radar": _adv("ایستگاه رادار چین هوم", "Chain Home radar station", "شناسایی و هشدار زودهنگام", "۱۹۳۷", "special", 6000, 10, "هر ایستگاه", "Chain Home", "radar", ["GB"],
                       {"iron": 200, "copper": 120, "bauxite": 40}),
    "tech_gb_spitfire": _adv("جنگندهٔ سوپرمارین اسپیت‌فایر", "Supermarine Spitfire", "جنگندهٔ مدرن", "۱۹۳۸", "air", 11500, 72, _PLANE, "Supermarine Spitfire", "fighter_2", ["GB"]),
    "tech_gb_mosquito": _adv("بمب‌افکن دهاویلند ماسکیتو", "de Havilland Mosquito", "بمب‌افکن سریع", "۱۹۴۱", "air", 13000, 75, _PLANE, "de Havilland Mosquito", "bomber_2", ["GB"]),
    "tech_gb_lancaster": _adv("بمب‌افکن سنگین آورو لنکستر", "Avro Lancaster", "بمب‌افکن سنگین چهارموتوره", "۱۹۴۲", "air", 26000, 120, _PLANE, "Avro Lancaster", "strat_bomber", ["GB"]),
    "tech_gb_meteor": _adv("جنگندهٔ جت گلاستر متئور", "Gloster Meteor", "جنگندهٔ جت", "۱۹۴۴", "air", 12500, 110, _PLANE, "Gloster Meteor", "jet_engine", ["GB"]),
    "tech_gb_churchill": _adv("تانک پیاده‌نظام چرچیل", "Churchill tank", "تانک سنگین پیاده‌نظام", "۱۹۴۱", "land", 9000, 90, _TANK, "Churchill tank", "armor_heavy", ["GB"]),
    "tech_gb_kgv": _adv("ناو جنگی کلاس کینگ جورج پنجم", "King George V-class battleship", "ناو جنگی مدرن", "۱۹۴۰", "sea", 100000, 500, _SHIP, "King George V-class battleship (1939)", "battleship_2", ["GB"]),
    "tech_gb_illustrious": _adv("ناو هواپیمابر کلاس ایلاستریس", "Illustrious-class aircraft carrier", "ناو هواپیمابر مدرن", "۱۹۴۰", "sea", 95000, 360, _SHIP, "Illustrious-class aircraft carrier", "carrier_2", ["GB"]),
    "tech_gb_nuke": _adv("بمب اتمی تیوب آلویز", "Tube Alloys device", "سلاح هسته‌ای", "۱۹۴۵", "special", 250000, 5000, _BOMB, "Tube Alloys", "nuclear_bomb", ["GB"], _NUKE_RECIPE),
    # ژاپن
    "tech_jp_zero": _adv("جنگندهٔ میتسوبیشی A6M زیرو", "Mitsubishi A6M Zero", "جنگندهٔ مدرن ناو هواپیمابر", "۱۹۴۰", "air", 11500, 72, _PLANE, "Mitsubishi A6M Zero", "fighter_2", ["JP"]),
    "tech_jp_g4m": _adv("بمب‌افکن میتسوبیشی G4M", "Mitsubishi G4M", "بمب‌افکن مدرن", "۱۹۴۱", "air", 14500, 70, _PLANE, "Mitsubishi G4M", "bomber_2", ["JP"]),
    "tech_jp_kikka": _adv("جنگندهٔ جت ناکاجیما کیکا", "Nakajima Kikka", "جنگندهٔ جت", "۱۹۴۵", "air", 12000, 100, _PLANE, "Nakajima Kikka", "jet_engine", ["JP"]),
    "tech_jp_chihe": _adv("تانک متوسط تیپ ۱ چی-هه", "Type 1 Chi-He", "تانک متوسط مدرن", "۱۹۴۲", "land", 7000, 65, _TANK, "Type 1 Chi-He", "armor_medium", ["JP"]),
    "tech_jp_yamato": _adv("ناو جنگی یاماتو", "Yamato-class battleship", "ابرناو جنگی", "۱۹۴۱", "sea", 120000, 620, _SHIP, "Japanese battleship Yamato", "battleship_2", ["JP"]),
    "tech_jp_shokaku": _adv("ناو هواپیمابر کلاس شوکاکو", "Shōkaku-class aircraft carrier", "ناو هواپیمابر مدرن", "۱۹۴۱", "sea", 95000, 370, _SHIP, "Shōkaku-class aircraft carrier", "carrier_2", ["JP"]),
    "tech_jp_i400": _adv("زیردریایی هواپیمابر I-400", "I-400-class submarine", "زیردریایی مدرن", "۱۹۴۴", "sea", 30000, 120, _SHIP, "I-400-class submarine", "submarine_2", ["JP"]),
    "tech_jp_nuke": _adv("بمب اتمی پروژهٔ نی-گو", "Ni-Go project device", "سلاح هسته‌ای", "۱۹۴۵", "special", 250000, 5000, _BOMB, "Japanese nuclear weapons program", "nuclear_bomb", ["JP"], _NUKE_RECIPE),
    # ایتالیا
    "tech_it_c202": _adv("جنگندهٔ ماکی C.202 فولگوره", "Macchi C.202 Folgore", "جنگندهٔ مدرن", "۱۹۴۱", "air", 11500, 68, _PLANE, "Macchi C.202", "fighter_2", ["IT"]),
    "tech_it_g55": _adv("جنگندهٔ فیات G.55 چنتائورو", "Fiat G.55 Centauro", "جنگندهٔ مدرن", "۱۹۴۳", "air", 11500, 72, _PLANE, "Fiat G.55", "fighter_2", ["IT"]),
    "tech_it_sm84": _adv("بمب‌افکن ساووئیا-مارکتی SM.84", "Savoia-Marchetti SM.84", "بمب‌افکن مدرن", "۱۹۴۱", "air", 14500, 65, _PLANE, "Savoia-Marchetti SM.84", "bomber_2", ["IT"]),
    "tech_it_p40": _adv("تانک سنگین P26/40", "Carro Armato P26/40", "تانک سنگین", "۱۹۴۳", "land", 8500, 85, _TANK, "Carro Armato P 40", "armor_heavy", ["IT"]),
    "tech_it_semovente": _adv("توپ خودکششی سموونته ۷۵/۱۸", "Semovente da 75/18", "توپ خودکششی", "۱۹۴۱", "land", 6500, 70, _TANK, "Semovente da 75/18", "armor_medium", ["IT"]),
    "tech_it_aquila": _adv("ناو هواپیمابر آکویلا", "Aquila", "ناو هواپیمابر مدرن", "۱۹۴۳", "sea", 90000, 340, _SHIP, "Italian aircraft carrier Aquila", "carrier_2", ["IT"]),
    # فرانسه
    "tech_fr_somua40": _adv("تانک متوسط سوموآ S40", "SOMUA S40", "تانک متوسط مدرن", "۱۹۴۰", "land", 7500, 75, _TANK, "SOMUA S35", "armor_medium", ["FR"]),
    "tech_fr_arl44": _adv("تانک سنگین ARL 44", "ARL 44", "تانک سنگین مدرن", "۱۹۴۴", "land", 9500, 105, _TANK, "ARL 44", "armor_modern", ["FR"]),
    "tech_fr_vg33": _adv("جنگندهٔ آرسنال VG 33", "Arsenal VG-33", "جنگندهٔ مدرن", "۱۹۴۰", "air", 11500, 70, _PLANE, "Arsenal VG-33", "fighter_2", ["FR"]),
    "tech_fr_amiot354": _adv("بمب‌افکن آمیو ۳۵۴", "Amiot 354", "بمب‌افکن مدرن", "۱۹۴۰", "air", 14500, 68, _PLANE, "Amiot 354", "bomber_2", ["FR"]),
    "tech_fr_richelieu": _adv("ناو جنگی ریشلیو", "Richelieu-class battleship", "ناو جنگی مدرن", "۱۹۴۰", "sea", 100000, 510, _SHIP, "French battleship Richelieu", "battleship_2", ["FR"]),
    "tech_fr_joffre": _adv("ناو هواپیمابر ژوفر", "Joffre-class aircraft carrier", "ناو هواپیمابر مدرن", "۱۹۴۱", "sea", 90000, 340, _SHIP, "Joffre-class aircraft carrier", "carrier_2", ["FR"]),
    "tech_fr_nuke": _adv("بمب اتمی پروژهٔ ژولیو-کوری", "Joliot-Curie device", "سلاح هسته‌ای", "۱۹۴۵", "special", 250000, 5000, _BOMB, "Frédéric Joliot-Curie", "nuclear_bomb", ["FR"], _NUKE_RECIPE),
    # کشورهای دیگر
    "tech_pl_jastrzab": _adv("جنگندهٔ PZL.50 یاسترزمب", "PZL.50 Jastrząb", "جنگندهٔ مدرن", "۱۹۳۹", "air", 11000, 62, _PLANE, "PZL.50 Jastrząb", "fighter_2", ["PL"]),
    "tech_pl_10tp": _adv("تانک سریع 10TP", "10TP", "تانک سریع مدرن", "۱۹۳۹", "land", 6500, 55, _TANK, "10TP", "armor_medium", ["PL"]),
    "tech_cz_st39": _adv("تانک متوسط ST vz. 39", "ST vz. 39", "تانک متوسط مدرن", "۱۹۳۹", "land", 7000, 65, _TANK, "ST vz. 39", "armor_medium", ["CZ"]),
    "tech_cz_b135": _adv("جنگندهٔ آویا B-135", "Avia B-135", "جنگندهٔ مدرن", "۱۹۳۹", "air", 11000, 62, _PLANE, "Avia B-135", "fighter_2", ["CZ"]),
    "tech_se_strv42": _adv("تانک متوسط Strv m/42", "Stridsvagn m/42", "تانک متوسط مدرن", "۱۹۴۲", "land", 7000, 65, _TANK, "Stridsvagn m/42", "armor_medium", ["SE"]),
    "tech_se_saab21": _adv("جنگندهٔ ساب ۲۱", "Saab 21", "جنگندهٔ مدرن", "۱۹۴۵", "air", 11500, 68, _PLANE, "Saab 21", "fighter_2", ["SE"]),
    "tech_fi_myrsky": _adv("جنگندهٔ وی‌ال میرسکی", "VL Myrsky", "جنگندهٔ مدرن", "۱۹۴۴", "air", 11000, 60, _PLANE, "VL Myrsky", "fighter_2", ["FI"]),
    "tech_hu_turan": _adv("تانک متوسط توران", "40M Turán", "تانک متوسط مدرن", "۱۹۴۱", "land", 7000, 60, _TANK, "40M Turán", "armor_medium", ["HU"]),
    "tech_hu_zrinyi": _adv("توپ خودکششی زرینی ۲", "Zrínyi II", "توپ خودکششی", "۱۹۴۳", "land", 6500, 70, _TANK, "Zrínyi II", "armor_heavy", ["HU"]),
    "tech_ro_iar81": _adv("جنگنده-بمب‌افکن IAR 81", "IAR 81", "جنگندهٔ مدرن", "۱۹۴۱", "air", 11000, 60, _PLANE, "IAR 80", "fighter_2", ["RO"]),
    "tech_ro_maresal": _adv("شکارچی تانک مارشال", "Mareșal tank destroyer", "تانک‌شکن", "۱۹۴۴", "land", 6500, 70, _TANK, "Mareșal tank destroyer", "armor_heavy", ["RO"]),
    "tech_ca_ram": _adv("تانک رزمناو رام", "Ram tank", "تانک متوسط مدرن", "۱۹۴۱", "land", 7000, 70, _TANK, "Ram tank", "armor_medium", ["CA"]),
    "tech_au_boomerang": _adv("جنگندهٔ CAC بومرنگ", "CAC Boomerang", "جنگندهٔ مدرن", "۱۹۴۲", "air", 11000, 58, _PLANE, "CAC Boomerang", "fighter_2", ["AU"]),
    "tech_au_sentinel": _adv("تانک رزمناو سنتینل", "Sentinel tank", "تانک متوسط مدرن", "۱۹۴۲", "land", 7000, 70, _TANK, "Sentinel tank", "armor_medium", ["AU"]),
    "tech_nl_g1": _adv("بمب‌افکن فوکر T.IX", "Fokker T.IX", "بمب‌افکن مدرن", "۱۹۳۹", "air", 14000, 60, _PLANE, "Fokker T.IX", "bomber_2", ["NL"]),
    "tech_br_cruiser": _adv("ناوشکن کلاس آکری", "Acre-class destroyer", "ناوشکن مدرن", "۱۹۴۰", "sea", 22000, 80, _SHIP, "Marcílio Dias-class destroyer", "destroyer_1", ["BR"]),
    "tech_ar_nahuel": _adv("تانک متوسط ناهوئل", "Nahuel DL 43", "تانک متوسط مدرن", "۱۹۴۳", "land", 7000, 60, _TANK, "Nahuel DL 43", "armor_medium", ["AR"]),
    "tech_es_verdeja": _adv("تانک سبک وردخا", "Verdeja", "تانک سبک مدرن", "۱۹۴۰", "land", 5000, 40, _TANK, "Verdeja", "armor_light", ["ES"]),
    "tech_cn_hanyang": _adv("مسلسل سبک تیپ ۲۶", "Type 26 LMG (ZB vz. 26 licence)", "مسلسل سبک پیشرفته", "۱۹۳۷", "land", 1000, 35, "هر محموله: ۱۰۰ قبضه", "ZB vz. 26", "inf_weapons_2", ["CN"]),
    "tech_tr_kocatepe": _adv("ناوشکن کلاس دمیرحصار", "Demirhisar-class destroyer", "ناوشکن مدرن", "۱۹۴۲", "sea", 22000, 80, _SHIP, "I-class destroyer", "destroyer_1", ["TR"]),
}


def tech_items_for(code):
    code = str(code or "").strip().upper()
    return {k: v for k, v in TECH_ITEMS.items() if code and code in (v.get("countries") or [])}


# Which tech a country's historical item needs, matched on its role/name (first match wins).
ITEM_TECH_RULES = {
    "land": [
        ("توپ ضدتانک", "artillery_1"), ("تفنگ ضدتانک", None), ("پدافند", "artillery_1"), ("کامیون", None),
        ("تانک سنگین", "armor_heavy"), ("تانک متوسط", "armor_medium"), ("تانک پیاده‌نظام", "armor_medium"),
        ("تانک سریع", "armor_light"), ("تانکت", "motorization"), ("تانک", "armor_light"), ("خودروی زرهی", "motorization"),
        ("توپخانه", "artillery_1"), ("هویتزر", "artillery_1"),
        ("تفنگ خودکار", "inf_weapons_2"), ("مسلسل سنگین", "inf_weapons_2"), ("مسلسل", "inf_weapons_1"),
    ],
    "air": [
        ("ناو هواپیمابر", "carrier_aviation"), ("اژدرافکن", "naval_bomber"), ("بمب‌افکن سنگین", "strat_bomber"),
        ("بمب‌افکن", "bomber_1"), ("جنگنده", "fighter_1"),
    ],
    "sea": [
        ("battlecruiser", "battleship_1"), ("ناو هواپیمابر", "carrier_1"), ("ناو جنگی", "battleship_1"),
        ("رزمناو", "cruiser_1"), ("رزم‌ناو", "battleship_1"), ("ناو دفاع ساحلی", "cruiser_1"),
        ("زیردریایی", "submarine_1"), ("ناوشکن", "destroyer_1"), ("اژدرافکن", "destroyer_1"),
    ],
}

# Economy buildings that need a technology.
BUILDING_TECH = {"mine_uranium": "atomic_research"}


def required_tech_for(item):
    if item.get("tech"):
        return item["tech"]
    if item.get("people"):
        return None
    text = " ".join(str(item.get(k) or "") for k in ("role", "name", "en"))
    for key, tech in ITEM_TECH_RULES.get(item.get("category"), []):
        if key in text:
            return tech
    return None


# ---- game year ----
def _today():
    return datetime.now(TEHRAN_TZ).date().toordinal()


def game_year(kget):
    try:
        base = int(kget("game_year_base", str(GAME_START_YEAR)) or GAME_START_YEAR)
    except (TypeError, ValueError):
        base = GAME_START_YEAR
    anchor = str(kget("game_year_anchor", "") or "").strip()
    if not anchor.isdigit():
        return max(GAME_START_YEAR, min(GAME_END_YEAR, base))
    elapsed = max(0, _today() - int(anchor))
    return max(GAME_START_YEAR, min(GAME_END_YEAR, base + elapsed // GAME_DAYS_PER_YEAR))


def year_info(kget):
    year = game_year(kget)
    anchor = str(kget("game_year_anchor", "") or "").strip()
    days_left = None
    if anchor.isdigit() and year < GAME_END_YEAR:
        elapsed = max(0, _today() - int(anchor))
        days_left = GAME_DAYS_PER_YEAR - (elapsed % GAME_DAYS_PER_YEAR)
    return {"year": year, "days_per_year": GAME_DAYS_PER_YEAR, "days_to_next_year": days_left, "running": anchor.isdigit()}


def start_game_clock(kget, kset, year=None):
    """Anchor the game calendar to today (used when the season goes live or an admin sets the year)."""
    if year is not None:
        kset("game_year_base", str(int(year)))
        kset("game_year_anchor", str(_today()))
    elif not str(kget("game_year_anchor", "") or "").strip().isdigit():
        kset("game_year_base", str(GAME_START_YEAR))
        kset("game_year_anchor", str(_today()))
    kset("game_year_rate", str(GAME_DAYS_PER_YEAR))


def sync_game_clock(kget, kset):
    """Rebase a running calendar when the year length changes (e.g. 7 -> 2 days),
    so the current in-game year is kept and only future years run at the new speed."""
    stored = str(kget("game_year_rate", "") or "").strip()
    old_rate = int(stored) if stored.isdigit() and int(stored) > 0 else 7
    anchor = str(kget("game_year_anchor", "") or "").strip()
    if anchor.isdigit() and old_rate != GAME_DAYS_PER_YEAR:
        try:
            base = int(kget("game_year_base", str(GAME_START_YEAR)) or GAME_START_YEAR)
        except (TypeError, ValueError):
            base = GAME_START_YEAR
        elapsed = max(0, _today() - int(anchor))
        current = max(GAME_START_YEAR, min(GAME_END_YEAR, base + elapsed // old_rate))
        kset("game_year_base", str(current))
        kset("game_year_anchor", str(_today()))
    if stored != str(GAME_DAYS_PER_YEAR):
        kset("game_year_rate", str(GAME_DAYS_PER_YEAR))


def reset_game_clock(kset):
    kset("game_year_base", str(GAME_START_YEAR))
    kset("game_year_anchor", "")


# ---- player research state ----
def research_state(player):
    state = player.get("research")
    if not isinstance(state, dict):
        state = {}
    if not isinstance(state.get("done"), list):
        state["done"] = []
    if not isinstance(state.get("active"), list):
        state["active"] = []
    player["research"] = state
    return state


def researched(player, tech_id):
    if not tech_id:
        return True
    state = (player or {}).get("research")
    return isinstance(state, dict) and tech_id in (state.get("done") or [])


def research_slots(player):
    slots = BASE_RESEARCH_SLOTS
    slots += focus_research_slots(player)
    if researched(player, "computing"):
        slots += 1
    return slots


def advance_research(player):
    if not player or not player.get("c"):
        return False
    state = research_state(player)
    now = int(time.time())
    changed = False
    still = []
    for entry in state["active"]:
        tid = str((entry or {}).get("id") or "")
        if tid not in TECHS:
            changed = True
            continue
        if int((entry or {}).get("finish_at") or 0) <= now:
            if tid not in state["done"]:
                state["done"].append(tid)
            state["last_completed"] = tid
            changed = True
        else:
            still.append(entry)
    state["active"] = still
    return changed


def research_action(player, action, body, current_year, money_get, money_set):
    advance_research(player)
    state = research_state(player)
    tech_id = str(body.get("tech_id") or "").strip()
    tech = TECHS.get(tech_id)
    if not tech:
        return "فناوری انتخاب‌شده معتبر نیست."
    active_ids = [e.get("id") for e in state["active"]]
    if action == "research_cancel":
        if tech_id not in active_ids:
            return "این فناوری در حال پژوهش نیست."
        state["active"] = [e for e in state["active"] if e.get("id") != tech_id]
        money_set(money_get() + int(tech["cost"]) // 2)
        return None
    if tech_id in state["done"]:
        return "این فناوری قبلاً پژوهش شده است."
    if tech_id in active_ids:
        return "این فناوری هم‌اکنون در حال پژوهش است."
    if current_year < tech["year"]:
        return "این فناوری زودتر از سال " + str(tech["year"]) + " قابل پژوهش نیست."
    missing = [TECHS[p]["fa"] for p in tech["prereqs"] if p not in state["done"]]
    if missing:
        return "ابتدا پیش‌نیاز را پژوهش کنید: " + "، ".join(missing)
    if len(state["active"]) >= research_slots(player):
        return "همهٔ ظرفیت‌های پژوهشی مشغول‌اند؛ صبر کنید یکی تمام شود."
    if money_get() < int(tech["cost"]):
        return "موجودی خزانه برای آغاز این پژوهش کافی نیست."
    money_set(money_get() - int(tech["cost"]))
    now = int(time.time())
    seconds = int(int(tech["hours"]) * 3600 * (100 - focus_research_bonus(player, tech["branch"])) / 100)
    state["active"].append({"id": tech_id, "started_at": now, "finish_at": now + seconds})
    return None


def tech_tree_payload(code=None):
    own = tech_items_for(code)
    techs = []
    for tid, t in TECHS.items():
        unlocks = [item["name"] for item in own.values() if item.get("tech") == tid]
        techs.append({"id": tid, **{k: v for k, v in t.items()}, "unlock_items": unlocks})
    return {"branches": TECH_BRANCHES, "techs": techs, "base_slots": BASE_RESEARCH_SLOTS}
