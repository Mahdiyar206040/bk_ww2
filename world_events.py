"""Persistent world events and national achievements for Burnt Kingdoms WW2.

Every event has a calendar year. Registration opens two game years before it
and closes when the event year ends; the result is then resolved once, stored
globally and paid to the placed countries:

* Nobel prizes (5 fields, every year): one laureate per field.
* Olympic Games (every 4 years from 1936): a medal table over many sports.
* FIFA World Cup (every 4 years from 1938): a knockout bracket, match by match.
* World Expo (every 5 years from 1937): podium of industrial nations.
* Winter Olympics (every 4 years from 1936): a winter medal table.
* International Grand Prix (every year): motor racing podium.
* International Air Race (every 2 years from 1934): aviation podium.
* Chess Olympiad (every 2 years from 1935): national teams ranked.
* Venice Film Festival (every year): culture podium.
* World Science Congress (every 3 years from 1935): research podium.
* International Conference (every year): historical agenda; each delegation backs a
  position, the position with the most diplomatic weight becomes the resolution and
  its backers share the rewards.

Scores come from the country's real state (manpower, satisfaction, sports and
leisure buildings, research, industry, prestige) plus the delegation budget the
player chose, with a measured amount of luck. Luck uses a seeded random source,
so a resolved event always shows the same result.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time


NOBEL_CATEGORIES = [
    ("physics", "فیزیک", "پژوهش‌های فیزیک و دستاوردهای علمی", "science"),
    ("chemistry", "شیمی", "پیشرفت در شیمی، مواد و صنایع", "science"),
    ("medicine", "پزشکی", "پژوهش‌های پزشکی و سلامت عمومی", "science"),
    ("literature", "ادبیات", "فرهنگ، آموزش و دستاوردهای ادبی", "culture"),
    ("peace", "صلح", "ثبات اجتماعی و اعتبار بین‌المللی", "peace"),
]

# Delegation budget chosen at registration: fee multiplier and score bonus.
TIERS = {
    "basic": {"fa": "هیئت پایه", "fee_mult": 1.0, "bonus": 0.00},
    "standard": {"fa": "هیئت کامل", "fee_mult": 2.5, "bonus": 0.12},
    "elite": {"fa": "هیئت ویژه", "fee_mult": 5.0, "bonus": 0.25},
}

OLYMPIC_SPORTS = [
    "دوومیدانی", "شنا", "کشتی", "بوکس", "وزنه‌برداری", "ژیمناستیک",
    "دوچرخه‌سواری", "شمشیربازی", "تیراندازی", "قایقرانی", "سوارکاری", "فوتبال",
]

WINTER_SPORTS = [
    "اسکی آلپاین", "اسکی صحرانوردی", "پرش با اسکی", "اسکیت سرعت",
    "اسکیت نمایشی", "هاکی روی یخ", "بابسلد", "ترکیبی نوردیک",
]

# Extra recurring events: (type, first year, cycle, title, category, description, fee, family).
EXTRA_EVENTS = [
    ("winter", 1936, 4, "بازی‌های المپیک زمستانی", f"{len(WINTER_SPORTS)} رشته · جدول مدال",
     "رقابت در رشته‌های برفی و یخی. نیروی انسانی، ورزشگاه، تفریحات و رضایت عمومی شانس مدال را تعیین می‌کنند.", 35000, "sports"),
    ("grandprix", 1934, 1, "گرندپری بین‌المللی اتومبیلرانی", "صنعت خودرو · سکوی قهرمانی",
     "تیم ملی با خودروی ساخت داخل رقابت می‌کند. کارخانه‌ها، فناوری‌ها و درآمد صنعتی سرعت خودرو را تعیین می‌کنند.", 30000, "industry"),
    ("airrace", 1934, 2, "مسابقهٔ هوایی بین‌المللی", "هوانوردی · سکوی قهرمانی",
     "پرواز رکوردشکن میان قاره‌ها. فناوری، کارخانه‌های نظامی و معادن کشور برتری هوانوردی را می‌سازند.", 45000, "industry"),
    ("chess", 1935, 2, "المپیاد شطرنج", "ذهن و علم · رده‌بندی تیمی",
     "تیم ملی شطرنج در برابر استادان جهان. فناوری‌ها، رضایت عمومی و اعتبار ملی قدرت تیم را تعیین می‌کنند.", 15000, "science"),
    ("cinema", 1934, 1, "جشنوارهٔ فیلم ونیز", "فرهنگ و هنر · شیر طلایی",
     "سینمای ملی برای شیر طلایی رقابت می‌کند. تفریحات، رضایت عمومی و اعتبار کشور، فیلم‌های بهتری می‌سازند.", 20000, "culture"),
    ("congress", 1935, 3, "کنگرهٔ جهانی علوم", "علم و فناوری · رده‌بندی",
     "دانشمندان کشور دستاوردهای خود را عرضه می‌کنند. تعداد فناوری‌های تکمیل‌شده عامل اصلی موفقیت است.", 30000, "science"),
]

# Rewards per placement: money, satisfaction, political power, prestige.
REWARDS = {
    "nobel": [{"money": 150000, "satisfaction": 3, "power": 30, "prestige": 10}],
    "expo": [
        {"money": 300000, "satisfaction": 3, "power": 35, "prestige": 12},
        {"money": 150000, "satisfaction": 2, "power": 20, "prestige": 7},
        {"money": 75000, "satisfaction": 1, "power": 10, "prestige": 4},
    ],
    "worldcup": [
        {"money": 500000, "satisfaction": 8, "power": 40, "prestige": 15},
        {"money": 250000, "satisfaction": 4, "power": 20, "prestige": 8},
        {"money": 100000, "satisfaction": 2, "power": 10, "prestige": 4},
        {"money": 100000, "satisfaction": 2, "power": 10, "prestige": 4},
    ],
}
REWARDS.update({
    "grandprix": [
        {"money": 120000, "satisfaction": 2, "power": 15, "prestige": 6},
        {"money": 60000, "satisfaction": 1, "power": 8, "prestige": 3},
        {"money": 30000, "satisfaction": 1, "power": 4, "prestige": 2},
    ],
    "airrace": [
        {"money": 200000, "satisfaction": 3, "power": 25, "prestige": 9},
        {"money": 100000, "satisfaction": 2, "power": 12, "prestige": 5},
        {"money": 50000, "satisfaction": 1, "power": 6, "prestige": 2},
    ],
    "chess": [
        {"money": 70000, "satisfaction": 2, "power": 12, "prestige": 6},
        {"money": 35000, "satisfaction": 1, "power": 6, "prestige": 3},
        {"money": 15000, "satisfaction": 0, "power": 3, "prestige": 1},
    ],
    "cinema": [
        {"money": 90000, "satisfaction": 4, "power": 12, "prestige": 6},
        {"money": 45000, "satisfaction": 2, "power": 6, "prestige": 3},
        {"money": 20000, "satisfaction": 1, "power": 3, "prestige": 1},
    ],
    "congress": [
        {"money": 180000, "satisfaction": 2, "power": 25, "prestige": 9},
        {"money": 90000, "satisfaction": 1, "power": 12, "prestige": 5},
        {"money": 45000, "satisfaction": 1, "power": 6, "prestige": 2},
    ],
})
# Olympic rewards are paid per medal; the top of the medal table gets a bonus.
OLYMPIC_MEDAL_REWARD = {
    "gold": {"money": 60000, "power": 4, "prestige": 2},
    "silver": {"money": 30000, "power": 2, "prestige": 1},
    "bronze": {"money": 15000, "power": 1, "prestige": 0},
}
OLYMPIC_TABLE_BONUS = [
    {"money": 200000, "satisfaction": 6, "power": 20, "prestige": 8},
    {"money": 100000, "satisfaction": 3, "power": 10, "prestige": 4},
    {"money": 50000, "satisfaction": 2, "power": 5, "prestige": 2},
]
WINTER_MEDAL_REWARD = {
    "gold": {"money": 45000, "power": 3, "prestige": 2},
    "silver": {"money": 22000, "power": 2, "prestige": 1},
    "bronze": {"money": 11000, "power": 1, "prestige": 0},
}
WINTER_TABLE_BONUS = [
    {"money": 150000, "satisfaction": 5, "power": 15, "prestige": 6},
    {"money": 75000, "satisfaction": 3, "power": 8, "prestige": 3},
    {"money": 35000, "satisfaction": 1, "power": 4, "prestige": 1},
]
MEDAL_EVENTS = {
    "olympics": (OLYMPIC_SPORTS, OLYMPIC_MEDAL_REWARD, OLYMPIC_TABLE_BONUS),
    "winter": (WINTER_SPORTS, WINTER_MEDAL_REWARD, WINTER_TABLE_BONUS),
}

# International conference: one historical agenda per year. Each delegation backs one
# position; diplomatic weight decides which resolution is adopted.
STANCE_BONUS = {
    "peace": {"fa": "+۲ رضایت و +۲ اعتبار برای حامیان", "reward": {"satisfaction": 2, "prestige": 2}},
    "power": {"fa": "+۱۰ قدرت سیاسی برای حامیان", "reward": {"power": 10}},
    "trade": {"fa": "+۶۰٬۰۰۰ دلار برای حامیان", "reward": {"money": 60000}},
    "order": {"fa": "+۴ اعتبار برای حامیان", "reward": {"prestige": 4}},
}
CONFERENCES = [
    (1934, "کنفرانس خلع سلاح ژنو", "جامعهٔ ملل برای محدودکردن تسلیحات جهان گرد هم آمده است.",
     [("disarm", "خلع سلاح همگانی", "peace"), ("parity", "توازن تسلیحاتی", "order"), ("rearm", "حق تسلیح ملی", "power")]),
    (1935, "کنفرانس استرزا", "قدرت‌ها دربارهٔ پاسخ به نقض معاهدهٔ ورسای تصمیم می‌گیرند.",
     [("treaties", "پایبندی به معاهدات", "order"), ("talks", "مذاکره با تجدیدنظرطلبان", "peace"), ("free_hand", "دست باز برای قدرت‌ها", "power")]),
    (1936, "کنفرانس مونترو", "آیندهٔ تنگه‌های بسفر و داردانل و کشتیرانی جنگی.",
     [("coastal", "کنترل کشور ساحلی", "power"), ("free_passage", "آزادی کشتیرانی", "trade"), ("league", "نظارت بین‌المللی", "order")]),
    (1937, "کنفرانس نیون", "مقابله با حملهٔ زیردریایی‌های ناشناس به کشتی‌های تجاری در مدیترانه.",
     [("patrol", "گشت مشترک دریایی", "order"), ("sanction", "تحریم کشور متجاوز", "peace"), ("non_intervention", "عدم مداخله", "trade")]),
    (1938, "کنفرانس اویان", "سرنوشت پناهندگانی که از آزار سیاسی و نژادی می‌گریزند.",
     [("asylum", "پذیرش گستردهٔ پناهندگان", "peace"), ("quota", "سهمیهٔ محدود", "order"), ("closed", "مرزهای بسته", "power")]),
    (1939, "کنفرانس اقتصادی جهانی", "پس از رکود بزرگ، تجارت جهانی و پول ملی بازتعریف می‌شود.",
     [("free_trade", "تجارت آزاد", "trade"), ("gold", "بازگشت به استاندارد طلا", "order"), ("tariffs", "حمایت گمرکی", "power")]),
    (1940, "کنفرانس هاوانا", "کشورهای قارهٔ آمریکا دربارهٔ مستعمرات اروپایی در نیم‌کرهٔ غربی تصمیم می‌گیرند.",
     [("trusteeship", "قیمومیت مشترک", "order"), ("neutral", "بی‌طرفی قاره‌ای", "peace"), ("seize", "تصرف پایگاه‌ها", "power")]),
    (1941, "کنفرانس منشور آتلانتیک", "اصول نظم جهانی پس از جنگ نوشته می‌شود.",
     [("self_rule", "حق تعیین سرنوشت ملت‌ها", "peace"), ("open_seas", "آزادی دریاها و تجارت", "trade"), ("spheres", "حوزه‌های نفوذ قدرت‌ها", "power")]),
    (1943, "کنفرانس تهران", "سران قدرت‌های بزرگ دربارهٔ جبهه‌های جنگ و آیندهٔ اروپا گفتگو می‌کنند.",
     [("second_front", "گشایش جبههٔ دوم", "power"), ("aid", "کمک به کشورهای میزبان", "trade"), ("guarantees", "تضمین استقلال کشورها", "peace")]),
    (1944, "کنفرانس برتون وودز", "نظام پولی جهان و بانک بازسازی پایه‌گذاری می‌شود.",
     [("imf", "صندوق پول مشترک", "trade"), ("bank", "بانک بازسازی جهانی", "order"), ("sovereign", "استقلال پولی کشورها", "power")]),
    (1945, "کنفرانس سانفرانسیسکو", "منشور سازمان ملل متحد و شورای امنیت نوشته می‌شود.",
     [("veto", "حق وتوی قدرت‌های بزرگ", "power"), ("equal", "برابری رأی همهٔ کشورها", "peace"), ("charter", "منشور حقوقی قوی", "order")]),
]
CONFERENCE_REWARDS = [
    {"money": 120000, "satisfaction": 2, "power": 25, "prestige": 10},
    {"money": 70000, "satisfaction": 1, "power": 15, "prestige": 6},
    {"money": 40000, "satisfaction": 1, "power": 8, "prestige": 4},
    {"money": 20000, "satisfaction": 0, "power": 5, "prestige": 2},
]
CONFERENCE_LOSER_REWARD = {"prestige": 1}
REWARDS["conference"] = CONFERENCE_REWARDS


def conference_for(year):
    year = max(1934, _int(year, 1934))
    exact = next((c for c in CONFERENCES if c[0] == year), None)
    if exact:
        return exact
    later = [c for c in CONFERENCES if c[0] <= year]
    base = CONFERENCES[(year - 1934) % len(CONFERENCES)] if year > CONFERENCES[-1][0] else (later[-1] if later else CONFERENCES[0])
    return (year, base[1], base[2], base[3])

PLACE_FA = {1: "رتبه نخست", 2: "رتبه دوم", 3: "رتبه سوم", 4: "نیمه‌نهایی"}
STAGE_FA = {2: "فینال", 4: "نیمه‌نهایی", 8: "یک‌چهارم نهایی", 16: "یک‌هشتم نهایی", 32: "دور نخست", 64: "دور مقدماتی"}


def _int(value, default=0):
    try:
        if isinstance(value, bool):
            return default
        return int(float(value))
    except (TypeError, ValueError, OverflowError):
        return default


def _load(kget, kset=None):
    raw = kget("world_events_state", "{}")
    try:
        data = json.loads(raw or "{}")
        if not isinstance(data, dict):
            data = {}
    except (TypeError, ValueError):
        data = {}
    season_number = str(kget("season_number", "1") or "1")
    if data.get("_season") != season_number:
        data = {"_season": season_number}
        if kset is not None:
            _save(data, kset)
    return data


def _save(state, kset):
    kset("world_events_state", json.dumps(state, ensure_ascii=False, separators=(",", ":")))


def _next_cycle(base, step, year):
    year = max(1934, _int(year, 1934))
    if year <= base:
        return base
    return base + ((year - base + step - 1) // step) * step


def reward_table(kind):
    if kind in MEDAL_EVENTS:
        _, per_medal, table = MEDAL_EVENTS[kind]
        return {"per_medal": per_medal, "table": table}
    return REWARDS.get(kind, [])


def event_definitions(year):
    year = max(1934, _int(year, 1934))
    events = []
    for key, label, description, family in NOBEL_CATEGORIES:
        events.append({
            "id": f"nobel-{key}-{year}", "type": "nobel", "category": key,
            "category_fa": label, "title": f"جایزه نوبل {label}",
            "description": description + ". فقط یک کشور برندهٔ جایزه می‌شود.",
            "year": year, "fee": 20000, "family": family,
        })
    olympic_year = _next_cycle(1936, 4, year)
    cup_year = _next_cycle(1938, 4, year)
    expo_year = _next_cycle(1937, 5, year)
    events.extend([
        {
            "id": f"olympics-{olympic_year}", "type": "olympics",
            "title": "بازی‌های المپیک", "category_fa": f"{len(OLYMPIC_SPORTS)} رشته · جدول مدال",
            "description": "کاروان ملی در همهٔ رشته‌ها رقابت می‌کند. نیروی انسانی، رضایت عمومی، ورزشگاه و تفریحات و بودجهٔ کاروان، شانس مدال را تعیین می‌کنند.",
            "year": olympic_year, "fee": 50000, "family": "sports",
        },
        {
            "id": f"worldcup-{cup_year}", "type": "worldcup",
            "title": "جام جهانی فوتبال", "category_fa": "مسابقات حذفی",
            "description": "تیم‌ها در جدول حذفی بازی‌به‌بازی رقابت می‌کنند. ورزشگاه، رضایت عمومی و جمعیت تیم قوی‌تری می‌سازند، اما شگفتی هم ممکن است.",
            "year": cup_year, "fee": 60000, "family": "sports",
        },
        {
            "id": f"expo-{expo_year}", "type": "expo",
            "title": "نمایشگاه جهانی", "category_fa": "صنعت و فناوری",
            "description": "معرفی توان صنعتی کشور. معادن، کارخانه‌ها، فناوری‌ها و درآمد روزانه سه کشور برتر را تعیین می‌کند.",
            "year": expo_year, "fee": 40000, "family": "industry",
        },
    ])
    conf_year, conf_title, conf_desc, stances = conference_for(year)
    events.append({
        "id": f"conference-{year}", "type": "conference", "title": conf_title, "category_fa": "دیپلماسی · قطعنامه",
        "description": conf_desc + " هر هیئت از یک موضع حمایت می‌کند؛ موضعی که بیشترین وزن دیپلماتیک را داشته باشد قطعنامهٔ نهایی می‌شود و حامیانش پاداش می‌گیرند.",
        "year": year, "fee": 25000, "family": "peace",
        "stances": [{"id": sid, "fa": sfa, "bonus": bonus, "bonus_fa": STANCE_BONUS[bonus]["fa"]} for sid, sfa, bonus in stances],
    })
    for kind, base, step, title, category, description, fee, family in EXTRA_EVENTS:
        event_year = _next_cycle(base, step, year)
        events.append({
            "id": f"{kind}-{event_year}", "type": kind, "title": title, "category_fa": category,
            "description": description, "year": event_year, "fee": fee, "family": family,
        })
    for event in events:
        event["medal_table"] = event["type"] in MEDAL_EVENTS
        event["rewards"] = reward_table(event["type"])
        event["tiers"] = [
            {"key": key, "fa": tier["fa"], "fee": int(event["fee"] * tier["fee_mult"]), "bonus_percent": int(tier["bonus"] * 100)}
            for key, tier in TIERS.items()
        ]
        first = event["rewards"][0] if isinstance(event["rewards"], list) and event["rewards"] else event["rewards"]["table"][0]
        event["reward"] = first["money"]
    return events


def _metrics(player):
    player = player if isinstance(player, dict) else {}
    research = player.get("research") if isinstance(player.get("research"), dict) else {}
    done = research.get("done") or research.get("completed") or []
    research_count = len(set(str(x) for x in done)) if isinstance(done, list) else _int(done)
    buildings = player.get("buildings") if isinstance(player.get("buildings"), dict) else {}
    count = lambda *keys: sum(max(0, _int(buildings.get(k))) for k in keys)
    factories = player.get("military_factories") if isinstance(player.get("military_factories"), dict) else {}
    return {
        "research": research_count,
        "buildings": sum(max(0, _int(v)) for v in buildings.values()),
        "mines": sum(max(0, _int(v)) for k, v in buildings.items() if str(k).startswith(("mine_", "oil_"))),
        "factories": sum(max(0, _int(v)) for v in factories.values()),
        "stadium": count("stadium"), "leisure": count("fun", "mall", "park"),
        "satisfaction": max(0, min(100, _int(player.get("satisfaction"), 50))),
        "prestige": max(0, _int(player.get("prestige"))),
        "people": max(0, _int(player.get("manpower"))) + max(0, _int(player.get("infantry"))),
        "income": max(0, _int(player.get("income_base"))),
    }


def _eligibility(event, player):
    m = _metrics(player)
    kind, category = event.get("type"), event.get("category")
    if kind == "nobel" and category in {"physics", "chemistry", "medicine"}:
        if m["research"] < 1:
            return False, "برای نامزدی علمی، دست‌کم یک فناوری را تکمیل کنید."
    elif kind == "nobel" and category in {"literature", "peace"}:
        if m["satisfaction"] < 55:
            return False, "رضایت عمومی کشور باید دست‌کم ۵۵ از ۱۰۰ باشد."
    elif kind == "olympics" and m["satisfaction"] < 45:
        return False, "برای اعزام کاروان، رضایت عمومی باید دست‌کم ۴۵ باشد."
    elif kind == "worldcup" and m["satisfaction"] < 40:
        return False, "برای ثبت‌نام تیم ملی، رضایت عمومی باید دست‌کم ۴۰ باشد."
    elif kind == "winter" and m["satisfaction"] < 45:
        return False, "برای اعزام کاروان زمستانی، رضایت عمومی باید دست‌کم ۴۵ باشد."
    elif kind in {"grandprix", "airrace"} and m["factories"] < 1 and m["research"] < 1:
        return False, "برای ساخت خودرو یا هواپیمای مسابقه، دست‌کم یک کارخانه نظامی یا فناوری لازم است."
    elif kind == "congress" and m["research"] < 2:
        return False, "برای حضور در کنگره، دست‌کم دو فناوری را تکمیل کنید."
    elif kind == "cinema" and m["satisfaction"] < 40:
        return False, "برای تولید فیلم جشنواره‌ای، رضایت عمومی باید دست‌کم ۴۰ باشد."
    elif kind == "conference" and m["satisfaction"] < 30:
        return False, "کشوری با رضایت عمومی زیر ۳۰ هیئت معتبری به کنفرانس نمی‌فرستد."
    elif kind == "expo" and m["mines"] < 1 and m["factories"] < 1 and m["research"] < 1:
        return False, "برای حضور در نمایشگاه، دست‌کم یک معدن، کارخانه یا فناوری لازم است."
    return True, "شرایط اولیه ثبت‌نام فراهم است."


def strength(event, player, tier="basic"):
    """Base strength of a country in an event, before luck."""
    m = _metrics(player)
    kind, category = event.get("type"), event.get("category")
    people = math.sqrt(m["people"] / 1000.0)
    if kind == "nobel" and category in {"physics", "chemistry", "medicine"}:
        base = 10 + m["research"] * 9 + m["satisfaction"] * 0.15 + m["prestige"] * 0.3
    elif kind == "nobel" and category == "literature":
        base = 10 + m["satisfaction"] * 0.6 + m["research"] * 3 + m["leisure"] * 2 + m["prestige"] * 0.3
    elif kind == "nobel":
        base = 10 + m["satisfaction"] * 0.7 + m["prestige"] * 0.5
    elif kind == "olympics":
        base = 20 + m["satisfaction"] * 0.5 + people * 2.2 + m["stadium"] * 8 + m["leisure"] * 3 + m["prestige"] * 0.3
    elif kind == "worldcup":
        base = 20 + m["satisfaction"] * 0.55 + people * 1.6 + m["stadium"] * 10 + m["leisure"] * 1.5 + m["prestige"] * 0.25
    elif kind == "winter":
        base = 18 + m["satisfaction"] * 0.45 + people * 1.8 + m["stadium"] * 7 + m["leisure"] * 4 + m["prestige"] * 0.3
    elif kind == "grandprix":
        base = 15 + m["factories"] * 7 + m["research"] * 5 + math.sqrt(m["income"] / 1000.0) * 2.5 + m["prestige"] * 0.2
    elif kind == "airrace":
        base = 15 + m["research"] * 8 + m["factories"] * 6 + m["mines"] * 2 + m["prestige"] * 0.25
    elif kind == "chess":
        base = 12 + m["research"] * 5 + m["satisfaction"] * 0.35 + m["prestige"] * 0.5 + people * 0.4
    elif kind == "cinema":
        base = 12 + m["leisure"] * 6 + m["satisfaction"] * 0.55 + m["prestige"] * 0.45 + math.sqrt(m["income"] / 1000.0)
    elif kind == "conference":
        base = 15 + m["prestige"] * 1.2 + m["satisfaction"] * 0.3 + m["research"] * 2 + math.sqrt(m["income"] / 1000.0) * 1.5 + people * 0.6
    elif kind == "congress":
        base = 10 + m["research"] * 11 + m["satisfaction"] * 0.1 + m["prestige"] * 0.3
    else:
        base = 15 + m["mines"] * 4 + m["factories"] * 5 + m["research"] * 6 + math.sqrt(m["income"] / 1000.0) * 2 + m["prestige"] * 0.25
    return base * (1 + TIERS.get(tier, TIERS["basic"])["bonus"])


def _rng(event_id, season):
    seed = int(hashlib.sha256(f"{season}:{event_id}".encode()).hexdigest()[:16], 16)
    return random.Random(seed)


def _apply_reward(player, reward):
    player["money"] = max(0, _int(player.get("money"))) + _int(reward.get("money"))
    try:
        current = float(player.get("satisfaction"))
    except (TypeError, ValueError):
        current = 50.0
    player["satisfaction"] = min(100.0, max(0.0, current) + _int(reward.get("satisfaction")))
    try:
        power = float(player.get("power") or 0)
    except (TypeError, ValueError):
        power = 0.0
    player["power"] = min(250.0, power + _int(reward.get("power")))
    player["prestige"] = max(0, _int(player.get("prestige"))) + _int(reward.get("prestige"))


def _add(total, reward):
    for key in ("money", "satisfaction", "power", "prestige"):
        total[key] = total.get(key, 0) + _int(reward.get(key))
    return total


def _resolve_olympics(record, entrants, rng):
    sports_list, medal_reward, table_bonus = MEDAL_EVENTS.get(record.get("type"), MEDAL_EVENTS["olympics"])
    table = {code: {"gold": 0, "silver": 0, "bronze": 0} for code, *_ in entrants}
    sports = []
    for sport in sports_list:
        rolls = sorted(((s * rng.uniform(0.75, 1.25), code) for code, s, *_ in entrants), reverse=True)
        podium = [code for _, code in rolls[:3]]
        for medal, code in zip(("gold", "silver", "bronze"), podium):
            table[code][medal] += 1
        sports.append({"sport": sport, "podium": podium})
    order = sorted(table, key=lambda c: (-table[c]["gold"], -table[c]["silver"], -table[c]["bronze"], c))
    payouts = {}
    for rank, code in enumerate(order, start=1):
        total = {}
        for medal in ("gold", "silver", "bronze"):
            for _ in range(table[code][medal]):
                _add(total, medal_reward[medal])
        if rank <= len(table_bonus):
            _add(total, table_bonus[rank - 1])
        medals = table[code]
        label = f"مدال‌ها: {medals['gold']} طلا، {medals['silver']} نقره، {medals['bronze']} برنز"
        payouts[code] = (rank, total, label)
    standings = [{"code": c, "rank": i, **table[c]} for i, c in enumerate(order, start=1)]
    return order, standings, {"sports": sports}, payouts


def _resolve_worldcup(record, entrants, rng):
    seeded = sorted(entrants, key=lambda e: (-e[1], e[0]))
    size = 2
    while size < len(seeded):
        size *= 2
    slots = [e for e in seeded] + [None] * (size - len(seeded))
    # Classic seeding: strongest meets weakest (or a bye) in the first round.
    bracket = [(slots[i], slots[size - 1 - i]) for i in range(size // 2)]
    rounds, eliminated = [], {}
    current = bracket
    while current:
        teams_left = len(current) * 2
        matches, winners = [], []
        for a, b in current:
            if a is None or b is None:
                win = a or b
                if win:
                    matches.append({"home": win[0], "away": "", "bye": True, "winner": win[0]})
                    winners.append(win)
                continue
            pa = a[1] ** 2 / (a[1] ** 2 + b[1] ** 2)
            win, lose = (a, b) if rng.random() < pa else (b, a)
            goals_w = rng.choice([1, 1, 2, 2, 2, 3, 3, 4])
            goals_l = rng.randint(0, goals_w - 1)
            matches.append({"home": a[0], "away": b[0], "winner": win[0],
                            "score": f"{goals_w}-{goals_l}" if win is a else f"{goals_l}-{goals_w}"})
            eliminated[lose[0]] = teams_left
            winners.append(win)
        rounds.append({"stage": STAGE_FA.get(teams_left, f"دور {teams_left} تیمی"), "teams": teams_left, "matches": matches})
        if len(winners) <= 1:
            champion = winners[0][0] if winners else ""
            break
        current = [(winners[i], winners[i + 1]) for i in range(0, len(winners), 2)]
    strength_of = {code: s for code, s, *_ in entrants}
    order = [champion] + sorted(eliminated, key=lambda c: (eliminated[c], -strength_of.get(c, 0), c))
    payouts = {}
    for rank, code in enumerate(order, start=1):
        reached = 1 if rank == 1 else eliminated.get(code, 99)
        if rank == 1:
            reward, label = REWARDS["worldcup"][0], "قهرمان جام جهانی"
        elif reached == 2:
            reward, label = REWARDS["worldcup"][1], "نایب‌قهرمان"
        elif reached == 4:
            reward, label = REWARDS["worldcup"][2], "نیمه‌نهایی"
        else:
            reward, label = {}, f"حذف در {STAGE_FA.get(reached, 'دور مقدماتی')}"
        payouts[code] = (rank, dict(reward), label)
    standings = [{"code": c, "rank": i} for i, c in enumerate(order, start=1)]
    return order, standings, {"rounds": rounds}, payouts


def _resolve_podium(record, entrants, rng, kind):
    rolls = sorted(((s * rng.uniform(0.85, 1.15), code) for code, s, *_ in entrants), reverse=True)
    order = [code for _, code in rolls]
    rewards = REWARDS.get(kind, [])
    payouts = {}
    for rank, code in enumerate(order, start=1):
        reward = rewards[rank - 1] if rank <= len(rewards) else {}
        label = ("برندهٔ جایزه" if kind == "nobel" else PLACE_FA.get(rank, "")) if reward else f"رتبه {rank}"
        payouts[code] = (rank, dict(reward), label)
    standings = [{"code": code, "rank": i, "score": round(score, 1)} for i, (score, code) in enumerate(rolls, start=1)]
    return order, standings, {}, payouts


def _resolve_conference(record, entrants, rng, participants):
    stances = {s["id"]: s for s in record.get("stances") or []}
    weights = {}
    rolled = []
    for code, s, *_ in entrants:
        stance = str((participants.get(code) or {}).get("stance") or "")
        if stance not in stances:
            stance = next(iter(stances), "")
        weight = s * rng.uniform(0.9, 1.1)
        weights[stance] = weights.get(stance, 0.0) + weight
        rolled.append((weight, code, stance))
    adopted = max(weights, key=lambda k: (weights[k], k)) if weights else ""
    total_weight = sum(weights.values()) or 1
    winners = sorted([r for r in rolled if r[2] == adopted], reverse=True)
    losers = sorted([r for r in rolled if r[2] != adopted], reverse=True)
    bonus = STANCE_BONUS.get((stances.get(adopted) or {}).get("bonus"), {}).get("reward", {})
    payouts, standings = {}, []
    for rank, (weight, code, stance) in enumerate(winners + losers, start=1):
        if stance == adopted:
            place = rank - 1
            reward = dict(CONFERENCE_REWARDS[min(place, len(CONFERENCE_REWARDS) - 1)])
            _add(reward, bonus)
            label = "رئیس کنفرانس و معمار قطعنامه" if rank == 1 else "عضو ائتلاف پیروز"
        else:
            reward, label = dict(CONFERENCE_LOSER_REWARD), "در اقلیت ماند"
        payouts[code] = (rank, reward, label)
        standings.append({"code": code, "rank": rank, "stance": stance, "score": round(weight, 1)})
    details = {"adopted": adopted, "adopted_fa": (stances.get(adopted) or {}).get("fa", ""),
               "votes": [{"id": k, "fa": (stances.get(k) or {}).get("fa", k), "share": round(v * 100 / total_weight, 1),
                          "countries": sum(1 for r in rolled if r[2] == k)} for k, v in sorted(weights.items(), key=lambda kv: -kv[1])]}
    return [c for _, c, _ in winners + losers], standings, details, payouts


def world_events_process(year, kget, kset, pget, pset, on_resolved=None):
    """Resolve every event whose year has ended; pays rewards exactly once."""
    year = _int(year, 1934)
    state = _load(kget, kset)
    season = state.get("_season", "1")
    changed = False
    for event_id, record in list(state.items()):
        if not isinstance(record, dict) or record.get("result"):
            continue
        event_year = _int(record.get("year"))
        if not event_year or year <= event_year:
            continue
        participants = record.get("participants") if isinstance(record.get("participants"), dict) else {}
        entrants = []
        for code, entry in participants.items():
            if not isinstance(entry, dict):
                continue
            uid = _int(entry.get("uid"))
            player = pget(uid) if uid else None
            if not player or player.get("alive", True) is False or str(player.get("c") or "").upper() != str(code).upper():
                continue
            entrants.append((str(code).upper(), strength(record, player, entry.get("tier", "basic")), uid, player))
        record["resolved_at"] = int(time.time())
        changed = True
        if not entrants:
            record["result"] = {"status": "no_entries", "winner_code": "", "winner_name": ""}
            continue
        rng = _rng(event_id, season)
        kind = record.get("type")
        if kind in MEDAL_EVENTS:
            order, standings, details, payouts = _resolve_olympics(record, entrants, rng)
        elif kind == "worldcup":
            order, standings, details, payouts = _resolve_worldcup(record, entrants, rng)
        elif kind == "conference":
            order, standings, details, payouts = _resolve_conference(record, entrants, rng, participants)
        else:
            order, standings, details, payouts = _resolve_podium(record, entrants, rng, kind)
        by_code = {code: (uid, player) for code, _, uid, player in entrants}
        title = str(record.get("title") or "رویداد جهانی")
        for entry in standings:
            code = entry["code"]
            uid, player = by_code[code]
            rank, reward, label = payouts.get(code, (entry["rank"], {}, ""))
            entry.update({"name": str(player.get("name") or player.get("username") or code), "label": label, "reward": reward})
            achievements = player.get("world_achievements") if isinstance(player.get("world_achievements"), list) else []
            if any(isinstance(item, dict) and item.get("event_id") == event_id for item in achievements):
                continue
            if any(_int(reward.get(k)) for k in ("money", "power", "prestige", "satisfaction")):
                _apply_reward(player, reward)
                achievements.append({
                    "event_id": event_id, "title": title, "year": event_year,
                    "award": label, "rank": rank, "reward": _int(reward.get("money")),
                    "power": _int(reward.get("power")), "prestige": _int(reward.get("prestige")),
                })
                player["world_achievements"] = achievements[-40:]
                pset(uid, player)
        winner = standings[0]
        record["result"] = {
            "status": "completed", "winner_code": winner["code"], "winner_name": winner["name"],
            "standings": standings[:16], "participants": len(entrants), **details,
        }
        if on_resolved:
            try:
                on_resolved(record, {code: by_code[code][0] for code in by_code})
            except Exception as exc:  # announcements must never block results
                print(f"[world-events-announce-error] {exc}")
    if changed:
        _save(state, kset)
    return state


def world_event_join(uid, player, body, year, kget, kset):
    if not isinstance(player, dict) or not player.get("c"):
        return "ابتدا باید کشور خود را انتخاب کنید."
    if player.get("alive", True) is False:
        return "کشور شما از بازی خارج شده است."
    event_id = str((body or {}).get("event_id") or "").strip()
    tier = str((body or {}).get("tier") or "basic").strip()
    if tier not in TIERS:
        tier = "basic"
    event = next((item for item in event_definitions(year) if item["id"] == event_id), None)
    if not event:
        return "این رویداد در تقویم فعلی وجود ندارد."
    if _int(year) > event["year"] or _int(year) < event["year"] - 2:
        return "مهلت ثبت‌نام این رویداد فعال نیست."
    state = _load(kget, kset)
    record = state.setdefault(event_id, {**event, "participants": {}, "result": None, "created_at": int(time.time())})
    if record.get("result"):
        return "نتایج این رویداد نهایی شده است."
    participants = record.setdefault("participants", {})
    code = str(player.get("c") or "").strip().upper()
    if code in participants:
        return "کشور شما قبلاً در این رویداد ثبت‌نام کرده است."
    eligible, reason = _eligibility(event, player)
    if not eligible:
        return reason
    stance = ""
    if event["type"] == "conference":
        stance = str((body or {}).get("stance") or "").strip()
        if stance not in {s["id"] for s in event.get("stances") or []}:
            return "موضع هیئت خود را در این کنفرانس انتخاب کنید."
    fee = int(event["fee"] * TIERS[tier]["fee_mult"])
    if _int(player.get("money")) < fee:
        return f"برای ثبت‌نام {TIERS[tier]['fa']} به {fee:,} دلار نیاز دارید."
    player["money"] = _int(player.get("money")) - fee
    participants[code] = {"uid": _int(uid), "registered_at": int(time.time()), "tier": tier, "fee": fee}
    if stance:
        participants[code]["stance"] = stance
    _save(state, kset)
    return None


_FIELD_CACHE = {}
_FIELD_TTL = 90


def _field_strengths(event, participants, pget):
    """Registered countries' current strengths, cached briefly so polling stays cheap."""
    key = (event["id"], len(participants))
    now = time.time()
    cached = _FIELD_CACHE.get(key)
    if cached and now - cached[0] < _FIELD_TTL:
        return cached[1]
    values = {}
    for code, entry in participants.items():
        if not isinstance(entry, dict):
            continue
        rival = pget(_int(entry.get("uid")))
        if isinstance(rival, dict) and str(rival.get("c") or "").upper() == str(code).upper():
            values[str(code).upper()] = strength(event, rival, entry.get("tier", "basic"))
    if len(_FIELD_CACHE) > 200:
        _FIELD_CACHE.clear()
    _FIELD_CACHE[key] = (now, values)
    return values


def world_events_snapshot(uid, player, year, kget, pget=None):
    state = _load(kget)
    current_code = str((player or {}).get("c") or "").strip().upper()
    events_out = []
    for event in event_definitions(year):
        record = state.get(event["id"]) if isinstance(state.get(event["id"]), dict) else {}
        participants = record.get("participants") if isinstance(record.get("participants"), dict) else {}
        eligible, reason = _eligibility(event, player)
        registered = current_code in participants
        result = record.get("result") if isinstance(record.get("result"), dict) else None
        open_now = event["year"] - 2 <= _int(year) <= event["year"]
        status = "completed" if result else ("registration" if open_now else "upcoming")
        my_tier = (participants.get(current_code) or {}).get("tier") if registered else None
        my_strength = round(strength(event, player, my_tier or "basic"), 1) if player else 0
        rivals = []
        if not result and pget is not None and participants:
            field_strengths = _field_strengths(event, participants, pget)
            rivals = [value for code, value in field_strengths.items() if code != current_code]
        field = len(rivals) + 1
        projected_rank = 1 + sum(1 for value in rivals if value > my_strength)
        stance_counts = {}
        if event["type"] == "conference":
            for entry in participants.values():
                if isinstance(entry, dict) and entry.get("stance"):
                    stance_counts[entry["stance"]] = stance_counts.get(entry["stance"], 0) + 1
        events_out.append({
            **event,
            "my_stance": (participants.get(current_code) or {}).get("stance") if registered else None,
            "stance_counts": stance_counts,
            "participants": len(participants),
            "participant_codes": sorted(participants)[:40],
            "registered": registered, "my_tier": my_tier,
            "my_strength": my_strength,
            "projected_rank": projected_rank if not result else None,
            "field_size": field,
            "eligible": eligible, "eligibility_note": reason,
            "can_register": bool(open_now and eligible and not registered and not result),
            "status": status, "result": result,
        })
    history = []
    for event_id, record in state.items():
        if not isinstance(record, dict) or not isinstance(record.get("result"), dict):
            continue
        result = record["result"]
        mine = next((s for s in result.get("standings", []) if s.get("code") == current_code), None)
        history.append({
            "id": event_id, "title": record.get("title", "رویداد جهانی"),
            "year": _int(record.get("year")), "type": record.get("type", ""),
            "result": result, "mine": mine,
        })
    history.sort(key=lambda item: (item["year"], item["id"]), reverse=True)
    achievements = (player or {}).get("world_achievements")
    achievements = sorted(
        [item for item in (achievements if isinstance(achievements, list) else []) if isinstance(item, dict)],
        key=lambda item: (_int(item.get("year")), str(item.get("event_id", ""))), reverse=True,
    )
    prestige = max(0, _int((player or {}).get("prestige")))
    return {
        "year": _int(year, 1934), "events": events_out, "history": history[:12],
        "achievements": achievements[:20], "prestige": prestige,
        "prestige_power_bonus": prestige_power_bonus(prestige),
    }


def prestige_power_bonus(prestige):
    """National prestige adds daily political power (0.02 per point, max +2/day)."""
    return round(min(2.0, max(0, _int(prestige)) * 0.02), 2)
