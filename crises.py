# -*- coding: utf-8 -*-
"""Burnt Kingdoms WW2 - بلایا و بحران‌های تاریخی.

بلایای واقعی دههٔ ۱۹۳۰ تا ۱۹۶۰ (زلزله، سیل، قحطی، همه‌گیری، طوفان، انفجار و
آتشفشان) در همان سال بازی که در تاریخ رخ داده‌اند به کشور مربوط می‌رسند.

    ۱. ضربهٔ فوری: بخشی از خزانه، رضایت عمومی و نیروی انسانی از دست می‌رود.
    ۲. اثر ادامه‌دار: چند روز واقعی جریمه روی تولید/درآمد/نیرو/رضایت.
    ۳. پاسخ دولت (تا ۲۴ ساعت): امداد کامل، امداد محدود، یا درخواست کمک بین‌المللی.
       بی‌پاسخ ماندن جریمهٔ رضایت اضافه دارد.
    ۴. کشورهای دیگر می‌توانند برای بحرانی که درخواست کمک داده کمک بفرستند و
       در عوض قدرت سیاسی و اعتبار می‌گیرند.

بحران‌های جهانی (همه‌گیری‌ها) به همهٔ کشورها می‌رسند و گزینهٔ «قرنطینه» دارند.
"""
import time

RESPONSE_WINDOW = 24 * 3600
DAY = 86400
IGNORE_SATISFACTION = 4
AID_POWER_REWARD = 3
AID_PRESTIGE_REWARD = 2
AID_REQUEST_POWER = 10

KINDS = {
    "earthquake": {"fa": "زلزله", "color": "#b45309"},
    "flood": {"fa": "سیل", "color": "#0369a1"},
    "famine": {"fa": "قحطی", "color": "#a16207"},
    "epidemic": {"fa": "همه‌گیری", "color": "#15803d"},
    "pandemic": {"fa": "همه‌گیری جهانی", "color": "#7e22ce"},
    "storm": {"fa": "طوفان", "color": "#0f766e"},
    "disaster": {"fa": "فاجعهٔ صنعتی", "color": "#b91c1c"},
    "volcano": {"fa": "آتشفشان", "color": "#c2410c"},
    "drought": {"fa": "خشکسالی", "color": "#92400e"},
}

# severity: (treasury days lost, satisfaction lost, manpower % lost)
# modifier: lingering effects for `days` real days if the state does not act.
def _c(cid, year, kind, countries, title, place, desc, wiki, sev, modifier, days, image=""):
    return {"id": cid, "year": year, "kind": kind, "countries": countries, "title_fa": title, "place_fa": place,
            "desc": desc, "wiki": wiki, "severity": sev, "modifier": modifier, "days": days, "image": image}


W = "https://upload.wikimedia.org/wikipedia/commons/"
CRISES = [
    _c("nepal_bihar_1934", 1934, "earthquake", ["IN", "NP"], "زلزلهٔ بزرگ نپال و بیهار", "بیهار و دره کاتماندو",
       "زلزلهٔ ۸ ریشتری ژانویهٔ ۱۹۳۴ شهرهای مونگر و کاتماندو را ویران کرد و هزاران نفر کشته شدند.",
       "1934 Nepal–India earthquake", (2, 4, 1), {"resource_pct": -15, "satisfaction_daily": -0.6}, 2,
       W + "d/d2/Old_Darbhanga_Raj_Palace-Damaged_by_earthquake.jpg"),
    _c("dust_bowl_1934", 1934, "drought", ["US"], "طوفان‌های گرد و غبار (داست بول)", "دشت‌های بزرگ آمریکا",
       "خشکسالی و طوفان‌های گرد و غبار مزارع غرب میانه را نابود کرد و صدها هزار کشاورز آواره شدند.",
       "Dust Bowl", (1, 3, 0), {"resource_pct": -12, "income_pct": -4}, 3,
       W + "b/bb/Farmer_walking_in_dust_storm_Cimarron_County_Oklahoma2.jpg"),
    _c("muroto_1934", 1934, "storm", ["JP"], "توفان موروتو", "اوساکا و کیوتو",
       "یکی از شدیدترین توفان‌های تاریخ ژاپن بندر اوساکا را زیر آب برد.",
       "Muroto typhoon", (1, 3, 0), {"resource_pct": -10}, 2),
    _c("quetta_1935", 1935, "earthquake", ["IN"], "زلزلهٔ کویته", "کویته، بلوچستان",
       "زلزلهٔ ماه مهٔ ۱۹۳۵ شهر کویته را تقریباً به‌طور کامل ویران کرد.",
       "1935 Quetta earthquake", (2, 4, 1), {"resource_pct": -12, "satisfaction_daily": -0.5}, 2),
    _c("labor_day_1935", 1935, "storm", ["US"], "طوفان روز کارگر", "کیز فلوریدا",
       "قوی‌ترین طوفانی که تا آن زمان به خاک آمریکا رسیده بود اردوگاه‌های کهنه‌سربازان را نابود کرد.",
       "1935 Labor Day hurricane", (1, 2, 0), {"income_pct": -4}, 2),
    _c("yangtze_1935", 1935, "flood", ["CN"], "سیل رود یانگ‌تسه", "دره یانگ‌تسه",
       "سیلاب‌های تابستان ۱۹۳۵ میلیون‌ها نفر را بی‌خانمان کرد.",
       "1935 Yangtze flood", (2, 4, 2), {"resource_pct": -14, "manpower_pct": -8}, 2),
    _c("hindenburg_1937", 1937, "disaster", ["DE"], "فاجعهٔ هیندنبورگ", "لیکهرست، نیوجرسی",
       "آتش گرفتن کشتی هوایی هیندنبورگ پایان دوران زپلین‌ها و ضربه‌ای به اعتبار رایش بود.",
       "Hindenburg disaster", (1, 2, 0), {"power_daily": -0.5}, 2,
       W + "1/1c/Hindenburg_disaster.jpg"),
    _c("ohio_flood_1937", 1937, "flood", ["US"], "سیل بزرگ رود اوهایو", "سینسیناتی و لوئیزویل",
       "طغیان رود اوهایو یک میلیون نفر را بی‌خانمان کرد.",
       "Ohio River flood of 1937", (1, 3, 0), {"resource_pct": -8, "income_pct": -3}, 2),
    _c("recession_1937", 1937, "disaster", ["US", "GB", "FR", "CA"], "رکود اقتصادی ۱۹۳۷", "بازارهای غرب",
       "سقوط دوبارهٔ تولید صنعتی پس از بهبود نسبی رکود بزرگ؛ بیکاری دوباره بالا رفت.",
       "Recession of 1937–1938", (2, 3, 0), {"income_pct": -8}, 3),
    _c("yellow_river_1938", 1938, "flood", ["CN"], "سیل رود زرد", "هنان، آنهویی و جیانگسو",
       "شکستن عمدی سدهای رود زرد برای کند کردن ارتش ژاپن صدها هزار قربانی گرفت.",
       "1938 Yellow River flood", (2, 6, 3), {"resource_pct": -15, "manpower_pct": -10, "satisfaction_daily": -0.8}, 3,
       W + "a/a4/Yellow_River_Flooded_Area_1938.svg"),
    _c("new_england_1938", 1938, "storm", ["US"], "طوفان بزرگ نیوانگلند", "لانگ آیلند و نیوانگلند",
       "طوفان سپتامبر ۱۹۳۸ بی‌هشدار به ساحل رسید و هزاران خانه را ویران کرد.",
       "1938 New England hurricane", (1, 2, 0), {"income_pct": -4}, 2,
       W + "e/e8/1938_New_England_hurricane_weather_map_9-21-1938_%28high_quality%29_%286609126%29.jpg"),
    _c("chillan_1939", 1939, "earthquake", ["CL"], "زلزلهٔ چیان", "چیان، مرکز شیلی",
       "مرگبارترین زلزلهٔ تاریخ شیلی؛ بیش از ۲۸ هزار نفر کشته شدند.",
       "1939 Chillán earthquake", (3, 6, 2), {"resource_pct": -18, "satisfaction_daily": -0.8}, 3),
    _c("erzincan_1939", 1939, "earthquake", ["TR"], "زلزلهٔ ارزنجان", "ارزنجان، شرق آناتولی",
       "زلزلهٔ ۷٫۸ ریشتری دسامبر ۱۹۳۹ در سرمای زمستان ده‌ها هزار قربانی گرفت.",
       "1939 Erzincan earthquake", (3, 6, 2), {"resource_pct": -16, "satisfaction_daily": -0.8}, 3),
    _c("vrancea_1940", 1940, "earthquake", ["RO"], "زلزلهٔ ورانچا", "بخارست و مولداوی",
       "زلزلهٔ نوامبر ۱۹۴۰ ساختمان کارلتون بخارست را فرو ریخت و پالایشگاه‌ها آسیب دیدند.",
       "1940 Vrancea earthquake", (2, 4, 1), {"resource_pct": -12}, 2),
    _c("lima_1940", 1940, "earthquake", ["PE"], "زلزلهٔ لیما", "لیما و کایائو",
       "زلزلهٔ مه ۱۹۴۰ بخش بزرگی از بندر کایائو را ویران کرد.",
       "1940 Lima earthquake", (2, 4, 1), {"resource_pct": -10}, 2),
    _c("iran_famine_1942", 1942, "famine", ["IR"], "قحطی و تیفوس ایران", "تهران و شهرهای شمالی",
       "اشغال کشور، کمبود نان و همه‌گیری تیفوس در سال‌های ۱۹۴۲ و ۱۹۴۳ جان بسیاری را گرفت.",
       "Iranian famine of 1942–1943", (2, 6, 3), {"satisfaction_daily": -1.2, "manpower_pct": -12}, 3),
    _c("henan_famine_1942", 1942, "famine", ["CN"], "قحطی هنان", "استان هنان",
       "خشکسالی، ملخ و جنگ در ۱۹۴۲ میلیون‌ها نفر را گرسنه کرد.",
       "Chinese famine of 1942–1943", (2, 7, 4), {"satisfaction_daily": -1.4, "manpower_pct": -14}, 3),
    _c("niksar_1942", 1942, "earthquake", ["TR"], "زلزلهٔ نیکسار-اربعا", "توقات، شمال ترکیه",
       "نخستین زلزله از زنجیرهٔ زلزله‌های گسل آناتولی شمالی در دههٔ ۱۹۴۰.",
       "1942 Niksar–Erbaa earthquake", (1, 3, 1), {"resource_pct": -8}, 2),
    _c("bengal_famine_1943", 1943, "famine", ["IN"], "قحطی بنگال", "بنگال",
       "قحطی ۱۹۴۳ بنگال در میانهٔ جنگ حدود سه میلیون قربانی گرفت.",
       "Bengal famine of 1943", (2, 8, 4), {"satisfaction_daily": -1.5, "manpower_pct": -15}, 3),
    _c("naples_typhus_1943", 1943, "epidemic", ["IT"], "همه‌گیری تیفوس ناپل", "ناپل",
       "شیوع تیفوس در ناپلِ ویران از جنگ؛ نخستین مهار گستردهٔ بیماری با DDT.",
       "1943–1944 Naples typhus epidemic", (1, 4, 2), {"manpower_pct": -12, "satisfaction_daily": -0.6}, 2),
    _c("vesuvius_1944", 1944, "volcano", ["IT"], "فوران وزوویوس", "کامپانیا",
       "آخرین فوران بزرگ وزوویوس روستاهای اطراف و ده‌ها هواپیمای متفقین را نابود کرد.",
       "1944 eruption of Mount Vesuvius", (1, 3, 0), {"resource_pct": -10}, 2),
    _c("san_juan_1944", 1944, "earthquake", ["AR"], "زلزلهٔ سان خوان", "سان خوان",
       "زلزلهٔ ژانویهٔ ۱۹۴۴ شهر سان خوان را ویران کرد؛ بسیج کمک‌ها خوان پرون را مشهور کرد.",
       "1944 San Juan earthquake", (2, 5, 1), {"resource_pct": -12, "satisfaction_daily": -0.6}, 2),
    _c("tonankai_1944", 1944, "earthquake", ["JP"], "زلزلهٔ تونانکای", "ناگویا و ساحل توکای",
       "زلزله و سونامی دسامبر ۱۹۴۴ کارخانه‌های هواپیماسازی ناگویا را از کار انداخت.",
       "1944 Tōnankai earthquake", (2, 4, 1), {"resource_pct": -15}, 2),
    _c("nankai_1946", 1946, "earthquake", ["JP"], "زلزلهٔ نانکای", "شیکوکو و کی‌ای",
       "زلزلهٔ ۸٫۱ ریشتری و سونامی دسامبر ۱۹۴۶ هزاران خانه را ویران کرد.",
       "1946 Nankai earthquake", (2, 4, 1), {"resource_pct": -12}, 2,
       W + "e/ea/1946_Nankai_Earthquake_%2812%29.jpg"),
    _c("soviet_famine_1946", 1946, "famine", ["SU"], "قحطی شوروی", "اوکراین، مولداوی و ولگا",
       "خشکسالی پس از جنگ و برداشت ناکافی قحطی گسترده‌ای به بار آورد.",
       "Soviet famine of 1946–1947", (2, 6, 3), {"satisfaction_daily": -1.2, "manpower_pct": -12}, 3),
    _c("texas_city_1947", 1947, "disaster", ["US"], "فاجعهٔ تگزاس سیتی", "بندر تگزاس سیتی",
       "انفجار کشتی حامل نیترات آمونیوم مرگبارترین حادثهٔ صنعتی تاریخ آمریکا شد.",
       "Texas City disaster", (1, 3, 0), {"resource_pct": -10}, 2,
       W + "5/55/Txcitydisasterboat.jpg"),
    _c("egypt_cholera_1947", 1947, "epidemic", ["EG"], "همه‌گیری وبا در مصر", "دلتای نیل",
       "شیوع وبا در پاییز ۱۹۴۷ هزاران قربانی گرفت و قرنطینهٔ سراسری اعلام شد.",
       "1947 cholera epidemic in Egypt", (1, 4, 2), {"manpower_pct": -10, "income_pct": -4}, 2),
    _c("ashgabat_1948", 1948, "earthquake", ["SU"], "زلزلهٔ عشق‌آباد", "عشق‌آباد، ترکمنستان",
       "زلزلهٔ اکتبر ۱۹۴۸ پایتخت ترکمنستان را با خاک یکسان کرد.",
       "1948 Ashgabat earthquake", (2, 4, 2), {"resource_pct": -10, "manpower_pct": -6}, 2),
    _c("fukui_1948", 1948, "earthquake", ["JP"], "زلزلهٔ فوکوئی", "فوکوئی",
       "زلزلهٔ ژوئن ۱۹۴۸ شهر فوکوئی را که از بمباران بازسازی می‌شد دوباره ویران کرد.",
       "1948 Fukui earthquake", (1, 3, 1), {"resource_pct": -8}, 2),
    _c("ambato_1949", 1949, "earthquake", ["EC"], "زلزلهٔ آمباتو", "آمباتو، کوه‌های آند",
       "زلزلهٔ اوت ۱۹۴۹ و رانش زمین پس از آن ده‌ها روستا را دفن کرد.",
       "1949 Ambato earthquake", (2, 5, 2), {"resource_pct": -12}, 2),
    _c("polio_1949", 1949, "epidemic", ["US", "CA"], "همه‌گیری فلج اطفال", "شهرهای آمریکای شمالی",
       "موج‌های فلج اطفال در اواخر دههٔ ۱۹۴۰ استخرها و مدارس را تعطیل کرد.",
       "Polio", (1, 3, 1), {"manpower_pct": -8, "satisfaction_daily": -0.4}, 2),
    _c("asian_flu_1957", 1957, "pandemic", ["ALL"], "همه‌گیری آنفلوانزای آسیایی", "سراسر جهان",
       "ویروس H2N2 از شرق آسیا به سراسر جهان رسید و بیش از یک میلیون قربانی گرفت.",
       "1957–1958 influenza pandemic", (1, 4, 2), {"manpower_pct": -12, "income_pct": -5}, 3),
    _c("hong_kong_flu_1968", 1968, "pandemic", ["ALL"], "همه‌گیری آنفلوانزای هنگ‌کنگ", "سراسر جهان",
       "ویروس H3N2 در ۱۹۶۸ از هنگ‌کنگ به جهان رسید.",
       "Hong Kong flu", (1, 3, 2), {"manpower_pct": -10, "income_pct": -4}, 3),
]
CRISIS_BY_ID = {c["id"]: c for c in CRISES}

RESPONSES = {
    "full": {"fa": "امداد کامل دولت", "desc": "ارتش و دولت تمام‌قد وارد عمل می‌شوند؛ اثر ادامه‌دار حذف می‌شود و بخشی از رضایت برمی‌گردد.",
             "money_days": 1.5, "power": 15, "modifier_mult": 0.0, "satisfaction_back": 2},
    "basic": {"fa": "امداد محدود", "desc": "کمک‌رسانی با بودجهٔ کم؛ اثر ادامه‌دار نصف می‌شود.",
              "money_days": 0.5, "power": 5, "modifier_mult": 0.5, "satisfaction_back": 0},
    "aid": {"fa": "درخواست کمک بین‌المللی", "desc": "کشورهای دیگر می‌توانند کمک بفرستند؛ اثر ادامه‌دار ۲۵٪ کم می‌شود.",
            "money_days": 0, "power": AID_REQUEST_POWER, "modifier_mult": 0.75, "satisfaction_back": 0},
    "quarantine": {"fa": "قرنطینهٔ سراسری", "desc": "مرزها و شهرها بسته می‌شوند؛ نیروی انسانی حفظ می‌شود ولی درآمد کم می‌شود.",
                   "money_days": 0, "power": 10, "modifier_mult": 0.0, "satisfaction_back": 0, "replace": {"income_pct": -6}},
}


def _code(player):
    return str((player or {}).get("c") or "").strip().upper()


def _affects(crisis, code):
    return "ALL" in crisis["countries"] or code in crisis["countries"]


def _state(player):
    state = player.get("crises")
    if not isinstance(state, dict):
        state = {}
    player["crises"] = state
    return state


def crisis_effects(player):
    """Lingering modifiers of crises that are still active (summed effect dict)."""
    out = {}
    now = time.time()
    for entry in ((player or {}).get("crises") or {}).values():
        if not isinstance(entry, dict) or float(entry.get("until") or 0) <= now:
            continue
        for key, value in (entry.get("modifier") or {}).items():
            out[key] = out.get(key, 0) + float(value)
    return out


def process_crises(player, year, safe_float, safe_int, income_base):
    """Hit the player with the historical crises of the current game year. Returns new crisis ids."""
    code = _code(player)
    if not code or player.get("alive", True) is False:
        return []
    state = _state(player)
    now = int(time.time())
    fresh = []
    for crisis in CRISES:
        if crisis["year"] != int(year) or crisis["id"] in state or not _affects(crisis, code):
            continue
        days, sat, man = crisis["severity"]
        money_loss = min(max(0, safe_int(player.get("money"))), int(max(0, income_base) * days))
        man_loss = int(max(0, safe_int(player.get("manpower"))) * man / 100)
        player["money"] = safe_int(player.get("money")) - money_loss
        player["satisfaction"] = max(0.0, safe_float(player.get("satisfaction")) - sat)
        if man_loss:
            player["manpower"] = safe_int(player.get("manpower")) - man_loss
        state[crisis["id"]] = {"at": now, "deadline": now + RESPONSE_WINDOW, "until": now + crisis["days"] * DAY,
                               "modifier": dict(crisis["modifier"]), "response": None,
                               "losses": {"money": money_loss, "satisfaction": sat, "manpower": man_loss},
                               "aid": [], "aid_total": 0}
        fresh.append(crisis["id"])
    # Unanswered crises: extra unrest once the response window closes.
    for cid, entry in state.items():
        if isinstance(entry, dict) and not entry.get("response") and now > int(entry.get("deadline") or 0) and not entry.get("ignored"):
            entry["ignored"] = True
            player["satisfaction"] = max(0.0, safe_float(player.get("satisfaction")) - IGNORE_SATISFACTION)
    return fresh


def response_cost(crisis, response, income_base):
    r = RESPONSES[response]
    return int(round(max(0, income_base) * r["money_days"], -2)), r["power"]


def crisis_respond(player, body, safe_float, safe_int, income_base):
    state = _state(player)
    cid = str(body.get("crisis_id") or "")
    response = str(body.get("response") or "")
    entry = state.get(cid)
    crisis = CRISIS_BY_ID.get(cid)
    if not entry or not crisis:
        return "این بحران برای کشور شما ثبت نشده است."
    if entry.get("response"):
        return "دولت قبلاً به این بحران پاسخ داده است."
    if int(time.time()) > int(entry.get("deadline") or 0):
        return "مهلت پاسخ به این بحران تمام شده است."
    allowed = ["full", "basic", "aid"] + (["quarantine"] if crisis["kind"] in ("epidemic", "pandemic") else [])
    if response not in allowed:
        return "این پاسخ برای این بحران معتبر نیست."
    money, power = response_cost(crisis, response, income_base)
    if safe_int(player.get("money")) < money:
        return f"این اقدام {money:,} دلار بودجه لازم دارد."
    if safe_float(player.get("power")) < power:
        return f"این اقدام {power} قدرت سیاسی لازم دارد."
    r = RESPONSES[response]
    player["money"] = safe_int(player.get("money")) - money
    player["power"] = round(safe_float(player.get("power")) - power, 2)
    player["satisfaction"] = min(100.0, safe_float(player.get("satisfaction")) + r["satisfaction_back"])
    if r.get("replace"):
        entry["modifier"] = dict(r["replace"])
    else:
        entry["modifier"] = {k: round(v * r["modifier_mult"], 2) for k, v in (entry.get("modifier") or {}).items()}
    entry["response"] = response
    if response == "aid":
        entry["aid_open_until"] = int(time.time()) + RESPONSE_WINDOW
    return None


def aid_amount(donor_income_base):
    return int(max(5000, round(max(0, donor_income_base) * 0.5, -3)))


def crisis_donate(donor, donor_uid, victim, victim_uid, body, safe_float, safe_int, donor_income_base):
    cid = str(body.get("crisis_id") or "")
    if str(donor_uid) == str(victim_uid):
        return "نمی‌توانید به کشور خودتان کمک بفرستید."
    entry = ((victim or {}).get("crises") or {}).get(cid)
    if not entry or entry.get("response") != "aid" or int(entry.get("aid_open_until") or 0) < int(time.time()):
        return "این کشور درخواست کمک فعالی ندارد."
    if str(donor_uid) in [str(a.get("uid")) for a in entry.get("aid") or []]:
        return "شما قبلاً برای این بحران کمک فرستاده‌اید."
    amount = aid_amount(donor_income_base)
    if safe_int(donor.get("money")) < amount:
        return f"ارسال کمک {amount:,} دلار لازم دارد."
    donor["money"] = safe_int(donor.get("money")) - amount
    donor["power"] = min(250.0, round(safe_float(donor.get("power")) + AID_POWER_REWARD, 2))
    donor["prestige"] = safe_float(donor.get("prestige")) + AID_PRESTIGE_REWARD
    victim["money"] = safe_int(victim.get("money")) + amount
    victim["satisfaction"] = min(100.0, safe_float(victim.get("satisfaction")) + 0.5)
    entry.setdefault("aid", []).append({"uid": str(donor_uid), "code": _code(donor), "amount": amount, "at": int(time.time())})
    entry["aid_total"] = int(entry.get("aid_total") or 0) + amount
    # Every donation shortens the lingering crisis by six hours.
    entry["until"] = max(int(time.time()), int(entry.get("until") or 0) - 6 * 3600)
    return None


def _thumb(url, width=640):
    if not url or "/wikipedia/commons/" not in url:
        return url
    from urllib.parse import quote, unquote
    name = unquote(url.rsplit("/", 1)[-1])
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{quote(name)}?width={width}"


def _public(crisis):
    return {k: crisis[k] for k in ("id", "year", "kind", "countries", "title_fa", "place_fa", "desc", "wiki", "days")} | {"image": _thumb(crisis["image"]),
        "kind_fa": KINDS[crisis["kind"]]["fa"], "color": KINDS[crisis["kind"]]["color"], "modifier": crisis["modifier"]}


def crises_payload(player, uid, year, players, income_base):
    """Crises for the world-events page: mine, international aid requests, and the historical archive."""
    code = _code(player)
    now = int(time.time())
    mine = []
    for cid, entry in ((player or {}).get("crises") or {}).items():
        crisis = CRISIS_BY_ID.get(cid)
        if not crisis or not isinstance(entry, dict):
            continue
        still_running = int(entry.get("until") or 0) > now
        awaiting_answer = not entry.get("response") and not entry.get("ignored") and int(entry.get("deadline") or 0) > now
        if crisis["year"] < int(year) and not still_running and not awaiting_answer:
            continue  # its date has passed and nothing about it is open any more
        options = []
        for rid in (["full", "basic", "aid"] + (["quarantine"] if crisis["kind"] in ("epidemic", "pandemic") else [])):
            money, power = response_cost(crisis, rid, income_base)
            options.append({"id": rid, "fa": RESPONSES[rid]["fa"], "desc": RESPONSES[rid]["desc"], "money": money, "power": power})
        mine.append(_public(crisis) | {"at": entry.get("at"), "deadline": entry.get("deadline"), "until": entry.get("until"),
                                       "active": int(entry.get("until") or 0) > now, "response": entry.get("response"),
                                       "ignored": bool(entry.get("ignored")), "losses": entry.get("losses"),
                                       "current_modifier": entry.get("modifier"), "aid_total": entry.get("aid_total", 0),
                                       "aid_count": len(entry.get("aid") or []), "options": options})
    mine.sort(key=lambda c: -(c.get("at") or 0))
    requests = []
    for other_uid, other in players or []:
        if str(other_uid) == str(uid) or not other or not other.get("c"):
            continue
        for cid, entry in (other.get("crises") or {}).items():
            crisis = CRISIS_BY_ID.get(cid)
            if not crisis or not isinstance(entry, dict) or entry.get("response") != "aid" or int(entry.get("aid_open_until") or 0) < now:
                continue
            requests.append(_public(crisis) | {"uid": str(other_uid), "code": other.get("c"), "aid_total": entry.get("aid_total", 0),
                                               "open_until": entry.get("aid_open_until"),
                                               "donated": str(uid) in [str(a.get("uid")) for a in entry.get("aid") or []]})
    archive = [_public(c) for c in CRISES if c["year"] == int(year)]
    archive.sort(key=lambda c: -c["year"])
    return {"mine": mine, "requests": requests, "archive": archive, "aid_amount": aid_amount(income_base),
            "aid_reward": {"power": AID_POWER_REWARD, "prestige": AID_PRESTIGE_REWARD}, "year": int(year),
            "my_code": code, "upcoming_count": sum(1 for c in CRISES if c["year"] > int(year))}
