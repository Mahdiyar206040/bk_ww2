"""Research & technology tree (HOI4-style) for Burnt Kingdoms WW2.

Every technology belongs to a branch, needs its prerequisites, costs money and
real hours to research, and cannot be started before its historical year.
Some military equipment (and the advanced, tech-only items below) cannot be
produced until the technology that unlocks it has been researched.
"""
import os
import time
from datetime import datetime, timedelta, timezone

GAME_START_YEAR = 1934
GAME_END_YEAR = 1950
try:
    GAME_DAYS_PER_YEAR = max(1, int(os.getenv("GAME_DAYS_PER_YEAR", "7")))
except ValueError:
    GAME_DAYS_PER_YEAR = 7
BASE_RESEARCH_SLOTS = 2

TEHRAN_TZ = timezone(timedelta(hours=3, minutes=30))

TECH_BRANCHES = [
    {"id": "infantry", "fa": "پیاده‌نظام", "icon": "🪖", "desc": "سلاح‌های سبک، مسلسل و تجهیزات سرباز"},
    {"id": "artillery", "fa": "توپخانه", "icon": "💥", "desc": "توپخانهٔ صحرایی و راکت‌انداز"},
    {"id": "armor", "fa": "زرهی", "icon": "🛡️", "desc": "موتوریزه‌سازی، تانک سبک تا سنگین"},
    {"id": "air", "fa": "نیروی هوایی", "icon": "✈️", "desc": "جنگنده، بمب‌افکن و موتور جت"},
    {"id": "naval", "fa": "نیروی دریایی", "icon": "⚓", "desc": "ناوشکن، رزمناو، ناو جنگی و هواپیمابر"},
    {"id": "electronics", "fa": "الکترونیک و موشک", "icon": "📡", "desc": "رادار، محاسبه و موشک‌سازی"},
    {"id": "nuclear", "fa": "فناوری هسته‌ای", "icon": "☢️", "desc": "پژوهش اتمی، راکتور و بمب اتمی"},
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

# Items that exist only through research; offered to every country.
TECH_ITEMS = {
    "tech_stg44": {"name": "تفنگ تهاجمی StG 44", "en": "Sturmgewehr 44", "role": "تفنگ تهاجمی", "year": "۱۹۴۳", "category": "land",
                   "price": 1400, "attack": 55, "unit_label": "هر محموله: ۱٬۰۰۰ قبضه", "wiki": "StG 44", "tech": "inf_weapons_3",
                   "recipe": {"iron": 90, "coal": 40, "copper": 20, "chromium": 5}},
    "tech_katyusha": {"name": "راکت‌انداز کاتیوشا", "en": "BM-13 Katyusha", "role": "راکت‌انداز چندلول", "year": "۱۹۳۹", "category": "land",
                      "price": 3000, "attack": 70, "unit_label": "هر آتشبار", "wiki": "Katyusha rocket launcher", "tech": "rocket_artillery",
                      "recipe": {"iron": 220, "coal": 90, "copper": 40, "rubber": 20, "oil": 30}},
    "tech_tiger": {"name": "تانک سنگین کلاس تایگر", "en": "Tiger I class heavy tank", "role": "تانک سنگین مدرن", "year": "۱۹۴۲", "category": "land",
                   "price": 9000, "attack": 110, "unit_label": "هر دستگاه", "wiki": "Tiger I", "tech": "armor_modern",
                   "recipe": {"iron": 600, "coal": 230, "rubber": 55, "chromium": 30, "tungsten": 10, "oil": 90}},
    "tech_jet": {"name": "جنگندهٔ جت", "en": "Messerschmitt Me 262 class jet", "role": "جنگندهٔ جت", "year": "۱۹۴۴", "category": "air",
                 "price": 12000, "attack": 120, "unit_label": "هر فروند", "wiki": "Messerschmitt Me 262", "tech": "jet_engine",
                 "recipe": {"bauxite": 260, "copper": 80, "rubber": 40, "chromium": 20, "tungsten": 10, "oil": 140}},
    "tech_radar": {"name": "ایستگاه رادار", "en": "Chain Home radar station", "role": "شناسایی و هشدار زودهنگام", "year": "۱۹۳۷", "category": "special",
                   "price": 6000, "attack": 10, "unit_label": "هر ایستگاه", "wiki": "Chain Home", "tech": "radar",
                   "recipe": {"iron": 200, "copper": 120, "bauxite": 40}},
    "tech_v2": {"name": "موشک بالستیک V-2", "en": "V-2 rocket", "role": "موشک بالستیک دوربرد", "year": "۱۹۴۴", "category": "special",
                "price": 15000, "attack": 150, "unit_label": "هر فروند", "wiki": "V-2 rocket", "tech": "rocket_v2",
                "recipe": {"iron": 300, "bauxite": 200, "copper": 90, "tungsten": 15, "oil": 200}},
    "tech_atomic_bomb": {"name": "بمب اتمی", "en": "Atomic bomb (Fat Man class)", "role": "سلاح هسته‌ای", "year": "۱۹۴۵", "category": "special",
                         "price": 250000, "attack": 5000, "unit_label": "هر بمب", "wiki": "Fat Man", "tech": "nuclear_bomb",
                         "recipe": {"uranium": 60, "tungsten": 200, "chromium": 200, "copper": 400, "bauxite": 300}},
}

# Which tech a country's historical item needs, matched on its role/name (first match wins).
ITEM_TECH_RULES = {
    "land": [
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
    focus = (player or {}).get("national_focus") or {}
    if isinstance(focus, dict) and "research" in (focus.get("completed") or []):
        slots += 1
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
    state["active"].append({"id": tech_id, "started_at": now, "finish_at": now + int(tech["hours"]) * 3600})
    return None


def tech_tree_payload():
    techs = []
    for tid, t in TECHS.items():
        unlocks = [item["name"] for item in TECH_ITEMS.values() if item.get("tech") == tid]
        techs.append({"id": tid, **{k: v for k, v in t.items()}, "unlock_items": unlocks})
    return {"branches": TECH_BRANCHES, "techs": techs, "base_slots": BASE_RESEARCH_SLOTS}
