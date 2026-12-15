# -*- coding: utf-8 -*-
"""Burnt Kingdoms WW2 - روحیهٔ ملی (درخت راهبردهای ملی).

هر فوکوس: شاخه، جایگاه در شبکه (x, y)، پیش‌نیازها، مسیرهای ناسازگار، سال مجاز، زمان اجرا و پاداش.
هر لحظه فقط یک فوکوس فعال است.

پاداش‌ها:
  power / money / satisfaction / food / oil  : افزودن مستقیم
  materials: {منبع: مقدار}                    : به انبار منابع
  buildings: {کلید ساختمان: تعداد}            : ساختمان رایگان (معدن، مزرعه، ...)
  research_bonus: {شاخهٔ پژوهش: درصد}        : کاهش زمان پژوهش آن شاخه
  research_slot: n                           : ظرفیت پژوهش هم‌زمان بیشتر
  party_popularity: {ideology: percentage}  : تغییر محبوبیت جریان سیاسی
"""
import time

FOCUS_BRANCHES = [
    {"id": "politics", "fa": "سیاست و حکومت", "desc": "نهادهای دولت، مسیر ایدئولوژیک و بسیج ملی"},
    {"id": "industry", "fa": "اقتصاد و صنعت", "desc": "زیرساخت، معادن، منابع کمیاب و اقتصاد جنگی"},
    {"id": "science", "fa": "علم و پژوهش", "desc": "دانشگاه‌ها، مراکز پژوهشی و شورای اتمی"},
    {"id": "army", "fa": "ارتش", "desc": "دکترین نیروی زمینی و دانشکدهٔ جنگ"},
    {"id": "airnavy", "fa": "هوایی و دریایی", "desc": "وزارت هوانوردی، کارخانه‌های کشتی‌سازی و دکترین ناوگان"},
    {"id": "society", "fa": "جامعه و رفاه", "desc": "خدمات عمومی، کشاورزی و پیمان اجتماعی"},
]


def _f(branch, x, y, title, desc, hours, reward, reward_fa, wiki, prereqs=(), any_of=(), exclusive=(), year=0):
    return {"branch": branch, "x": x, "y": y, "title": title, "desc": desc, "hours": hours, "reward": reward,
            "reward_fa": reward_fa, "wiki": wiki, "prereqs": list(prereqs), "any_of": list(any_of),
            "exclusive": list(exclusive), "year": year}


NATIONAL_FOCUS_DEFS = {
    # ---------------- سیاست و حکومت ----------------
    "institutions": _f("politics", 1, 0, "سامان‌دهی نهادهای حکومتی", "هماهنگی وزارتخانه‌ها و تمرکز تصمیم‌گیری در کابینه.", 6,
                       {"power": 10}, ["+۱۰ قدرت سیاسی"], "Cabinet (government)"),
    "civil_service": _f("politics", 1, 1, "اصلاح نظام اداری", "کارمندان کارآمدتر، مالیات منظم‌تر و فساد کمتر.", 8,
                        {"money": 15000, "power": 5}, ["+۱۵٬۰۰۰ دلار", "+۵ قدرت سیاسی"], "Civil Works Administration", ["institutions"]),
    "national_unity": _f("politics", 1, 2, "همبستگی ملی", "گردهم‌آوردن احزاب و اقشار زیر پرچم ملی.", 8,
                         {"satisfaction": 5, "power": 5}, ["+۵٪ رضایت عمومی", "+۵ قدرت سیاسی"], "New Deal", ["civil_service"]),
    "path_democracy": _f("politics", 0, 3, "پاسداری از دموکراسی", "تقویت پارلمان، انتخابات آزاد و پیوند با دموکراسی‌های غربی.", 10,
                         {"satisfaction": 6, "money": 10000, "party_popularity": {"democracy": 6}}, ["+۶٪ رضایت عمومی", "+۱۰٬۰۰۰ دلار", "+۶٪ محبوبیت دموکراسی"], "Palace of Westminster",
                         ["national_unity"], exclusive=["path_authority", "path_revolution"]),
    "path_authority": _f("politics", 1, 3, "دولت مقتدر ملی", "اختیارات ویژه برای رهبر و کنار زدن مخالفان.", 10,
                         {"power": 25, "satisfaction": -3, "party_popularity": {"fascism": 6}}, ["+۲۵ قدرت سیاسی", "−۳٪ رضایت عمومی", "+۶٪ محبوبیت ملی‌گرایی"], "Military parade",
                         ["national_unity"], exclusive=["path_democracy", "path_revolution"]),
    "path_revolution": _f("politics", 2, 3, "انترناسیونال کارگری", "نزدیکی به جنبش کارگری و برنامه‌ریزی متمرکز اقتصاد.", 10,
                          {"power": 12, "money": 20000, "party_popularity": {"communism": 8}}, ["+۱۲ قدرت سیاسی", "+۲۰٬۰۰۰ دلار", "+۸٪ محبوبیت کمونیسم"], "Five-year plans of the Soviet Union",
                          ["national_unity"], exclusive=["path_democracy", "path_authority"]),
    "free_press": _f("politics", 0, 4, "مطبوعات آزاد", "اعتماد عمومی با شفافیت و رسانه‌های مستقل.", 10,
                     {"satisfaction": 6, "power": 8}, ["+۶٪ رضایت عمومی", "+۸ قدرت سیاسی"], "Newspaper", ["path_democracy"]),
    "state_propaganda": _f("politics", 1, 4, "وزارت تبلیغات", "رادیو، سینما و پوستر در خدمت دولت.", 10,
                           {"power": 20, "satisfaction": 4}, ["+۲۰ قدرت سیاسی", "+۴٪ رضایت عمومی"], "Propaganda", ["path_authority"]),
    "workers_councils": _f("politics", 2, 4, "شوراهای کارگری", "سازمان‌دهی کارخانه‌ها با شوراهای کارگران.", 10,
                           {"materials": {"iron": 1200, "coal": 1500}, "satisfaction": 3}, ["+۱٬۲۰۰ تن آهن", "+۱٬۵۰۰ تن زغال‌سنگ", "+۳٪ رضایت عمومی"],
                           "Stakhanovite movement", ["path_revolution"]),
    "national_mobilization": _f("politics", 1, 5, "بسیج ملی", "آماده‌سازی کل کشور برای روزهای سخت پیش رو.", 12,
                                {"power": 15, "money": 30000, "food": 3000}, ["+۱۵ قدرت سیاسی", "+۳۰٬۰۰۰ دلار", "+۳٬۰۰۰ غذا"], "Mobilization",
                                any_of=["free_press", "state_propaganda", "workers_councils"], year=1938),

    # ---------------- اقتصاد و صنعت ----------------
    "industry": _f("industry", 4, 0, "برنامهٔ توسعهٔ صنعتی", "برنامهٔ چندساله برای رشد ظرفیت تولید کشور.", 6,
                   {"money": 15000}, ["+۱۵٬۰۰۰ دلار"], "Leuna works"),
    "infrastructure": _f("industry", 4, 1, "گسترش زیرساخت‌ها", "راه‌آهن، جاده و نیروگاه‌های تازه.", 8,
                         {"food": 2500, "money": 10000}, ["+۲٬۵۰۰ غذا", "+۱۰٬۰۰۰ دلار"], "Reichsautobahn", ["industry"]),
    "oil_exploration": _f("industry", 6, 1, "اکتشاف نفت", "زمین‌شناسان در جست‌وجوی میدان‌های نفتی تازه.", 8,
                          {"oil": 4000}, ["+۴٬۰۰۰ بشکه نفت"], "Oil well", ["industry"]),
    "heavy_industry": _f("industry", 3, 2, "اولویت صنایع سنگین", "فولاد و ماشین‌آلات بر کالاهای مصرفی مقدم است.", 10,
                         {"buildings": {"mine_iron": 1}, "materials": {"iron": 1000}}, ["+۱ معدن آهن رایگان", "+۱٬۰۰۰ تن آهن"], "Steel mill",
                         ["infrastructure"], exclusive=["consumer_goods"]),
    "rare_metals": _f("industry", 4, 2, "منابع کمیاب", "استخراج کروم و تنگستن برای زره و مهمات.", 10,
                      {"buildings": {"mine_chromium": 1}, "materials": {"tungsten": 200}}, ["+۱ معدن کروم رایگان", "+۲۰۰ تن تنگستن"], "Chromite",
                      ["infrastructure"]),
    "consumer_goods": _f("industry", 5, 2, "اولویت کالاهای مصرفی", "رفاه مردم و تجارت داخلی پررونق.", 10,
                         {"money": 40000, "satisfaction": 4}, ["+۴۰٬۰۰۰ دلار", "+۴٪ رضایت عمومی"], "Department store",
                         ["infrastructure"], exclusive=["heavy_industry"]),
    "refineries": _f("industry", 6, 2, "پالایشگاه‌های ملی", "پالایش نفت خام و ساخت میدان نفتی جدید.", 10,
                     {"buildings": {"mine_oil": 1}}, ["+۱ میدان نفتی رایگان"], "Abadan Refinery", ["oil_exploration"]),
    "steel_works": _f("industry", 3, 3, "مجتمع‌های فولاد", "کوره‌های بلند تازه و معدن زغال‌سنگ.", 12,
                      {"buildings": {"mine_coal": 1}, "materials": {"coal": 1500}}, ["+۱ معدن زغال‌سنگ رایگان", "+۱٬۵۰۰ تن زغال‌سنگ"], "Blast furnace",
                      ["heavy_industry"]),
    "synthetic_rubber": _f("industry", 4, 3, "لاستیک مصنوعی", "بی‌نیازی از واردات لاستیک با فناوری شیمیایی.", 12,
                           {"buildings": {"mine_rubber": 1}, "materials": {"rubber": 400}}, ["+۱ مزرعهٔ کائوچو رایگان", "+۴۰۰ تن لاستیک"], "IG Farben",
                           ["rare_metals"], year=1936),
    "civil_markets": _f("industry", 5, 3, "بازارهای ملی", "رونق تجارت و درآمد مالیاتی بیشتر.", 12,
                        {"money": 60000}, ["+۶۰٬۰۰۰ دلار"], "Marketplace", ["consumer_goods"]),
    "aluminium": _f("industry", 6, 3, "صنعت آلومینیوم", "بوکسیت برای بدنهٔ هواپیما.", 12,
                    {"buildings": {"mine_bauxite": 1}}, ["+۱ معدن بوکسیت رایگان"], "Aluminium", ["refineries"]),
    "war_economy": _f("industry", 4, 4, "اقتصاد جنگی", "تبدیل کارخانه‌های غیرنظامی به خطوط تولید نظامی.", 12,
                      {"materials": {"iron": 2000, "coal": 1500, "copper": 600}, "power": 5}, ["+۲٬۰۰۰ تن آهن", "+۱٬۵۰۰ تن زغال‌سنگ", "+۶۰۰ تن مس", "+۵ قدرت سیاسی"],
                      "War economy", any_of=["steel_works", "civil_markets"], year=1937),
    "arms_programme": _f("industry", 4, 5, "برنامهٔ تسلیحاتی ملی", "بودجهٔ ویژه برای کارخانه‌های نظامی.", 12,
                         {"money": 80000, "buildings": {"mine_copper": 1}}, ["+۸۰٬۰۰۰ دلار", "+۱ معدن مس رایگان"], "Willow Run",
                         ["war_economy"], year=1938),

    # ---------------- علم و پژوهش ----------------
    "education": _f("science", 8, 0, "گسترش آموزش", "مدرسه و دانشگاه برای نسل تازه.", 6,
                    {"power": 6, "money": 5000}, ["+۶ قدرت سیاسی", "+۵٬۰۰۰ دلار"], "Max Planck Institute"),
    "research": _f("science", 8, 1, "پشتیبانی از پژوهش", "بودجهٔ دولتی برای آزمایشگاه‌ها.", 10,
                   {"research_slot": 1}, ["+۱ ظرفیت پژوهش هم‌زمان"], "Solvay Conference", ["education"]),
    "technical_institutes": _f("science", 7, 2, "مؤسسه‌های فنی", "مهندسان برای توپخانه و تانک.", 10,
                               {"research_bonus": {"infantry": 15, "artillery": 15, "armor": 10}}, ["پژوهش پیاده‌نظام و توپخانه ۱۵٪ سریع‌تر", "پژوهش زرهی ۱۰٪ سریع‌تر"],
                               "Prussian Military Academy", ["research"]),
    "aeronautics_lab": _f("science", 8, 2, "آزمایشگاه هوانوردی", "تونل باد و موتورهای پیشرفته.", 10,
                          {"research_bonus": {"air": 20}}, ["پژوهش هوایی ۲۰٪ سریع‌تر"], "Wind tunnel", ["research"]),
    "naval_institute": _f("science", 9, 2, "مؤسسهٔ مهندسی دریایی", "طراحی بدنه و پیشرانهٔ کشتی.", 10,
                          {"research_bonus": {"naval": 20}}, ["پژوهش دریایی ۲۰٪ سریع‌تر"], "Battle of the Atlantic", ["research"]),
    "electronics_bureau": _f("science", 7, 3, "دفتر الکترونیک", "لامپ خلأ، رادار و رمزنگاری.", 12,
                             {"research_bonus": {"electronics": 20}}, ["پژوهش الکترونیک و موشک ۲۰٪ سریع‌تر"], "Vacuum tube",
                             ["technical_institutes"], year=1936),
    "atomic_council": _f("science", 8, 3, "شورای اتمی", "گردآوری فیزیک‌دانان برای شکافت هسته.", 12,
                         {"research_bonus": {"nuclear": 25}, "materials": {"uranium": 20}}, ["پژوهش هسته‌ای ۲۵٪ سریع‌تر", "+۲۰ کیلوگرم اورانیوم"],
                         "Enrico Fermi", ["research"], year=1938),
    "rocket_society": _f("science", 9, 3, "انجمن موشکی", "حمایت از پیشگامان موشک‌سازی.", 12,
                         {"research_bonus": {"electronics": 10, "artillery": 10}}, ["پژوهش موشک و توپخانه ۱۰٪ سریع‌تر"], "Robert H. Goddard",
                         ["naval_institute"], year=1937),
    "scientific_mobilization": _f("science", 8, 4, "بسیج علمی", "همهٔ دانشمندان کشور در خدمت دفاع ملی.", 14,
                                  {"research_slot": 1}, ["+۱ ظرفیت پژوهش هم‌زمان"], "Office of Scientific Research and Development",
                                  any_of=["electronics_bureau", "atomic_council", "rocket_society"], year=1939),

    # ---------------- ارتش ----------------
    "army_reform": _f("army", 11, 0, "اصلاحات ارتش", "سازمان‌دهی دوبارهٔ لشکرها و ستاد کل.", 6,
                      {"power": 5, "research_bonus": {"infantry": 10}}, ["+۵ قدرت سیاسی", "پژوهش پیاده‌نظام ۱۰٪ سریع‌تر"], "Heinz Guderian"),
    "mobile_warfare": _f("army", 10, 1, "جنگ متحرک", "تانک و پیاده‌نظام موتوری؛ ضربهٔ سریع و عمیق.", 10,
                         {"research_bonus": {"armor": 25}}, ["پژوهش زرهی ۲۵٪ سریع‌تر"], "Blitzkrieg",
                         ["army_reform"], exclusive=["superior_firepower", "mass_assault"]),
    "superior_firepower": _f("army", 11, 1, "برتری آتش", "توپخانهٔ سنگین پیش از هر حمله.", 10,
                             {"research_bonus": {"artillery": 25}}, ["پژوهش توپخانه ۲۵٪ سریع‌تر"], "Artillery",
                             ["army_reform"], exclusive=["mobile_warfare", "mass_assault"]),
    "mass_assault": _f("army", 12, 1, "حملهٔ گسترده", "جمعیت بزرگ و عمق راهبردی.", 10,
                       {"research_bonus": {"infantry": 25}, "food": 4000}, ["پژوهش پیاده‌نظام ۲۵٪ سریع‌تر", "+۴٬۰۰۰ غذا"], "Mikhail Tukhachevsky",
                       ["army_reform"], exclusive=["mobile_warfare", "superior_firepower"]),
    "war_college": _f("army", 11, 2, "دانشکدهٔ جنگ", "تربیت افسران ستاد برای جنگ مدرن.", 12,
                      {"power": 10, "money": 20000}, ["+۱۰ قدرت سیاسی", "+۲۰٬۰۰۰ دلار"], "Prussian Military Academy",
                      any_of=["mobile_warfare", "superior_firepower", "mass_assault"]),
    "motorized_logistics": _f("army", 10, 3, "لجستیک موتوری", "کامیون و راه‌آهن برای پشتیبانی جبهه.", 12,
                              {"materials": {"rubber": 300}, "oil": 3000}, ["+۳۰۰ تن لاستیک", "+۳٬۰۰۰ بشکه نفت"], "Red Ball Express",
                              ["war_college"], year=1936),
    "fortifications": _f("army", 12, 3, "خطوط دفاعی", "استحکامات بتنی در مرزهای کشور.", 12,
                         {"materials": {"iron": 1500}, "satisfaction": 3}, ["+۱٬۵۰۰ تن آهن", "+۳٪ رضایت عمومی"], "Maginot Line",
                         ["war_college"]),
    "special_forces": _f("army", 11, 4, "نیروهای ویژه", "چتربازان، کوهستانی‌ها و تکاوران.", 14,
                         {"power": 10, "research_bonus": {"infantry": 10}}, ["+۱۰ قدرت سیاسی", "پژوهش پیاده‌نظام ۱۰٪ سریع‌تر"], "Paratrooper",
                         any_of=["motorized_logistics", "fortifications"], year=1939),

    # ---------------- هوایی و دریایی ----------------
    "air_ministry": _f("airnavy", 14, 0, "وزارت هوانوردی", "نیروی هوایی مستقل از ارتش.", 6,
                       {"research_bonus": {"air": 10}}, ["پژوهش هوایی ۱۰٪ سریع‌تر"], "Battle of Britain"),
    "fighter_programme": _f("airnavy", 14, 1, "برنامهٔ جنگنده", "جنگنده‌های تک‌بالهٔ مدرن.", 10,
                            {"research_bonus": {"air": 15}, "materials": {"bauxite": 400}}, ["پژوهش هوایی ۱۵٪ سریع‌تر", "+۴۰۰ تن بوکسیت"], "Supermarine Spitfire",
                            ["air_ministry"]),
    "bomber_command": _f("airnavy", 14, 2, "فرماندهی بمب‌افکن", "بمباران راهبردی صنایع دشمن.", 12,
                         {"materials": {"bauxite": 600, "copper": 300}, "money": 20000}, ["+۶۰۰ تن بوکسیت", "+۳۰۰ تن مس", "+۲۰٬۰۰۰ دلار"], "Heinkel He 111",
                         ["fighter_programme"], year=1937),
    "naval_programme": _f("airnavy", 16, 0, "برنامهٔ دریایی", "بودجهٔ کشتی‌سازی و پایگاه‌های ساحلی.", 6,
                          {"research_bonus": {"naval": 10}}, ["پژوهش دریایی ۱۰٪ سریع‌تر"], "Naval base"),
    "shipyards": _f("airnavy", 16, 1, "کارخانه‌های کشتی‌سازی", "حوضچه‌های خشک تازه.", 10,
                    {"materials": {"iron": 2500, "chromium": 200}}, ["+۲٬۵۰۰ تن آهن", "+۲۰۰ تن کروم"], "HMS Dreadnought (1906)", ["naval_programme"]),
    "carrier_doctrine": _f("airnavy", 15, 2, "دکترین ناو هواپیمابر", "هواپیما نیروی ضربتی اصلی ناوگان است.", 12,
                           {"research_bonus": {"naval": 20, "air": 10}}, ["پژوهش دریایی ۲۰٪ سریع‌تر", "پژوهش هوایی ۱۰٪ سریع‌تر"], "USS Enterprise (CV-6)",
                           ["shipyards"], exclusive=["battleship_doctrine", "submarine_doctrine"], year=1937),
    "battleship_doctrine": _f("airnavy", 16, 2, "دکترین ناو جنگی", "توپ‌های سنگین بر دریا فرمان می‌رانند.", 12,
                              {"research_bonus": {"naval": 25}}, ["پژوهش دریایی ۲۵٪ سریع‌تر"], "Bismarck-class battleship",
                              ["shipyards"], exclusive=["carrier_doctrine", "submarine_doctrine"]),
    "submarine_doctrine": _f("airnavy", 17, 2, "جنگ زیردریایی", "قطع خطوط تدارکاتی دشمن با گلهٔ گرگ‌ها.", 12,
                             {"research_bonus": {"naval": 15}, "materials": {"iron": 1000}}, ["پژوهش دریایی ۱۵٪ سریع‌تر", "+۱٬۰۰۰ تن آهن"], "Type VII submarine",
                             ["shipyards"], exclusive=["carrier_doctrine", "battleship_doctrine"]),
    "combined_operations": _f("airnavy", 15, 3, "عملیات مشترک", "هماهنگی هوا و دریا برای عملیات آبی-خاکی.", 14,
                              {"power": 10, "oil": 4000}, ["+۱۰ قدرت سیاسی", "+۴٬۰۰۰ بشکه نفت"], "Amphibious warfare",
                              ["bomber_command"], any_of=["carrier_doctrine", "battleship_doctrine", "submarine_doctrine"], year=1939),

    # ---------------- جامعه و رفاه ----------------
    "public_services": _f("society", 19, 0, "بهبود خدمات عمومی", "بیمارستان، آب لوله‌کشی و برق برای شهرها.", 6,
                          {"satisfaction": 4}, ["+۴٪ رضایت عمومی"], "Civilian Conservation Corps"),
    "agricultural_reform": _f("society", 18, 1, "اصلاحات ارضی", "تراکتور، کود شیمیایی و مزرعهٔ صنعتی.", 8,
                              {"buildings": {"farm_l": 1}, "food": 3000}, ["+۱ مزرعهٔ صنعتی رایگان", "+۳٬۰۰۰ غذا"], "Collective farming",
                              ["public_services"]),
    "social_compact": _f("society", 20, 1, "پیمان اجتماعی", "توافق کارگر، کارفرما و دولت.", 8,
                         {"satisfaction": 6}, ["+۶٪ رضایت عمومی"], "Rosie the Riveter", ["public_services"]),
    "public_health": _f("society", 18, 2, "بهداشت همگانی", "واکسیناسیون و درمان رایگان.", 10,
                        {"satisfaction": 5, "food": 2000}, ["+۵٪ رضایت عمومی", "+۲٬۰۰۰ غذا"], "Iron lung", ["agricultural_reform"]),
    "national_sport": _f("society", 20, 2, "ورزش ملی", "ورزشگاه و بازی‌های ملی برای روحیهٔ مردم.", 10,
                         {"buildings": {"stadium": 1}, "satisfaction": 3}, ["+۱ مجموعهٔ ورزشی رایگان", "+۳٪ رضایت عمومی"], "Jesse Owens",
                         ["social_compact"]),
    "home_front": _f("society", 19, 3, "جبههٔ داخلی", "جیره‌بندی منظم و مشارکت همه در تلاش ملی.", 12,
                     {"satisfaction": 6, "food": 5000, "power": 5}, ["+۶٪ رضایت عمومی", "+۵٬۰۰۰ غذا", "+۵ قدرت سیاسی"], "Rationing in the United Kingdom",
                     ["public_health", "national_sport"], year=1938),
}


def focus_state(player):
    state = player.setdefault("national_focus", {"completed": [], "active": None})
    if not isinstance(state, dict):
        state = {"completed": [], "active": None}
        player["national_focus"] = state
    if not isinstance(state.get("completed"), list):
        state["completed"] = []
    return state


def blocked_by_exclusive(focus_id, completed, active_id=None):
    taken = set(completed or [])
    if active_id:
        taken.add(active_id)
    return [x for x in NATIONAL_FOCUS_DEFS[focus_id]["exclusive"] if x in taken]


def research_bonus(player, branch):
    """درصد کاهش زمان پژوهش یک شاخه از فوکوس‌های تکمیل‌شده (حداکثر ۶۰٪)."""
    done = ((player or {}).get("national_focus") or {}).get("completed") or []
    pct = sum(int((NATIONAL_FOCUS_DEFS.get(f, {}).get("reward", {}).get("research_bonus") or {}).get(branch, 0)) for f in done)
    try:
        from government import government_effects
        pct += int(round(government_effects(player).get("research_pct", 0)))
    except Exception:
        pass
    return max(0, min(60, pct))


def focus_research_slots(player):
    done = ((player or {}).get("national_focus") or {}).get("completed") or []
    return sum(int(NATIONAL_FOCUS_DEFS.get(f, {}).get("reward", {}).get("research_slot", 0)) for f in done)


def apply_focus_reward(player, reward, safe_int, safe_float):
    for key, amount in reward.items():
        if key == "satisfaction":
            player[key] = max(0, min(100, safe_float(player.get(key)) + amount))
        elif key in ("power",):
            player[key] = max(0, min(250, safe_float(player.get(key)) + amount))
        elif key in ("money", "food", "oil"):
            player[key] = max(0, safe_int(player.get(key)) + amount)
        elif key == "materials":
            mats = player.setdefault("materials", {})
            for res, n in amount.items():
                mats[res] = safe_int(mats.get(res)) + int(n)
        elif key == "buildings":
            b = player.setdefault("buildings", {})
            for bk, n in amount.items():
                b[bk] = safe_int(b.get(bk)) + int(n)
        elif key == "party_popularity":
            bonuses = player.setdefault("party_popularity_bonus", {})
            for ideology, points in amount.items():
                if ideology in ("democracy", "fascism", "communism"):
                    bonuses[ideology] = safe_int(bonuses.get(ideology)) + int(points)
        # research_bonus / research_slot are read live from the completed list.


def advance_national_focus(player, safe_int, safe_float):
    if not player or not player.get("c"):
        return False
    state = focus_state(player)
    active = state.get("active")
    if not isinstance(active, dict):
        return False
    focus_id = str(active.get("id") or "")
    definition = NATIONAL_FOCUS_DEFS.get(focus_id)
    if not definition:
        state["active"] = None
        return True
    started = safe_int(active.get("started_at"))
    if not started or time.time() - started < definition["hours"] * 3600:
        return False
    completed = state["completed"]
    if focus_id not in completed:
        completed.append(focus_id)
        apply_focus_reward(player, definition["reward"], safe_int, safe_float)
    state["active"] = None
    state["last_completed"] = focus_id
    return True


def national_focus_action(player, body, current_year, safe_int, safe_float, action="national_focus"):
    advance_national_focus(player, safe_int, safe_float)
    state = focus_state(player)
    completed = state["completed"]
    if action == "national_focus_cancel":
        if not state.get("active"):
            return "فوکوس فعالی برای لغو وجود ندارد."
        state["active"] = None
        return None
    if state.get("active"):
        return "در حال حاضر یک فوکوس ملی در حال اجراست؛ صبر کنید تمام شود یا آن را لغو کنید."
    focus_id = str(body.get("focus_id") or "")
    d = NATIONAL_FOCUS_DEFS.get(focus_id)
    if not d:
        return "فوکوس ملی انتخاب‌شده معتبر نیست."
    if focus_id in completed:
        return "این فوکوس قبلاً تکمیل شده است."
    if blocked_by_exclusive(focus_id, completed):
        return "این مسیر با فوکوسی که قبلاً انتخاب کرده‌اید ناسازگار است."
    missing = [NATIONAL_FOCUS_DEFS[p]["title"] for p in d["prereqs"] if p not in completed]
    if missing:
        return "ابتدا پیش‌نیاز را تکمیل کنید: " + "، ".join(missing)
    if d["any_of"] and not any(p in completed for p in d["any_of"]):
        return "ابتدا یکی از این فوکوس‌ها را تکمیل کنید: " + "، ".join(NATIONAL_FOCUS_DEFS[p]["title"] for p in d["any_of"])
    if d["year"] and current_year < d["year"]:
        return "این فوکوس زودتر از سال " + str(d["year"]) + " در دسترس نیست."
    state["active"] = {"id": focus_id, "started_at": int(time.time()), "finish_at": int(time.time()) + d["hours"] * 3600}
    return None


def focus_tree_payload():
    focuses = [dict(v, id=k) for k, v in NATIONAL_FOCUS_DEFS.items()]
    return {"branches": FOCUS_BRANCHES, "focuses": focuses}
