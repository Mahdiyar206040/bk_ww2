# -*- coding: utf-8 -*-
"""Burnt Kingdoms WW2 - هیئت دولت و انتخابات (الهام‌گرفته از HOI4).

هیئت دولت
    هر کشور پنج کرسی وزارت دارد. برای هر کرسی می‌توان یکی از نامزدها را با قدرت
    سیاسی منصوب کرد؛ اثر وزیر تا زمانی که در کابینه است دائمی است. چهره‌های واقعی
    برای قدرت‌های اصلی آن دوره تعریف شده‌اند و بقیهٔ کشورها مشاوران عمومی دارند.
    با تغییر نوع حکومت (انقلاب) کابینه منحل می‌شود.

انتخابات
    هر کشوری که حکومتش دموکراسی است (از ابتدا یا پس از انقلاب) هر دو سال بازی
    انتخابات دارد. نظرسنجی‌ها هر روز کمی جابه‌جا می‌شوند؛ بازیکن از یک نامزد حمایت
    می‌کند و با کمپین شانس او را بالا می‌برد. برندهٔ انتخابات یک «برنامهٔ دولت»
    می‌آورد که تا انتخابات بعدی اثر دارد.

اثرها (همه جمع‌پذیر):
    income_pct          درصد درآمد روزانهٔ پول
    resource_pct        درصد تولید روزانهٔ معادن و نفت
    power_daily         قدرت سیاسی اضافهٔ روزانه
    satisfaction_daily  رضایت عمومی اضافهٔ روزانه
    manpower_pct        درصد نیروی انسانی روزانه
    research_pct        درصد کاهش زمان همهٔ پژوهش‌ها
"""
import hashlib
from crises import crisis_effects
from regimes import regime_effects
import random
import time

EFFECT_KEYS = ("income_pct", "resource_pct", "power_daily", "satisfaction_daily", "manpower_pct", "research_pct")
EFFECT_LABELS = {
    "income_pct": "درآمد روزانه", "resource_pct": "تولید معادن و نفت", "power_daily": "قدرت سیاسی روزانه",
    "satisfaction_daily": "رضایت عمومی روزانه", "manpower_pct": "نیروی انسانی روزانه", "research_pct": "سرعت پژوهش",
}
EFFECT_CAPS = {"income_pct": 30, "resource_pct": 35, "power_daily": 4, "satisfaction_daily": 3, "manpower_pct": 30, "research_pct": 25}

CABINET_ROLES = [
    {"id": "economy", "fa": "وزیر اقتصاد", "desc": "دارایی، بودجه و صنایع کشور"},
    {"id": "foreign", "fa": "وزیر امور خارجه", "desc": "دیپلماسی، تجارت خارجی و اعتبار بین‌المللی"},
    {"id": "security", "fa": "وزیر کشور و امنیت", "desc": "نظم داخلی، پلیس و ثبات سیاسی"},
    {"id": "science", "fa": "مشاور علمی", "desc": "دانشگاه‌ها، آزمایشگاه‌ها و برنامه‌های پژوهشی"},
    {"id": "military", "fa": "رئیس ستاد ارتش", "desc": "سازماندهی نیروها، سربازگیری و آموزش"},
]
ROLE_IDS = [r["id"] for r in CABINET_ROLES]
DISMISS_COOLDOWN = 6 * 3600


def _m(name_fa, name_en, title, cost, effects, wiki=""):
    return {"name_fa": name_fa, "name_en": name_en, "title": title, "cost": cost, "effects": effects, "wiki": wiki or name_en}


# Generic advisors available to every country (HOI4-style archetypes).
GENERIC_MINISTERS = {
    "economy": [
        _m("تکنوکرات مالی", "Financial Technocrat", "انضباط بودجه و مالیات منظم", 50, {"income_pct": 6}),
        _m("صنعت‌گرای دولتی", "State Industrialist", "سرمایه‌گذاری دولتی در معادن", 55, {"resource_pct": 10}),
        _m("اقتصاددان رفاه", "Welfare Economist", "هزینهٔ عمومی برای رفاه مردم", 50, {"income_pct": 2, "satisfaction_daily": 0.5}),
    ],
    "foreign": [
        _m("دیپلمات کارکشته", "Veteran Diplomat", "روابط پایدار و نفوذ در پایتخت‌ها", 50, {"power_daily": 1}),
        _m("مذاکره‌کنندهٔ تجاری", "Trade Negotiator", "قراردادهای تجاری سودآور", 50, {"income_pct": 4}),
        _m("سیاستمدار کاریزماتیک", "Charismatic Statesman", "چهرهٔ محبوب داخل و خارج", 55, {"power_daily": 0.5, "satisfaction_daily": 0.3}),
    ],
    "security": [
        _m("مدیر آرام و کارآمد", "Silent Workhorse", "دستگاه اداری بی‌حاشیه", 50, {"power_daily": 1}),
        _m("رئیس پلیس سخت‌گیر", "Iron-Fisted Police Chief", "سرکوب ناآرامی‌ها، هزینهٔ اجتماعی", 45, {"power_daily": 1.5, "satisfaction_daily": -0.3}),
        _m("اصلاح‌طلب اجتماعی", "Social Reformer", "آرام کردن جامعه با اصلاحات", 50, {"satisfaction_daily": 0.6}),
    ],
    "science": [
        _m("رئیس دانشگاه ملی", "University Rector", "گسترش آموزش عالی", 55, {"research_pct": 6}),
        _m("مهندس ارشد صنایع", "Chief Engineer", "پیوند پژوهش و صنعت", 55, {"research_pct": 3, "resource_pct": 4}),
        _m("دانشمند جوان پرانرژی", "Young Scientist", "ایده‌های تازه، کم‌هزینه", 40, {"research_pct": 4}),
    ],
    "military": [
        _m("افسر سربازگیری", "Recruitment Officer", "بسیج جوانان برای ارتش", 50, {"manpower_pct": 10}),
        _m("نظریه‌پرداز نظامی", "Military Theorist", "دکترین مدرن و پژوهش نظامی", 55, {"research_pct": 3, "manpower_pct": 4}),
        _m("ژنرال محبوب مردم", "Popular General", "قهرمان جنگ قبلی، محبوب مردم", 55, {"manpower_pct": 5, "satisfaction_daily": 0.3}),
    ],
}

# Historical figures of the 1930s for the major countries.
HISTORICAL_MINISTERS = {
    "DE": {
        "economy": [_m("یالمار شاخت", "Hjalmar Schacht", "رئیس رایش‌بانک و وزیر اقتصاد", 75, {"income_pct": 9, "resource_pct": 3}),
                    _m("والتر فونک", "Walther Funk", "وزیر اقتصاد رایش", 60, {"resource_pct": 10})],
        "foreign": [_m("کنستانتین فون نویرات", "Konstantin von Neurath", "وزیر امور خارجه", 65, {"power_daily": 1.2, "income_pct": 2}),
                    _m("یوآخیم فون ریبنتروپ", "Joachim von Ribbentrop", "سفیر و وزیر امور خارجه", 60, {"power_daily": 1.6})],
        "security": [_m("ویلهلم فریک", "Wilhelm Frick", "وزیر کشور رایش", 60, {"power_daily": 1.4}),
                     _m("هاینریش هیملر", "Heinrich Himmler", "رئیس پلیس آلمان", 65, {"power_daily": 2, "satisfaction_daily": -0.4})],
        "science": [_m("فریتس تات", "Fritz Todt", "بازرس کل راه‌ها و مهندس ارشد", 70, {"research_pct": 4, "resource_pct": 6}),
                    _m("ورنر هایزنبرگ", "Werner Heisenberg", "فیزیکدان، برندهٔ نوبل", 75, {"research_pct": 9})],
        "military": [_m("ورنر فون بلومبرگ", "Werner von Blomberg", "وزیر جنگ", 65, {"manpower_pct": 12}),
                     _m("لودویگ بک", "Ludwig Beck", "رئیس ستاد ارتش", 70, {"manpower_pct": 6, "research_pct": 4})],
    },
    "IT": {
        "economy": [_m("گیدو یونگ", "Guido Jung", "وزیر دارایی", 60, {"income_pct": 7}),
                    _m("پائولو تائون دی روول", "Paolo Thaon di Revel", "وزیر دارایی", 60, {"income_pct": 4, "resource_pct": 5})],
        "foreign": [_m("گالئاتسو چانو", "Galeazzo Ciano", "وزیر امور خارجه", 65, {"power_daily": 1.4}),
                    _m("فولویو سوویچ", "Fulvio Suvich", "معاون وزارت خارجه", 50, {"power_daily": 0.8, "income_pct": 2})],
        "security": [_m("آرتورو بوکینی", "Arturo Bocchini", "رئیس پلیس و OVRA", 65, {"power_daily": 1.8, "satisfaction_daily": -0.3}),
                     _m("گیدو بوفارینی گیدی", "Guido Buffarini Guidi", "معاون وزارت کشور", 55, {"power_daily": 1.1})],
        "science": [_m("گولیلمو مارکونی", "Guglielmo Marconi", "رئیس شورای ملی پژوهش", 75, {"research_pct": 9}),
                    _m("انریکو فرمی", "Enrico Fermi", "فیزیکدان، برندهٔ نوبل", 75, {"research_pct": 8, "resource_pct": 2})],
        "military": [_m("پیترو بادولیو", "Pietro Badoglio", "رئیس ستاد کل", 65, {"manpower_pct": 11}),
                     _m("رودولفو گراتسیانی", "Rodolfo Graziani", "مارشال ارتش", 60, {"manpower_pct": 9, "power_daily": 0.4})],
    },
    "JP": {
        "economy": [_m("کورکیو تاکاهاشی", "Takahashi Korekiyo", "وزیر دارایی", 75, {"income_pct": 10}),
                    _m("ایچی بابا", "Baba Eiichi", "وزیر دارایی", 60, {"resource_pct": 9})],
        "foreign": [_m("کوکی هیروتا", "Kōki Hirota", "وزیر امور خارجه", 65, {"power_daily": 1.2, "income_pct": 2}),
                    _m("یوسوکه ماتسوئوکا", "Yōsuke Matsuoka", "دیپلمات و وزیر خارجه", 60, {"power_daily": 1.6})],
        "security": [_m("فومیو گوتو", "Fumio Gotō", "وزیر کشور", 55, {"power_daily": 1.2}),
                     _m("کی‌ایچیرو هیرانوما", "Kiichirō Hiranuma", "رئیس شورای خصوصی", 60, {"power_daily": 1.6, "satisfaction_daily": -0.2})],
        "science": [_m("هانتارو ناگائوکا", "Hantaro Nagaoka", "فیزیکدان، رئیس دانشگاه اوساکا", 70, {"research_pct": 8}),
                    _m("یوشیو نیشینا", "Yoshio Nishina", "پدر فیزیک نوین ژاپن", 75, {"research_pct": 9})],
        "military": [_m("سادائو آراکی", "Sadao Araki", "وزیر جنگ", 60, {"manpower_pct": 10, "power_daily": 0.3}),
                     _m("هاجیمه سوگیاما", "Hajime Sugiyama", "رئیس ستاد ارتش", 65, {"manpower_pct": 12})],
    },
    "GB": {
        "economy": [_m("نویل چمبرلین", "Neville Chamberlain", "وزیر دارایی (چانسلر)", 70, {"income_pct": 9}),
                    _m("جان مینارد کینز", "John Maynard Keynes", "اقتصاددان و مشاور خزانه‌داری", 75, {"income_pct": 6, "satisfaction_daily": 0.4})],
        "foreign": [_m("آنتونی ایدن", "Anthony Eden", "وزیر امور خارجه", 65, {"power_daily": 1.3, "satisfaction_daily": 0.2}),
                    _m("ساموئل هور", "Samuel Hoare", "وزیر امور خارجه", 55, {"power_daily": 1.1})],
        "security": [_m("جان سایمون", "John Simon", "وزیر کشور", 55, {"power_daily": 1.1}),
                     _m("ورنون کل", "Vernon Kell", "مدیر MI5", 60, {"power_daily": 1.4})],
        "science": [_m("هنری تیزارد", "Henry Tizard", "رئیس کمیتهٔ علمی دفاع هوایی", 75, {"research_pct": 9}),
                    _m("ارنست رادرفورد", "Ernest Rutherford", "فیزیکدان، برندهٔ نوبل", 75, {"research_pct": 8, "resource_pct": 2})],
        "military": [_m("آرچیبالد مونتگومری-ماسینگبرد", "Archibald Montgomery-Massingberd", "رئیس ستاد امپراتوری", 60, {"manpower_pct": 10}),
                     _m("ادموند آیرونساید", "Edmund Ironside", "رئیس ستاد امپراتوری", 65, {"manpower_pct": 8, "research_pct": 3})],
    },
    "FR": {
        "economy": [_m("پل رنو", "Paul Reynaud", "وزیر دارایی", 70, {"income_pct": 9}),
                    _m("ونسان اوریول", "Vincent Auriol", "وزیر دارایی جبههٔ مردمی", 60, {"income_pct": 4, "satisfaction_daily": 0.5})],
        "foreign": [_m("لویی بارتو", "Louis Barthou", "وزیر امور خارجه", 65, {"power_daily": 1.4}),
                    _m("پیر لاوال", "Pierre Laval", "وزیر امور خارجه", 55, {"power_daily": 1, "income_pct": 2})],
        "security": [_m("آلبر سارو", "Albert Sarraut", "وزیر کشور", 55, {"power_daily": 1.1}),
                     _m("مارکس دورموا", "Marx Dormoy", "وزیر کشور", 55, {"power_daily": 0.6, "satisfaction_daily": 0.4})],
        "science": [_m("ژان پرن", "Jean Perrin", "بنیان‌گذار CNRS، برندهٔ نوبل", 75, {"research_pct": 9}),
                    _m("ایرن ژولیو-کوری", "Irène Joliot-Curie", "معاون وزیر پژوهش، برندهٔ نوبل", 75, {"research_pct": 8, "satisfaction_daily": 0.2})],
        "military": [_m("موریس گاملن", "Maurice Gamelin", "رئیس ستاد کل", 60, {"manpower_pct": 10}),
                     _m("ماکسیم وگان", "Maxime Weygand", "فرمانده کل ارتش", 60, {"manpower_pct": 8, "power_daily": 0.4})],
    },
    "US": {
        "economy": [_m("هنری مورگنتاو", "Henry Morgenthau Jr.", "وزیر خزانه‌داری", 70, {"income_pct": 9}),
                    _m("هری هاپکینز", "Harry Hopkins", "مدیر طرح‌های نیودیل", 65, {"income_pct": 4, "satisfaction_daily": 0.6})],
        "foreign": [_m("کوردل هال", "Cordell Hull", "وزیر امور خارجه", 65, {"income_pct": 4, "power_daily": 0.8}),
                    _m("سامنر ولز", "Sumner Welles", "معاون وزیر خارجه", 55, {"power_daily": 1.2})],
        "security": [_m("جی. ادگار هوور", "J. Edgar Hoover", "رئیس FBI", 65, {"power_daily": 1.6}),
                     _m("هومر کامینگز", "Homer Cummings", "دادستان کل", 55, {"power_daily": 0.8, "satisfaction_daily": 0.3})],
        "science": [_m("ونیوار بوش", "Vannevar Bush", "رئیس مؤسسهٔ کارنگی", 75, {"research_pct": 10}),
                    _m("کارل کامپتون", "Karl Compton", "رئیس MIT", 70, {"research_pct": 8})],
        "military": [_m("داگلاس مک‌آرتور", "Douglas MacArthur", "رئیس ستاد ارتش", 65, {"manpower_pct": 10, "satisfaction_daily": 0.2}),
                     _m("جورج مارشال", "George C. Marshall", "رئیس ستاد ارتش", 75, {"manpower_pct": 12, "research_pct": 2})],
    },
    "SU": {
        "economy": [_m("والریان کوی‌بیشف", "Valerian Kuybyshev", "رئیس گاس‌پلان", 65, {"resource_pct": 12}),
                    _m("نیکلای وزنسنسکی", "Nikolai Voznesensky", "رئیس گاس‌پلان", 65, {"resource_pct": 8, "income_pct": 4})],
        "foreign": [_m("ماکسیم لیتوینوف", "Maxim Litvinov", "کمیسر امور خارجه", 65, {"power_daily": 1.2, "income_pct": 2}),
                    _m("ویاچسلاو مولوتوف", "Vyacheslav Molotov", "کمیسر امور خارجه", 65, {"power_daily": 1.6})],
        "security": [_m("گنریخ یاگودا", "Genrikh Yagoda", "رئیس NKVD", 60, {"power_daily": 1.6, "satisfaction_daily": -0.4}),
                     _m("لاورنتی بریا", "Lavrentiy Beria", "رئیس NKVD", 65, {"power_daily": 2, "satisfaction_daily": -0.5})],
        "science": [_m("آبرام یوفه", "Abram Ioffe", "پدر فیزیک شوروی", 70, {"research_pct": 8}),
                    _m("پیوتر کاپیتسا", "Pyotr Kapitsa", "فیزیکدان، مؤسسهٔ مسائل فیزیک", 75, {"research_pct": 9})],
        "military": [_m("میخائیل توخاچفسکی", "Mikhail Tukhachevsky", "مارشال و نظریه‌پرداز", 70, {"manpower_pct": 8, "research_pct": 5}),
                     _m("کلیمنت وروشیلوف", "Kliment Voroshilov", "کمیسر دفاع", 60, {"manpower_pct": 13})],
    },
    "CN": {
        "economy": [_m("کونگ شیانگ‌شی", "H. H. Kung", "وزیر دارایی", 65, {"income_pct": 8}),
                    _m("سونگ زی‌ون", "T. V. Soong", "وزیر دارایی", 65, {"income_pct": 6, "resource_pct": 3})],
        "foreign": [_m("ولینگتون کو", "Wellington Koo", "دیپلمات ارشد", 65, {"power_daily": 1.3}),
                    _m("وانگ چونگ‌هوی", "Wang Chonghui", "وزیر امور خارجه", 55, {"power_daily": 1})],
        "security": [_m("دای لی", "Dai Li", "رئیس سرویس اطلاعات", 60, {"power_daily": 1.6, "satisfaction_daily": -0.3}),
                     _m("چن لی‌فو", "Chen Lifu", "رهبر جناح CC", 55, {"power_daily": 1.2})],
        "science": [_m("تسای یوان‌پی", "Cai Yuanpei", "رئیس آکادمیا سینیکا", 70, {"research_pct": 8}),
                    _m("ونگ ون‌هائو", "Weng Wenhao", "زمین‌شناس و وزیر اقتصاد", 65, {"research_pct": 4, "resource_pct": 6})],
        "military": [_m("هه یینگ‌چین", "He Yingqin", "وزیر جنگ", 60, {"manpower_pct": 12}),
                     _m("بای چونگ‌شی", "Bai Chongxi", "رئیس ستاد کل", 65, {"manpower_pct": 9, "research_pct": 2})],
    },
    "IR": {
        "economy": [_m("علی‌اکبر داور", "Ali-Akbar Davar", "وزیر دارایی", 70, {"income_pct": 9}),
                    _m("محمود جم", "Mahmoud Jam", "نخست‌وزیر و مدیر دولت", 60, {"income_pct": 5, "power_daily": 0.4})],
        "foreign": [_m("باقر کاظمی", "Bagher Kazemi", "وزیر امور خارجه", 55, {"power_daily": 1.1}),
                    _m("محمدعلی فروغی", "Mohammad-Ali Foroughi", "سیاستمدار و دیپلمات", 65, {"power_daily": 1, "satisfaction_daily": 0.3})],
        "security": [_m("محمدحسین آیرم", "Mohammad-Hossein Ayrom", "رئیس شهربانی", 60, {"power_daily": 1.6, "satisfaction_daily": -0.3}),
                     _m("رکن‌الدین مختاری", "Rokneddin Mokhtari", "رئیس شهربانی", 55, {"power_daily": 1.2})],
        "science": [_m("علی‌اصغر حکمت", "Ali-Asghar Hekmat", "وزیر معارف، بنیان‌گذار دانشگاه تهران", 70, {"research_pct": 8}),
                    _m("عیسی صدیق", "Issa Sadiq", "رئیس دانشسرای عالی", 60, {"research_pct": 6, "satisfaction_daily": 0.2})],
        "military": [_m("احمد امیراحمدی", "Ahmad Amir-Ahmadi", "سپهبد ارتش", 60, {"manpower_pct": 11}),
                     _m("فضل‌الله زاهدی", "Fazlollah Zahedi", "سرلشکر ارتش", 55, {"manpower_pct": 8, "power_daily": 0.3})],
    },
    "TR": {
        "economy": [_m("جلال بایار", "Celal Bayar", "وزیر اقتصاد", 70, {"income_pct": 7, "resource_pct": 5}),
                    _m("فواد آغرالی", "Fuat Ağralı", "وزیر دارایی", 55, {"income_pct": 6})],
        "foreign": [_m("توفیق رشدی آراس", "Tevfik Rüştü Aras", "وزیر امور خارجه", 65, {"power_daily": 1.3}),
                    _m("شکرو ساراج‌اوغلو", "Şükrü Saracoğlu", "وزیر امور خارجه", 60, {"power_daily": 1, "income_pct": 2})],
        "security": [_m("شکرو کایا", "Şükrü Kaya", "وزیر کشور", 60, {"power_daily": 1.4})],
        "science": [_m("حسن علی یوجل", "Hasan Âli Yücel", "وزیر فرهنگ و آموزش", 70, {"research_pct": 8, "satisfaction_daily": 0.2})],
        "military": [_m("فوزی چاکماک", "Fevzi Çakmak", "رئیس ستاد کل", 65, {"manpower_pct": 12})],
    },
}


def _country_code(player):
    return str((player or {}).get("c") or "").strip().upper()


def minister_pool(code, role):
    out = []
    for index, m in enumerate(HISTORICAL_MINISTERS.get(code, {}).get(role, [])):
        out.append(dict(m, id=f"{code.lower()}_{role}_{index}", historical=True))
    for index, m in enumerate(GENERIC_MINISTERS.get(role, [])):
        out.append(dict(m, id=f"gen_{role}_{index}", historical=False))
    return out


def find_minister(code, role, minister_id):
    return next((m for m in minister_pool(code, role) if m["id"] == minister_id), None)


def cabinet_state(player, government):
    state = player.get("cabinet")
    if not isinstance(state, dict):
        state = {}
    seats = state.get("seats") if isinstance(state.get("seats"), dict) else {}
    # A change of regime (revolution) dissolves the old cabinet.
    if state.get("government") and state.get("government") != government:
        seats = {}
    state = {"government": government, "seats": seats, "cooldowns": state.get("cooldowns") if isinstance(state.get("cooldowns"), dict) else {}}
    player["cabinet"] = state
    return state


def _sum_effects(target, effects):
    for key, value in (effects or {}).items():
        if key in EFFECT_KEYS:
            target[key] = target.get(key, 0) + float(value)


def government_effects(player, government=None):
    """Total effect of the appointed cabinet plus the elected government's programme."""
    code = _country_code(player)
    total = {key: 0.0 for key in EFFECT_KEYS}
    if not code:
        return total
    cab = (player or {}).get("cabinet") or {}
    seats = cab.get("seats") if isinstance(cab, dict) else None
    if isinstance(seats, dict) and (government is None or cab.get("government") in (None, government)):
        for role, minister_id in seats.items():
            m = find_minister(code, role, minister_id)
            if m:
                _sum_effects(total, m["effects"])
    election = (player or {}).get("election") or {}
    mandate = election.get("mandate") if isinstance(election, dict) else None
    if isinstance(mandate, dict) and (government is None or government == "democracy"):
        _sum_effects(total, mandate.get("effects"))
    if government is None or government == "democracy":
        _sum_effects(total, congress_effects(player))
    _sum_effects(total, crisis_effects(player))
    _sum_effects(total, regime_effects(player, government))
    for key, cap in EFFECT_CAPS.items():
        total[key] = round(max(-cap, min(cap, total[key])), 2)
    return total


def cabinet_action(player, body, action, government, safe_float):
    code = _country_code(player)
    if not code:
        return "ابتدا باید کشور خود را انتخاب کنید."
    state = cabinet_state(player, government)
    role = str(body.get("role") or "").strip()
    if role not in ROLE_IDS:
        return "کرسی وزارت معتبر نیست."
    now = int(time.time())
    if action == "cabinet_dismiss":
        if not state["seats"].get(role):
            return "این کرسی خالی است."
        state["seats"].pop(role, None)
        state["cooldowns"][role] = now + DISMISS_COOLDOWN
        return None
    minister = find_minister(code, role, str(body.get("minister_id") or ""))
    if not minister:
        return "این نامزد برای کشور شما در دسترس نیست."
    if state["seats"].get(role) == minister["id"]:
        return "این وزیر هم‌اکنون در کابینه است."
    ready = int(state["cooldowns"].get(role) or 0)
    if ready > now:
        left = ready - now
        return f"این کرسی تا {left // 3600} ساعت و {(left % 3600) // 60} دقیقهٔ دیگر قابل انتصاب نیست."
    if safe_float(player.get("power")) < minister["cost"]:
        return f"انتصاب این وزیر {minister['cost']} قدرت سیاسی لازم دارد."
    player["power"] = round(safe_float(player.get("power")) - minister["cost"], 2)
    state["seats"][role] = minister["id"]
    return None


def cabinet_payload(player, government):
    code = _country_code(player)
    state = cabinet_state(player, government) if code else {"seats": {}, "cooldowns": {}}
    roles = []
    for role in CABINET_ROLES:
        roles.append({**role, "current": state["seats"].get(role["id"]), "ready_at": int(state["cooldowns"].get(role["id"]) or 0),
                      "candidates": minister_pool(code, role["id"]) if code else []})
    return {"roles": roles, "effects": government_effects(player, government), "effect_labels": EFFECT_LABELS,
            "dismiss_cooldown": DISMISS_COOLDOWN}


# ---------------------------------------------------------------- elections
ELECTION_INTERVAL_YEARS = 2
ELECTION_CAMPAIGN_POWER = 15
ELECTION_CAMPAIGN_COOLDOWN = 4 * 3600
ELECTION_CAMPAIGN_GAIN = 4.0
ELECTION_CAMPAIGN_CAP = 28.0
ELECTION_SWITCH_POWER = 10

PLATFORMS = {
    "conservative": {"fa": "محافظه‌کار", "programme": "انضباط مالی و ثبات", "effects": {"income_pct": 6, "power_daily": 0.5}},
    "labour": {"fa": "سوسیال‌دموکرات", "programme": "رفاه عمومی و حقوق کارگران", "effects": {"satisfaction_daily": 1, "manpower_pct": 5}},
    "liberal": {"fa": "لیبرال", "programme": "آزادی تجارت و دانش", "effects": {"research_pct": 6, "income_pct": 3}},
    "nationalist": {"fa": "ملی‌گرا", "programme": "دولت قوی و ارتش آماده", "effects": {"power_daily": 1, "manpower_pct": 8}},
    "agrarian": {"fa": "کشاورزان", "programme": "توسعهٔ روستا و منابع", "effects": {"resource_pct": 8, "satisfaction_daily": 0.4}},
    "populist": {"fa": "مردم‌گرا", "programme": "وعده‌های بزرگ به مردم", "effects": {"satisfaction_daily": 1.4, "income_pct": -2}},
}


def _c(name_fa, name_en, party_fa, platform, base, wiki=""):
    return {"name_fa": name_fa, "name_en": name_en, "party_fa": party_fa, "platform": platform, "base": base, "wiki": wiki or name_en}


HISTORICAL_CANDIDATES = {
    "US": [_c("فرانکلین دی. روزولت", "Franklin D. Roosevelt", "حزب دموکرات", "labour", 52),
           _c("آلف لاندن", "Alf Landon", "حزب جمهوری‌خواه", "conservative", 38),
           _c("نورمن توماس", "Norman Thomas", "حزب سوسیالیست", "populist", 10)],
    "GB": [_c("استنلی بالدوین", "Stanley Baldwin", "حزب محافظه‌کار", "conservative", 48),
           _c("کلمنت اتلی", "Clement Attlee", "حزب کارگر", "labour", 38),
           _c("هربرت ساموئل", "Herbert Samuel", "حزب لیبرال", "liberal", 14)],
    "FR": [_c("لئون بلوم", "Léon Blum", "جبههٔ مردمی (SFIO)", "labour", 40),
           _c("ادوار دالادیه", "Édouard Daladier", "حزب رادیکال", "liberal", 32),
           _c("پیر-اتین فلاندن", "Pierre-Étienne Flandin", "اتحاد دموکراتیک", "conservative", 28)],
    "PL": [_c("والری سواوک", "Walery Sławek", "بلوک همکاری با دولت (BBWR)", "nationalist", 50),
           _c("وینتسنتی ویتوس", "Wincenty Witos", "حزب دهقانان", "agrarian", 30),
           _c("رومن دموفسکی", "Roman Dmowski", "دموکرات‌های ملی", "conservative", 20)],
    "CN": [_c("چیانگ کای‌شک", "Chiang Kai-shek", "کومینتانگ", "nationalist", 55),
           _c("وانگ جینگ‌وی", "Wang Jingwei", "جناح چپ کومینتانگ", "labour", 28),
           _c("هو شی", "Hu Shih", "لیبرال‌های مستقل", "liberal", 17)],
    "IN": [_c("جواهر لعل نهرو", "Jawaharlal Nehru", "کنگرهٔ ملی هند", "labour", 50),
           _c("محمدعلی جناح", "Muhammad Ali Jinnah", "مسلم لیگ", "conservative", 30),
           _c("بی. آر. آمبدکار", "B. R. Ambedkar", "حزب مستقل کارگر", "liberal", 20)],
    "CZ": [_c("ادوارد بنش", "Edvard Beneš", "حزب سوسیالیست ملی چک", "liberal", 42),
           _c("میلان هوجا", "Milan Hodža", "حزب کشاورزان", "agrarian", 38),
           _c("کنراد هنلاین", "Konrad Henlein", "حزب آلمانی‌های سودت", "nationalist", 20)],
    "BR": [_c("ژتولیو وارگاس", "Getúlio Vargas", "اتحاد لیبرال", "populist", 50),
           _c("آرماندو د سالس اولیویرا", "Armando de Sales Oliveira", "حزب کنستیتوسیونالیست", "liberal", 32),
           _c("پلینیو سالگادو", "Plínio Salgado", "جنبش اینتگرالیست", "nationalist", 18)],
    "MX": [_c("لاسارو کاردناس", "Lázaro Cárdenas", "حزب ملی انقلابی", "labour", 58),
           _c("خوان آندرئو آلمازان", "Juan Andreu Almazán", "مستقل", "conservative", 27),
           _c("مانوئل گومز مورین", "Manuel Gómez Morín", "اقدام ملی", "liberal", 15)],
    "TR": [_c("عصمت اینونو", "İsmet İnönü", "حزب جمهوری‌خواه خلق", "nationalist", 62),
           _c("جلال بایار", "Celal Bayar", "جناح اقتصادی حزب", "liberal", 25),
           _c("فتحی اوکیار", "Fethi Okyar", "حزب جمهوری‌خواه آزاد", "liberal", 13)],
    "CH": [_c("جوزپه موتا", "Giuseppe Motta", "محافظه‌کاران کاتولیک", "conservative", 38),
           _c("رودولف مینگر", "Rudolf Minger", "حزب کشاورزان و شهروندان", "agrarian", 34),
           _c("روبرت گریم", "Robert Grimm", "سوسیال‌دموکرات‌ها", "labour", 28)],
    "IE": [_c("ایمون دی والرا", "Éamon de Valera", "فیانا فیل", "nationalist", 50),
           _c("دبلیو. تی. کاسگریو", "W. T. Cosgrave", "فاین گیل", "conservative", 36),
           _c("ویلیام نورتون", "William Norton", "حزب کارگر", "labour", 14)],
    "AR": [_c("آگوستین پ. خوستو", "Agustín P. Justo", "کونکوردانسیا", "conservative", 48),
           _c("مارسلو تی. د آلوئار", "Marcelo T. de Alvear", "اتحاد مدنی رادیکال", "liberal", 37),
           _c("لیساندرو د لا توره", "Lisandro de la Torre", "دموکرات‌های مترقی", "labour", 15)],
    "CL": [_c("آرتورو آلساندری", "Arturo Alessandri", "حزب لیبرال", "liberal", 42),
           _c("پدرو آگیره سردا", "Pedro Aguirre Cerda", "جبههٔ مردمی", "labour", 38),
           _c("گوستاوو راس", "Gustavo Ross", "حزب محافظه‌کار", "conservative", 20)],
    "CO": [_c("آلفونسو لوپز پومارخو", "Alfonso López Pumarejo", "حزب لیبرال", "labour", 50),
           _c("لائوریانو گومز", "Laureano Gómez", "حزب محافظه‌کار", "conservative", 35),
           _c("ادواردو سانتوس", "Eduardo Santos", "لیبرال‌های میانه‌رو", "liberal", 15)],
    "PE": [_c("اسکار بنابیدس", "Óscar R. Benavides", "دولت ملی", "nationalist", 45),
           _c("ویکتور رائول آیا د لا توره", "Víctor Raúl Haya de la Torre", "آپرا", "labour", 38),
           _c("لوئیس آنتونیو اگیگورن", "Luis Antonio Eguiguren", "حزب سوسیال‌دموکرات", "liberal", 17)],
    "CU": [_c("فولخنسیو باتیستا", "Fulgencio Batista", "ائتلاف سوسیالیست دموکرات", "nationalist", 46),
           _c("رامون گرائو", "Ramón Grau", "حزب انقلابی کوبا (اوتنتیکو)", "populist", 36),
           _c("کارلوس مندیتا", "Carlos Mendieta", "اتحاد ملی‌گرا", "conservative", 18)],
    "EE": [_c("کنستانتین پتس", "Konstantin Päts", "اتحادیهٔ کشاورزان", "agrarian", 46),
           _c("یان تونیسون", "Jaan Tõnisson", "حزب ملی", "liberal", 32),
           _c("آندرس لارکا", "Andres Larka", "اتحادیهٔ کهنه‌سربازان (واپس)", "nationalist", 22)],
    "LV": [_c("کارلیس اولمانیس", "Kārlis Ulmanis", "اتحادیهٔ کشاورزان", "agrarian", 45),
           _c("پاولس کالنینش", "Pauls Kalniņš", "سوسیال‌دموکرات‌ها", "labour", 35),
           _c("گوستاوس سلمینش", "Gustavs Celmiņš", "پرکونکروستس", "nationalist", 20)],
    "LT": [_c("آنتاناس اسمتونا", "Antanas Smetona", "اتحادیهٔ ملی‌گرایان", "nationalist", 50),
           _c("میکولاس اسلژویچوس", "Mykolas Sleževičius", "دهقانان مردمی", "agrarian", 32),
           _c("آوگوستیناس ولدماراس", "Augustinas Voldemaras", "گرگ آهنین", "populist", 18)],
    "IS": [_c("هرمان یوناسون", "Hermann Jónasson", "حزب ترقی", "agrarian", 40),
           _c("اولافور تورس", "Ólafur Thors", "حزب استقلال", "conservative", 38),
           _c("هارالدور گودموندسون", "Haraldur Guðmundsson", "سوسیال‌دموکرات‌ها", "labour", 22)],
    "UY": [_c("گابریل تررا", "Gabriel Terra", "حزب کلرادو", "conservative", 46),
           _c("لوئیس آلبرتو د هررا", "Luis Alberto de Herrera", "حزب ملی (بلانکو)", "agrarian", 38),
           _c("بالتاسار بروم", "Baltasar Brum", "کلرادوهای باتلیست", "labour", 16)],
    "PH": [_c("مانوئل کسون", "Manuel L. Quezon", "حزب ناسیونالیستا", "nationalist", 60),
           _c("امیلیو آگینالدو", "Emilio Aguinaldo", "حزب ملی", "conservative", 25),
           _c("گرگوریو آگلیپای", "Gregorio Aglipay", "جبههٔ جمهوری‌خواه", "populist", 15)],
}

GENERIC_CANDIDATES = [
    _c("نامزد محافظه‌کار", "Conservative candidate", "ائتلاف محافظه‌کاران", "conservative", 38),
    _c("نامزد سوسیال‌دموکرات", "Social Democratic candidate", "حزب سوسیال‌دموکرات", "labour", 34),
    _c("نامزد لیبرال", "Liberal candidate", "حزب لیبرال", "liberal", 28),
]


def election_candidates(code):
    historical = code in HISTORICAL_CANDIDATES
    pool = HISTORICAL_CANDIDATES.get(code) or GENERIC_CANDIDATES
    out = []
    for index, cand in enumerate(pool):
        platform = PLATFORMS[cand["platform"]]
        out.append(dict(cand, id=f"cand_{index}", historical=historical, platform_fa=platform["fa"], programme=platform["programme"], effects=dict(platform["effects"])))
    return out


def _seed(*parts):
    return int(hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:12], 16)


def election_state(player, year):
    state = player.get("election")
    if not isinstance(state, dict):
        state = {}
    if not state.get("next_year"):
        state["next_year"] = int(year) + ELECTION_INTERVAL_YEARS
    state.setdefault("campaign", {})
    state.setdefault("history", [])
    player["election"] = state
    return state


def election_polls(code, player, state, day=None):
    """Current poll shares (sum 100). Shifts a little every real day."""
    cands = election_candidates(code)
    day = day if day is not None else int(time.time() // 86400)
    rng = random.Random(_seed(code, state.get("next_year"), day))
    satisfaction = float((player or {}).get("satisfaction") or 50)
    incumbent = (state.get("mandate") or {}).get("candidate_id")
    weights = {}
    for cand in cands:
        w = float(cand["base"]) + rng.uniform(-4, 4)
        if cand["id"] == incumbent:
            # Governments are judged on how content the people are.
            w += (satisfaction - 50) * 0.35
        w += float((state.get("campaign") or {}).get(cand["id"], 0))
        weights[cand["id"]] = max(3.0, w)
    total = sum(weights.values()) or 1
    return {cid: round(w * 100 / total, 1) for cid, w in weights.items()}


def process_election(player, year, safe_float):
    """Hold the election when its game year arrives. Returns the result dict or None."""
    code = _country_code(player)
    if not code:
        return None
    state = election_state(player, year)
    if int(year) < int(state["next_year"]):
        return None
    cands = election_candidates(code)
    polls = election_polls(code, player, state)
    rng = random.Random(_seed(code, "vote", state["next_year"]))
    # Real votes stay close to the final poll, with some surprise.
    votes = {cid: max(1.0, share + rng.uniform(-5, 5)) for cid, share in polls.items()}
    total = sum(votes.values())
    votes = {cid: round(v * 100 / total, 1) for cid, v in votes.items()}
    winner_id = max(votes, key=votes.get)
    winner = next(c for c in cands if c["id"] == winner_id)
    endorsed = state.get("endorsed")
    result = {"year": int(state["next_year"]), "winner_id": winner_id, "winner_fa": winner["name_fa"], "party_fa": winner["party_fa"],
              "votes": votes, "endorsed": endorsed, "endorsed_won": endorsed == winner_id, "at": int(time.time())}
    if endorsed:
        if endorsed == winner_id:
            player["power"] = min(250.0, safe_float(player.get("power")) + 15)
            player["satisfaction"] = min(100.0, safe_float(player.get("satisfaction")) + 3)
        else:
            player["satisfaction"] = max(0.0, safe_float(player.get("satisfaction")) - 3)
    state["mandate"] = {"candidate_id": winner_id, "name_fa": winner["name_fa"], "name_en": winner["name_en"], "party_fa": winner["party_fa"],
                        "platform_fa": winner["platform_fa"], "programme": winner["programme"], "effects": winner["effects"],
                        "historical": winner["historical"],
                        "since_year": int(state["next_year"])}
    state["history"] = (state.get("history") or [])[-5:] + [result]
    state["last_result"] = result
    state["next_year"] = int(state["next_year"]) + ELECTION_INTERVAL_YEARS
    state["campaign"] = {}
    state["endorsed"] = None
    state["campaign_ready_at"] = 0
    return result


def election_action(player, body, action, year, safe_float, safe_int, campaign_money):
    code = _country_code(player)
    state = election_state(player, year)
    cands = {c["id"]: c for c in election_candidates(code)}
    now = int(time.time())
    if action == "election_endorse":
        cid = str(body.get("candidate_id") or "")
        if cid not in cands:
            return "نامزد انتخاب‌شده معتبر نیست."
        if state.get("endorsed") == cid:
            return "از این نامزد هم‌اکنون حمایت می‌کنید."
        if state.get("endorsed"):
            if safe_float(player.get("power")) < ELECTION_SWITCH_POWER:
                return f"تغییر نامزد مورد حمایت {ELECTION_SWITCH_POWER} قدرت سیاسی لازم دارد."
            player["power"] = round(safe_float(player.get("power")) - ELECTION_SWITCH_POWER, 2)
        state["endorsed"] = cid
        return None
    # election_campaign
    cid = state.get("endorsed")
    if not cid or cid not in cands:
        return "ابتدا از یکی از نامزدها حمایت کنید."
    ready = safe_int(state.get("campaign_ready_at"))
    if ready > now:
        left = ready - now
        return f"کمپین بعدی تا {left // 3600} ساعت و {(left % 3600) // 60} دقیقهٔ دیگر آماده می‌شود."
    spent = float(state["campaign"].get(cid, 0))
    if spent >= ELECTION_CAMPAIGN_CAP:
        return "کمپین این نامزد به سقف اثرگذاری رسیده است."
    money = campaign_money
    if safe_float(player.get("power")) < ELECTION_CAMPAIGN_POWER:
        return f"کمپین انتخاباتی {ELECTION_CAMPAIGN_POWER} قدرت سیاسی لازم دارد."
    if safe_int(player.get("money")) < money:
        return f"کمپین انتخاباتی {money:,} دلار لازم دارد."
    player["power"] = round(safe_float(player.get("power")) - ELECTION_CAMPAIGN_POWER, 2)
    player["money"] = safe_int(player.get("money")) - money
    state["campaign"][cid] = round(min(ELECTION_CAMPAIGN_CAP, spent + ELECTION_CAMPAIGN_GAIN), 1)
    state["campaign_ready_at"] = now + ELECTION_CAMPAIGN_COOLDOWN
    return None


def election_payload(player, year, government, campaign_money):
    code = _country_code(player)
    if not code or government != "democracy":
        return {"enabled": False}
    state = election_state(player, year)
    polls = election_polls(code, player, state)
    cands = election_candidates(code)
    for cand in cands:
        cand["poll"] = polls.get(cand["id"], 0)
        cand["campaign"] = float(state["campaign"].get(cand["id"], 0))
    return {"enabled": True, "next_year": int(state["next_year"]), "year": int(year), "years_left": max(0, int(state["next_year"]) - int(year)),
            "candidates": cands, "endorsed": state.get("endorsed"), "mandate": state.get("mandate"),
            "last_result": state.get("last_result"), "campaign_ready_at": int(state.get("campaign_ready_at") or 0),
            "rules": {"campaign_power": ELECTION_CAMPAIGN_POWER, "campaign_money": campaign_money, "campaign_gain": ELECTION_CAMPAIGN_GAIN,
                      "campaign_cap": ELECTION_CAMPAIGN_CAP, "switch_power": ELECTION_SWITCH_POWER, "interval": ELECTION_INTERVAL_YEARS},
            "historical": code in HISTORICAL_CANDIDATES}


# ---------------------------------------------------------------- congress (democracies)
"""کنگره / پارلمان کشورهای دموکراسی.

کرسی‌ها از همان محبوبیت احزاب صفحهٔ خانه ساخته می‌شوند: سهم دموکراسی میان احزاب
انتخاباتی (به نسبت آرای آخرین انتخابات یا نظرسنجی) و بقیه میان کمونیست‌ها،
فاشیست‌ها و سلطنت‌طلبان تقسیم می‌شود. بازیکن لایحه پیشنهاد می‌کند، در دورهٔ بحث با
لابی آرا را جابه‌جا می‌کند و در پایان رأی‌گیری انجام می‌شود. قانون مصوب تا مدت
مشخصی (سال بازی) اثر دارد.
"""

def _ch(chamber_id, name_fa, seats, kind="elected", power="full"):
    return {"id": chamber_id, "name_fa": name_fa, "seats": seats, "kind": kind, "power": power}


# Historical structure of each legislature in the mid-1930s. ``kind`` decides how
# seats are filled: "elected" mirrors popular support, "senate" is elected
# indirectly / by region (incumbents stronger, radical blocs weaker) and
# "appointed" is a hereditary or appointed upper house. ``power`` "full" means the
# chamber must pass the bill; "delay" chambers can only delay it once.
LEGISLATURES = {
    "US": ("کنگرهٔ ایالات متحده", [_ch("house", "مجلس نمایندگان", 435), _ch("senate", "سنا", 96, "senate")]),
    "GB": ("پارلمان بریتانیا", [_ch("commons", "مجلس عوام", 615), _ch("lords", "مجلس اعیان", 740, "appointed", "delay")]),
    "FR": ("پارلمان جمهوری سوم فرانسه", [_ch("deputies", "مجلس نمایندگان", 615), _ch("senate", "سنا", 314, "senate")]),
    "PL": ("پارلمان لهستان", [_ch("sejm", "سجم", 208), _ch("senate", "سنا", 96, "senate")]),
    "CN": ("یوان قانون‌گذاری", [_ch("yuan", "یوان قانون‌گذاری", 194)]),
    "IN": ("مجمع قانون‌گذاری هند", [_ch("assembly", "مجمع قانون‌گذاری مرکزی", 145), _ch("state", "شورای دولت", 60, "appointed")]),
    "CZ": ("مجلس ملی چکسلواکی", [_ch("deputies", "مجلس نمایندگان", 300), _ch("senate", "سنا", 150, "senate")]),
    "BR": ("کنگرهٔ ملی برزیل", [_ch("deputies", "مجلس نمایندگان", 300), _ch("senate", "سنای فدرال", 42, "senate")]),
    "MX": ("کنگرهٔ اتحادیهٔ مکزیک", [_ch("deputies", "مجلس نمایندگان", 173), _ch("senate", "سنا", 58, "senate")]),
    "TR": ("مجلس کبیر ملی ترکیه", [_ch("assembly", "مجلس کبیر ملی", 399)]),
    "CH": ("مجمع فدرال سوئیس", [_ch("national", "شورای ملی", 187), _ch("states", "شورای کانتون‌ها", 44, "senate")]),
    "IE": ("اویریکتاس ایرلند", [_ch("dail", "دایل ایرن", 153), _ch("seanad", "سناد ایرن", 60, "senate", "delay")]),
    "AR": ("کنگرهٔ ملی آرژانتین", [_ch("deputies", "مجلس نمایندگان", 158), _ch("senate", "سنا", 30, "senate")]),
    "CL": ("کنگرهٔ ملی شیلی", [_ch("deputies", "مجلس نمایندگان", 147), _ch("senate", "سنا", 45, "senate")]),
    "CO": ("کنگرهٔ کلمبیا", [_ch("house", "مجلس نمایندگان", 118), _ch("senate", "سنا", 56, "senate")]),
    "PE": ("کنگرهٔ پرو", [_ch("congress", "کنگرهٔ مؤسسان", 145)]),
    "CU": ("کنگرهٔ کوبا", [_ch("house", "مجلس نمایندگان", 162), _ch("senate", "سنا", 36, "senate")]),
    "IS": ("آلتینگ", [_ch("lower", "مجلس سفلی (ندری‌دیلد)", 33), _ch("upper", "مجلس علیا (افری‌دیلد)", 16, "senate")]),
    "PH": ("مجمع ملی فیلیپین", [_ch("assembly", "مجمع ملی", 98)]),
    "EE": ("ریگی‌کوگو", [_ch("riigikogu", "ریگی‌کوگو", 100)]),
    "LV": ("سایمای لتونی", [_ch("saeima", "سایما", 100)]),
    "LT": ("سیماس لیتوانی", [_ch("seimas", "سیماس", 49)]),
    "UY": ("مجمع عمومی اروگوئه", [_ch("house", "مجلس نمایندگان", 99), _ch("senate", "سنا", 30, "senate")]),
    "BE": ("پارلمان بلژیک", [_ch("house", "مجلس نمایندگان", 202), _ch("senate", "سنا", 167, "senate")]),
    "NL": ("استاتن-خنرال هلند", [_ch("second", "مجلس دوم", 100), _ch("first", "مجلس اول", 50, "senate")]),
    "SE": ("ریکسداگ سوئد", [_ch("second", "مجلس دوم", 230), _ch("first", "مجلس اول", 150, "senate")]),
    "NO": ("استورتینگ نروژ", [_ch("storting", "استورتینگ", 150)]),
    "DK": ("ریکسداگ دانمارک", [_ch("folketing", "فولکتینگ", 149), _ch("landsting", "لندستینگ", 76, "senate")]),
    "FI": ("ادوسکونتای فنلاند", [_ch("eduskunta", "ادوسکونتا", 200)]),
    "AU": ("پارلمان استرالیا", [_ch("house", "مجلس نمایندگان", 74), _ch("senate", "سنا", 36, "senate")]),
    "CA": ("پارلمان کانادا", [_ch("commons", "مجلس عوام", 245), _ch("senate", "سنا", 96, "appointed")]),
    "NZ": ("پارلمان نیوزیلند", [_ch("house", "مجلس نمایندگان", 80), _ch("council", "شورای قانون‌گذاری", 38, "appointed", "delay")]),
    "ZA": ("پارلمان اتحادیهٔ آفریقای جنوبی", [_ch("assembly", "مجلس شورا", 150), _ch("senate", "سنا", 40, "senate")]),
}
DEFAULT_LEGISLATURE = ("پارلمان ملی", [_ch("assembly", "مجلس ملی", 300)])


def legislature_for(code):
    return LEGISLATURES.get(code, DEFAULT_LEGISLATURE)


CONGRESS_DEBATE_SECONDS = 4 * 3600
CONGRESS_COOLDOWN_SECONDS = 8 * 3600
CONGRESS_MAX_LAWS = 3
CONGRESS_LOBBY_POWER = 12
CONGRESS_LOBBY_GAIN = 0.05      # fraction of all seats moved to "yes"
CONGRESS_LOBBY_MAX = 3
CONGRESS_FAIL_SATISFACTION = 2

BLOCS = {
    "communism": {"fa": "فراکسیون کمونیست", "color": "#dc2626"},
    "fascism": {"fa": "ملی‌گرایان افراطی", "color": "#6b7280"},
    "monarchy": {"fa": "سلطنت‌طلبان", "color": "#7c3aed"},
}
PLATFORM_COLORS = {"conservative": "#2563eb", "labour": "#e11d48", "liberal": "#f59e0b", "nationalist": "#0d9488",
                   "agrarian": "#16a34a", "populist": "#c026d3"}


def _bill(name_fa, name_en, desc, cost, years, effects, support, min_year=1934):
    return {"name_fa": name_fa, "name_en": name_en, "desc": desc, "cost": cost, "years": years,
            "effects": effects, "support": support, "min_year": min_year}


# support: share of each faction that votes yes (0..1). Missing factions vote 0.3 yes.
BILLS = {
    "social_security": _bill("قانون تأمین اجتماعی", "Social Security Act", "بیمهٔ بازنشستگی و بیکاری برای کارگران", 25, 2,
                             {"satisfaction_daily": 1.0, "income_pct": -3},
                             {"labour": .95, "populist": .9, "communism": .8, "liberal": .55, "agrarian": .5, "conservative": .15, "nationalist": .3, "fascism": .1, "monarchy": .25}),
    "public_works": _bill("قانون عمران و اشتغال", "Works Progress Administration", "سدسازی، جاده و اشتغال دولتی برای بیکاران", 30, 2,
                          {"resource_pct": 8, "satisfaction_daily": 0.5, "income_pct": -5},
                          {"labour": .9, "agrarian": .8, "populist": .85, "communism": .6, "liberal": .45, "conservative": .2, "nationalist": .5, "fascism": .4, "monarchy": .3}),
    "revenue_act": _bill("اصلاح نظام مالیاتی", "Revenue Act", "مالیات بر سود شرکت‌ها و درآمدهای بالا", 25, 2,
                         {"income_pct": 9, "satisfaction_daily": -0.5},
                         {"conservative": .8, "liberal": .7, "nationalist": .55, "labour": .35, "agrarian": .4, "populist": .15, "communism": .2, "fascism": .4, "monarchy": .6}),
    "farm_relief": _bill("قانون یارانهٔ کشاورزی", "Agricultural Adjustment Act", "خرید تضمینی محصول و وام کم‌بهره به کشاورزان", 20, 2,
                         {"resource_pct": 5, "satisfaction_daily": 0.5, "income_pct": -2},
                         {"agrarian": .95, "populist": .8, "labour": .6, "conservative": .45, "liberal": .35, "nationalist": .5, "communism": .45, "fascism": .3, "monarchy": .55}),
    "research_council": _bill("بودجهٔ شورای پژوهش ملی", "National Defense Research Committee", "تأمین مالی دانشگاه‌ها و آزمایشگاه‌های دولتی", 30, 2,
                              {"research_pct": 8, "income_pct": -3},
                              {"liberal": .9, "labour": .65, "conservative": .5, "nationalist": .6, "agrarian": .3, "populist": .35, "communism": .5, "fascism": .45, "monarchy": .3}, 1936),
    "defense_budget": _bill("قانون بودجهٔ دفاعی", "Naval Expansion Act", "کارخانه‌های تسلیحاتی، کشتی‌سازی و تأمین مواد اولیه", 35, 2,
                            {"manpower_pct": 8, "resource_pct": 6, "income_pct": -4},
                            {"nationalist": .95, "conservative": .75, "fascism": .9, "monarchy": .7, "liberal": .4, "labour": .3, "agrarian": .3, "populist": .35, "communism": .15}, 1936),
    "neutrality_act": _bill("قانون بی‌طرفی", "Neutrality Act", "دوری از جنگ‌های خارجی و تمرکز بر کشور", 20, 2,
                            {"satisfaction_daily": 0.6, "power_daily": 0.5, "manpower_pct": -6},
                            {"agrarian": .85, "populist": .7, "liberal": .55, "conservative": .5, "labour": .5, "nationalist": .25, "communism": .4, "fascism": .2, "monarchy": .5}),
    "selective_service": _bill("قانون خدمت وظیفهٔ عمومی", "Selective Training and Service Act", "ثبت‌نام اجباری جوانان برای آموزش نظامی", 40, 2,
                               {"manpower_pct": 15, "satisfaction_daily": -0.6},
                               {"nationalist": .95, "fascism": .95, "conservative": .65, "monarchy": .7, "liberal": .3, "labour": .25, "agrarian": .25, "populist": .2, "communism": .1}, 1939),
    "lend_lease": _bill("قانون وام و اجاره", "Lend-Lease Act", "پشتیبانی صنعتی و مالی از متحدان", 35, 2,
                        {"power_daily": 1.0, "resource_pct": 4, "income_pct": -3},
                        {"liberal": .8, "labour": .7, "conservative": .45, "nationalist": .45, "agrarian": .2, "populist": .3, "communism": .35, "fascism": .05, "monarchy": .4}, 1940),
    "war_powers": _bill("قانون اختیارات جنگی", "War Powers Act", "اختیارات ویژهٔ دولت برای اقتصاد و ارتش در زمان جنگ", 45, 2,
                        {"power_daily": 2.0, "manpower_pct": 6, "satisfaction_daily": -0.8},
                        {"nationalist": .9, "fascism": .85, "conservative": .6, "monarchy": .6, "liberal": .3, "labour": .3, "agrarian": .3, "populist": .25, "communism": .2}, 1941),
}


def congress_state(player):
    state = player.get("congress")
    if not isinstance(state, dict):
        state = {}
    state.setdefault("laws", [])
    state.setdefault("history", [])
    state.setdefault("cooldown_until", 0)
    player["congress"] = state
    return state


def _largest_remainder(shares, total):
    whole = sum(shares.values()) or 1
    raw = {k: v * total / whole for k, v in shares.items()}
    out = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda key: raw[key] - out[key], reverse=True)[: total - sum(out.values())]:
        out[k] += 1
    return out


def _base_shares(code, player, support, year):
    est = election_state(player, year)
    cands = election_candidates(code)
    votes = (est.get("last_result") or {}).get("votes") or election_polls(code, player, est)
    ruling_id = (est.get("mandate") or {}).get("candidate_id") or max(votes, key=votes.get)
    dem = max(0.0, float(support.get("democracy") or 0))
    shares = {}
    for cand in cands:
        shares["p:" + cand["id"]] = dem * float(votes.get(cand["id"], 0)) / 100.0
    for bloc in BLOCS:
        shares["b:" + bloc] = max(0.0, float(support.get(bloc) or 0))
    return cands, ruling_id, shares


# How each kind of chamber distorts popular support.
_SENATE_PLATFORM = {"conservative": 1.25, "agrarian": 1.2, "liberal": 1.0, "nationalist": 1.0, "labour": 0.8, "populist": 0.8}
_APPOINTED_PLATFORM = {"conservative": 3.0, "nationalist": 1.6, "liberal": 1.0, "agrarian": 0.9, "labour": 0.35, "populist": 0.3}
_APPOINTED_BLOC = {"monarchy": 2.0, "fascism": 0.4, "communism": 0.05}


def _chamber_shares(chamber, shares, cands, ruling_id):
    kind = chamber.get("kind")
    if kind == "elected":
        return dict(shares)
    platform = {cand["id"]: cand["platform"] for cand in cands}
    out = {}
    for fid, share in shares.items():
        if fid.startswith("p:"):
            cid = fid[2:]
            table = _APPOINTED_PLATFORM if kind == "appointed" else _SENATE_PLATFORM
            weight = table.get(platform.get(cid), 1.0)
            if kind == "senate" and cid == ruling_id:
                weight *= 1.1
        else:
            bloc = fid[2:]
            weight = _APPOINTED_BLOC.get(bloc, 0.3) if kind == "appointed" else (0.9 if bloc == "monarchy" else 0.55)
        out[fid] = share * weight
    return out


def congress_chambers(code, player, support, year):
    """Seats per faction for every chamber, from the home-page party popularity."""
    name, chambers = legislature_for(code)
    cands, ruling_id, shares = _base_shares(code, player, support, year)
    out = []
    for chamber in chambers:
        seats = _largest_remainder(_chamber_shares(chamber, shares, cands, ruling_id), int(chamber["seats"]))
        factions = []
        for cand in cands:
            fid = "p:" + cand["id"]
            factions.append({"id": fid, "name_fa": cand["party_fa"], "leader_fa": cand["name_fa"], "platform": cand["platform"],
                             "color": PLATFORM_COLORS.get(cand["platform"], "#64748b"), "seats": seats.get(fid, 0),
                             "ruling": cand["id"] == ruling_id})
        for bloc, meta in BLOCS.items():
            fid = "b:" + bloc
            if seats.get(fid, 0) > 0:
                factions.append({"id": fid, "name_fa": meta["fa"], "leader_fa": "", "platform": bloc, "color": meta["color"],
                                 "seats": seats[fid], "ruling": False})
        total = int(chamber["seats"])
        out.append({**chamber, "total": total, "majority": total // 2 + 1, "factions": factions,
                    "ruling_seats": sum(f["seats"] for f in factions if f["ruling"])})
    return name, out


def congress_factions(code, player, support, year):
    """Backward-compatible view: the lower (first) chamber."""
    name, chambers = congress_chambers(code, player, support, year)
    lower = chambers[0]
    return name, lower["total"], lower["factions"]


def _bill_vote(bill, factions, total, satisfaction, lobby):
    yes = 0.0
    breakdown = []
    for f in factions:
        share = float(bill["support"].get(f["platform"], 0.25))
        # Opposition parties never vote as a block for the government's bill.
        share = max(share, 0.8) if f["ruling"] else share * 0.75
        share = max(0.0, min(1.0, share + (float(satisfaction) - 50) / 400.0))
        breakdown.append({"id": f["id"], "yes": round(f["seats"] * share)})
        yes += f["seats"] * share
    yes += total * CONGRESS_LOBBY_GAIN * lobby
    return int(round(min(total, yes))), breakdown


def _debate_chambers(debate):
    chambers = debate.get("chambers")
    if isinstance(chambers, list) and chambers:
        return chambers
    # Debates started before chambers existed: one chamber.
    total = int(debate.get("total") or 1)
    return [{"id": "main", "name_fa": "پارلمان", "power": "full", "total": total, "projected": int(debate.get("projected") or 0)}]


def process_congress(player, year, safe_float):
    """Resolve finished debates and expire old laws. Returns a result dict when a vote happened."""
    state = congress_state(player)
    state["laws"] = [law for law in state["laws"] if int(law.get("until_year") or 0) > int(year)]
    debate = state.get("debate")
    if not isinstance(debate, dict) or int(debate.get("ends_at") or 0) > int(time.time()):
        return None
    bill = BILLS.get(debate.get("bill_id"))
    if not bill:
        state["debate"] = None
        return None
    rng = random.Random(_seed(_country_code(player), debate.get("bill_id"), debate.get("ends_at")))
    votes, passed, delayed_by = [], True, ""
    for chamber in _debate_chambers(debate):
        total = max(1, int(chamber.get("total") or 1))
        yes = int(chamber.get("projected") or 0) + int(round(total * rng.uniform(-0.03, 0.03)))
        yes = max(0, min(total, yes))
        ok = yes * 2 > total
        votes.append({"id": chamber.get("id"), "name_fa": chamber.get("name_fa"), "yes": yes, "no": total - yes,
                      "total": total, "passed": ok, "power": chamber.get("power", "full")})
        if not ok:
            if chamber.get("power") == "delay" and not debate.get("delayed"):
                delayed_by = chamber.get("name_fa") or "مجلس علیا"
            elif chamber.get("power") != "delay":
                passed = False
    if passed and delayed_by:
        # A delaying upper house sends the bill back once; it then passes on the lower house's authority.
        debate["delayed"] = True
        debate["delayed_by"] = delayed_by
        debate["ends_at"] = int(time.time()) + CONGRESS_DEBATE_SECONDS
        debate["last_votes"] = votes
        state["cooldown_until"] = max(int(state.get("cooldown_until") or 0), debate["ends_at"] + CONGRESS_COOLDOWN_SECONDS)
        return None
    state["debate"] = None
    lower = votes[0]
    result = {"bill_id": debate["bill_id"], "name_fa": bill["name_fa"], "yes": lower["yes"], "no": lower["no"],
              "total": lower["total"], "chambers": votes, "passed": passed, "year": int(year), "at": int(time.time()),
              "delayed": bool(debate.get("delayed"))}
    if passed:
        state["laws"] = [l for l in state["laws"] if l.get("bill_id") != debate["bill_id"]][-(CONGRESS_MAX_LAWS - 1):]
        state["laws"].append({"bill_id": debate["bill_id"], "name_fa": bill["name_fa"], "effects": dict(bill["effects"]),
                              "since_year": int(year), "until_year": int(year) + int(bill["years"])})
    else:
        player["satisfaction"] = max(0.0, safe_float(player.get("satisfaction")) - CONGRESS_FAIL_SATISFACTION)
    state["history"] = (state.get("history") or [])[-5:] + [result]
    state["last_result"] = result
    return result


def congress_effects(player):
    state = (player or {}).get("congress") or {}
    total = {}
    for law in state.get("laws") or []:
        _sum_effects(total, law.get("effects"))
    return total


def congress_action(player, body, action, year, support, safe_float):
    code = _country_code(player)
    state = congress_state(player)
    process_congress(player, year, safe_float)
    now = int(time.time())
    if action == "congress_repeal":
        bill_id = str(body.get("bill_id") or "")
        if not any(l.get("bill_id") == bill_id for l in state["laws"]):
            return "این قانون فعال نیست."
        state["laws"] = [l for l in state["laws"] if l.get("bill_id") != bill_id]
        return None
    if action == "congress_lobby":
        debate = state.get("debate")
        if not debate:
            return "هیچ لایحه‌ای در دست بررسی نیست."
        if int(debate.get("lobby") or 0) >= CONGRESS_LOBBY_MAX:
            return "لابی برای این لایحه به سقف رسیده است."
        if safe_float(player.get("power")) < CONGRESS_LOBBY_POWER:
            return f"لابی {CONGRESS_LOBBY_POWER} قدرت سیاسی لازم دارد."
        player["power"] = round(safe_float(player.get("power")) - CONGRESS_LOBBY_POWER, 2)
        debate["lobby"] = int(debate.get("lobby") or 0) + 1
        chambers = _debate_chambers(debate)
        for chamber in chambers:
            chamber["projected"] = min(int(chamber["total"]), int(chamber.get("projected") or 0) + int(round(int(chamber["total"]) * CONGRESS_LOBBY_GAIN)))
        debate["chambers"] = chambers
        debate["total"], debate["projected"] = chambers[0]["total"], chambers[0]["projected"]
        return None
    # congress_propose
    bill_id = str(body.get("bill_id") or "")
    bill = BILLS.get(bill_id)
    if not bill:
        return "لایحه معتبر نیست."
    if state.get("debate"):
        return "یک لایحه هم‌اکنون در پارلمان در حال بررسی است."
    if int(state.get("cooldown_until") or 0) > now:
        left = int(state["cooldown_until"]) - now
        return f"لایحهٔ بعدی تا {left // 3600} ساعت و {(left % 3600) // 60} دقیقهٔ دیگر قابل ارائه است."
    if int(year) < bill["min_year"]:
        return f"این لایحه از سال {bill['min_year']} قابل ارائه است."
    if any(l.get("bill_id") == bill_id for l in state["laws"]):
        return "این قانون هم‌اکنون فعال است."
    if safe_float(player.get("power")) < bill["cost"]:
        return f"ارائهٔ این لایحه {bill['cost']} قدرت سیاسی لازم دارد."
    _, chambers = congress_chambers(code, player, support, year)
    sat = safe_float(player.get("satisfaction") or 50)
    debate_chambers = []
    for chamber in chambers:
        projected, _ = _bill_vote(bill, chamber["factions"], chamber["total"], sat, 0)
        debate_chambers.append({"id": chamber["id"], "name_fa": chamber["name_fa"], "power": chamber["power"],
                                "total": chamber["total"], "projected": projected})
    player["power"] = round(safe_float(player.get("power")) - bill["cost"], 2)
    state["debate"] = {"bill_id": bill_id, "started_at": now, "ends_at": now + CONGRESS_DEBATE_SECONDS,
                       "total": debate_chambers[0]["total"], "projected": debate_chambers[0]["projected"],
                       "chambers": debate_chambers, "lobby": 0}
    state["cooldown_until"] = now + CONGRESS_DEBATE_SECONDS + CONGRESS_COOLDOWN_SECONDS
    return None


def congress_payload(player, year, government, support):
    code = _country_code(player)
    if not code or government != "democracy":
        return {"enabled": False}
    state = congress_state(player)
    name, chambers = congress_chambers(code, player, support, year)
    sat = float((player or {}).get("satisfaction") or 50)
    active = {l.get("bill_id") for l in state["laws"]}
    bills = []
    for bid, bill in BILLS.items():
        per_chamber = []
        for chamber in chambers:
            yes, _ = _bill_vote(bill, chamber["factions"], chamber["total"], sat, 0)
            per_chamber.append({"id": chamber["id"], "name_fa": chamber["name_fa"], "yes": yes, "total": chamber["total"],
                                "majority": chamber["majority"], "power": chamber["power"], "passes": yes * 2 > chamber["total"]})
        bills.append({"id": bid, "name_fa": bill["name_fa"], "name_en": bill["name_en"], "desc": bill["desc"], "cost": bill["cost"],
                      "years": bill["years"], "effects": bill["effects"], "min_year": bill["min_year"],
                      "locked": int(year) < bill["min_year"], "active": bid in active,
                      "projected_yes": per_chamber[0]["yes"], "chambers": per_chamber,
                      "passes": all(c["passes"] for c in per_chamber if c["power"] == "full")})
    debate = state.get("debate")
    if isinstance(debate, dict):
        debate = {**debate, "chambers": _debate_chambers(debate)}
    lower = chambers[0]
    return {"enabled": True, "name": name, "bicameral": len(chambers) > 1, "chambers": chambers,
            "total": lower["total"], "majority": lower["majority"], "factions": lower["factions"],
            "ruling_seats": lower["ruling_seats"], "bills": bills, "laws": state["laws"], "debate": debate,
            "cooldown_until": int(state.get("cooldown_until") or 0), "last_result": state.get("last_result"),
            "rules": {"lobby_power": CONGRESS_LOBBY_POWER, "lobby_gain": CONGRESS_LOBBY_GAIN, "lobby_max": CONGRESS_LOBBY_MAX,
                      "max_laws": CONGRESS_MAX_LAWS, "debate_hours": CONGRESS_DEBATE_SECONDS // 3600,
                      "fail_satisfaction": CONGRESS_FAIL_SATISFACTION}}
