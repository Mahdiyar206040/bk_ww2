"""Historical (1934-1938) equipment per country for the military store.

Equipment is produced, not bought: a player builds a factory for one item, and
every factory turns out one unit per day while the country's mines supply the
resources in its recipe. Each item also carries an offensive power value.
"price" is the item's value class; the factory cost and recipe derive from it.
"""

FORCES = {
 "DE": [
  {
   "id": "de_gewehr_98_karabiner_98b",
   "name": "تفنگ ماوزر گِوِر ۹۸",
   "en": "Gewehr 98 / Karabiner 98b",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "de_mg_08_15",
   "name": "مسلسل ماکسیم MG 08/15",
   "en": "MG 08/15",
   "role": "مسلسل سبک آب‌خنک",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "MG 08"
  },
  {
   "id": "de_dreyse_mg_13",
   "name": "مسلسل سبک درایزه MG 13",
   "en": "Dreyse MG 13",
   "role": "مسلسل سبک رایش‌سور",
   "year": "۱۹۳۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "MG 13"
  },
  {
   "id": "de_10_5_cm_lefh_16",
   "name": "هویتزر سبک ۱۰٫۵ سانتی‌متری",
   "en": "10.5 cm leFH 16",
   "role": "توپخانهٔ صحرایی",
   "year": "۱۹۱۶",
   "category": "land",
   "price": 4000,
   "unit_label": "هر آتشبار: ۶ قبضه",
   "wiki": "10.5 cm leFH 16"
  },
  {
   "id": "de_leichttraktor",
   "name": "لایشت‌تراکتور",
   "en": "Leichttraktor",
   "role": "تانک سبک آزمایشی رایش‌سور",
   "year": "۱۹۳۰",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Leichttraktor"
  },
  {
   "id": "de_panzerkampfwagen_i_ausf_a",
   "name": "پانزر ۱ (نسخهٔ A)",
   "en": "Panzerkampfwagen I Ausf. A",
   "role": "تانک سبک آموزشی؛ تحویل از ۱۹۳۴",
   "year": "۱۹۳۴",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Panzer I"
  },
  {
   "id": "de_arado_ar_65",
   "name": "آرادو Ar 65",
   "en": "Arado Ar 65",
   "role": "جنگندهٔ دوباله",
   "year": "۱۹۳۱",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Arado Ar 65"
  },
  {
   "id": "de_heinkel_he_45",
   "name": "هاینکل He 45",
   "en": "Heinkel He 45",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Heinkel He 45"
  },
  {
   "id": "de_dornier_do_11",
   "name": "دورنیه Do 11",
   "en": "Dornier Do 11",
   "role": "بمب‌افکن",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Dornier Do 11"
  },
  {
   "id": "de_junkers_ju_52_3m",
   "name": "یونکرس Ju 52",
   "en": "Junkers Ju 52/3m",
   "role": "ترابری و بمب‌افکن",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Junkers Ju 52"
  },
  {
   "id": "de_panzerschiff_deutschland",
   "name": "دویچلاند",
   "en": "Panzerschiff Deutschland",
   "role": "رزمناو سنگین «جیبی»",
   "year": "۱۹۳۳",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "German cruiser Deutschland"
  },
  {
   "id": "de_panzerschiff_admiral_scheer",
   "name": "آدمیرال شیر",
   "en": "Panzerschiff Admiral Scheer",
   "role": "رزمناو سنگین «جیبی»؛ تحویل نوامبر ۱۹۳۴",
   "year": "۱۹۳۴",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "German cruiser Admiral Scheer"
  },
  {
   "id": "de_kreuzer_emden",
   "name": "اِمدن",
   "en": "Kreuzer Emden",
   "role": "رزمناو سبک",
   "year": "۱۹۲۵",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "German cruiser Emden"
  },
  {
   "id": "de_kreuzer_k_ln",
   "name": "کلن",
   "en": "Kreuzer Köln",
   "role": "رزمناو سبک",
   "year": "۱۹۳۰",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "German cruiser Köln"
  },
  {
   "id": "de_linienschiff_schleswig_holstein",
   "name": "شلزویگ-هولشتاین",
   "en": "Linienschiff Schleswig-Holstein",
   "role": "ناو جنگی قدیمی (پیش‌دردنات)",
   "year": "۱۹۰۸",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "German battleship Schleswig-Holstein"
  }
 ],
 "IT": [
  {
   "id": "it_fucile_carcano_modello_1891",
   "name": "تفنگ کارکانو مدل ۱۸۹۱",
   "en": "Fucile Carcano modello 1891",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Carcano"
  },
  {
   "id": "it_fiat_revelli_modello_1914",
   "name": "مسلسل فیات-رولی مدل ۱۹۱۴",
   "en": "Fiat-Revelli Modello 1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Fiat-Revelli Modello 1914"
  },
  {
   "id": "it_obice_da_100_17_modello_14",
   "name": "هویتزر ۱۰۰/۱۷ مدل ۱۴",
   "en": "Obice da 100/17 modello 14",
   "role": "توپخانهٔ صحرایی",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 4000,
   "unit_label": "هر آتشبار: ۶ قبضه",
   "wiki": "Obice da 100/17 modello 14"
  },
  {
   "id": "it_fiat_3000",
   "name": "فیات ۳۰۰۰",
   "en": "Fiat 3000",
   "role": "تانک سبک",
   "year": "۱۹۲۱",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Fiat 3000"
  },
  {
   "id": "it_carro_veloce_cv_33",
   "name": "کارو وِلوچه CV 33",
   "en": "Carro Veloce CV 33",
   "role": "تانکت شناسایی",
   "year": "۱۹۳۳",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "L3/33"
  },
  {
   "id": "it_fiat_cr_30",
   "name": "فیات CR.30",
   "en": "Fiat CR.30",
   "role": "جنگنده",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Fiat CR.30"
  },
  {
   "id": "it_fiat_cr_32",
   "name": "فیات CR.32",
   "en": "Fiat CR.32",
   "role": "جنگنده",
   "year": "۱۹۳۳",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Fiat CR.32"
  },
  {
   "id": "it_savoia_marchetti_s_55",
   "name": "ساوویا-مارکتی S.55",
   "en": "Savoia-Marchetti S.55",
   "role": "بمب‌افکن و پرنده‌قایقی",
   "year": "۱۹۲۴",
   "category": "air",
   "price": 13000,
   "unit_label": "هر فروند",
   "wiki": "Savoia-Marchetti S.55"
  },
  {
   "id": "it_imam_ro_37",
   "name": "ایمام Ro.37",
   "en": "IMAM Ro.37",
   "role": "شناسایی",
   "year": "۱۹۳۳",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "IMAM Ro.37"
  },
  {
   "id": "it_andrea_doria_class",
   "name": "آندره آ دوریا",
   "en": "Andrea Doria-class",
   "role": "ناو جنگی",
   "year": "۱۹۱۶",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Andrea Doria-class battleship"
  },
  {
   "id": "it_conte_di_cavour_class",
   "name": "کنته دی کاوور",
   "en": "Conte di Cavour-class",
   "role": "ناو جنگی",
   "year": "۱۹۱۵",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Conte di Cavour-class battleship"
  },
  {
   "id": "it_trento_class",
   "name": "رزمناوهای رده تِرنتو",
   "en": "Trento-class",
   "role": "رزمناو سنگین",
   "year": "۱۹۲۹",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "Trento-class cruiser"
  },
  {
   "id": "it_zara_class",
   "name": "رزمناوهای رده زارا",
   "en": "Zara-class",
   "role": "رزمناو سنگین",
   "year": "۱۹۳۱",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "Zara-class cruiser"
  },
  {
   "id": "it_navigatori_class",
   "name": "ناوشکن‌های رده ناویگاتوری",
   "en": "Navigatori-class",
   "role": "ناوشکن",
   "year": "۱۹۳۰",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Navigatori-class destroyer"
  }
 ],
 "JP": [
  {
   "id": "jp_type_38_rifle_arisaka",
   "name": "تفنگ آریساکا تیپ ۳۸",
   "en": "Type 38 rifle (Arisaka)",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۹۰۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Type 38 rifle"
  },
  {
   "id": "jp_type_3_heavy_machine_gun",
   "name": "مسلسل سنگین تیپ ۳",
   "en": "Type 3 heavy machine gun",
   "role": "مسلسل سنگین",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Type 3 heavy machine gun"
  },
  {
   "id": "jp_type_89_i_go",
   "name": "تانک متوسط تیپ ۸۹ ای‌گو",
   "en": "Type 89 I-Go",
   "role": "تانک متوسط",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 7000,
   "unit_label": "هر دستگاه",
   "wiki": "Type 89 I-Go"
  },
  {
   "id": "jp_type_92_heavy_armoured_car",
   "name": "خودروی زرهی سنگین تیپ ۹۲",
   "en": "Type 92 heavy armoured car",
   "role": "خودروی زرهی",
   "year": "۱۹۳۲",
   "category": "land",
   "price": 3500,
   "unit_label": "هر دستگاه",
   "wiki": "Type 92 heavy armoured car"
  },
  {
   "id": "jp_type_94_tankette",
   "name": "تانکت تیپ ۹۴",
   "en": "Type 94 tankette",
   "role": "تانکت شناسایی",
   "year": "۱۹۳۴",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Type 94 tankette"
  },
  {
   "id": "jp_nakajima_type_91",
   "name": "ناکاجیما تیپ ۹۱",
   "en": "Nakajima Type 91",
   "role": "جنگندهٔ ارتش",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Nakajima Type 91"
  },
  {
   "id": "jp_nakajima_a1n",
   "name": "ناکاجیما A1N",
   "en": "Nakajima A1N",
   "role": "جنگندهٔ ناو هواپیمابر",
   "year": "۱۹۳۰",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Nakajima A1N"
  },
  {
   "id": "jp_kawasaki_type_88",
   "name": "کاواساکی تیپ ۸۸",
   "en": "Kawasaki Type 88",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Kawasaki Type 88"
  },
  {
   "id": "jp_mitsubishi_b2m",
   "name": "میتسوبیشی B2M",
   "en": "Mitsubishi B2M",
   "role": "بمب‌افکن اژدرافکن ناو هواپیمابر",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Mitsubishi B2M"
  },
  {
   "id": "jp_nagato_class",
   "name": "ناگاتو",
   "en": "Nagato-class",
   "role": "ناو جنگی",
   "year": "۱۹۲۰",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Nagato-class battleship"
  },
  {
   "id": "jp_kong_class",
   "name": "کنگو",
   "en": "Kongō-class",
   "role": "ناو جنگی",
   "year": "۱۹۱۳",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Kongō-class battleship"
  },
  {
   "id": "jp_akagi",
   "name": "آکاگی",
   "en": "Akagi",
   "role": "ناو هواپیمابر",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 90000,
   "unit_label": "هر فروند",
   "wiki": "Japanese aircraft carrier Akagi"
  },
  {
   "id": "jp_kaga",
   "name": "کاگا",
   "en": "Kaga",
   "role": "ناو هواپیمابر",
   "year": "۱۹۲۹",
   "category": "sea",
   "price": 90000,
   "unit_label": "هر فروند",
   "wiki": "Japanese aircraft carrier Kaga"
  },
  {
   "id": "jp_takao_class",
   "name": "رزمناوهای رده تاکائو",
   "en": "Takao-class",
   "role": "رزمناو سنگین",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "Takao-class cruiser"
  },
  {
   "id": "jp_fubuki_class",
   "name": "ناوشکن‌های رده فوبوکی",
   "en": "Fubuki-class",
   "role": "ناوشکن",
   "year": "۱۹۲۸",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Fubuki-class destroyer"
  }
 ],
 "GB": [
  {
   "id": "gb_short_magazine_lee_enfield_mk_iii",
   "name": "تفنگ لی-انفیلد SMLE",
   "en": "Short Magazine Lee–Enfield Mk III",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "gb_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط آب‌خنک",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "gb_lewis_gun",
   "name": "مسلسل سبک لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  },
  {
   "id": "gb_ordnance_qf_18_pounder",
   "name": "توپ ۱۸ پوندی",
   "en": "Ordnance QF 18-pounder",
   "role": "توپخانهٔ صحرایی",
   "year": "۱۹۰۴",
   "category": "land",
   "price": 4000,
   "unit_label": "هر آتشبار: ۶ قبضه",
   "wiki": "Ordnance QF 18-pounder"
  },
  {
   "id": "gb_vickers_medium_mark_ii",
   "name": "تانک متوسط ویکرز مارک ۲",
   "en": "Vickers Medium Mark II",
   "role": "تانک متوسط",
   "year": "۱۹۲۵",
   "category": "land",
   "price": 7000,
   "unit_label": "هر دستگاه",
   "wiki": "Vickers Medium Mark II"
  },
  {
   "id": "gb_carden_loyd_tankette",
   "name": "تانکت کاردن-لوید",
   "en": "Carden-Loyd tankette",
   "role": "تانکت",
   "year": "۱۹۲۶",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Carden-Loyd tankette"
  },
  {
   "id": "gb_hawker_fury",
   "name": "هاوکر فیوری",
   "en": "Hawker Fury",
   "role": "جنگنده",
   "year": "۱۹۳۱",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Fury"
  },
  {
   "id": "gb_bristol_bulldog",
   "name": "بریستول بولداگ",
   "en": "Bristol Bulldog",
   "role": "جنگنده",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Bristol Bulldog"
  },
  {
   "id": "gb_hawker_hart",
   "name": "هاوکر هارت",
   "en": "Hawker Hart",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۳۰",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Hart"
  },
  {
   "id": "gb_handley_page_heyford",
   "name": "هندلی پیج هیفورد",
   "en": "Handley Page Heyford",
   "role": "بمب‌افکن سنگین",
   "year": "۱۹۳۳",
   "category": "air",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Handley Page Heyford"
  },
  {
   "id": "gb_supermarine_southampton",
   "name": "سوپرمارین ساوتهمپتون",
   "en": "Supermarine Southampton",
   "role": "پرنده‌قایقی گشتی",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 13000,
   "unit_label": "هر فروند",
   "wiki": "Supermarine Southampton"
  },
  {
   "id": "gb_hms_hood",
   "name": "اچ‌ام‌اس هود",
   "en": "HMS Hood",
   "role": "رزم‌ناو (battlecruiser)",
   "year": "۱۹۲۰",
   "category": "sea",
   "price": 70000,
   "unit_label": "هر فروند",
   "wiki": "HMS Hood (51)"
  },
  {
   "id": "gb_nelson_class",
   "name": "ناوهای جنگی رده نلسون",
   "en": "Nelson-class",
   "role": "ناو جنگی",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Nelson-class battleship"
  },
  {
   "id": "gb_queen_elizabeth_class",
   "name": "ناوهای جنگی رده الیزابت ملکه",
   "en": "Queen Elizabeth-class",
   "role": "ناو جنگی",
   "year": "۱۹۱۵",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Queen Elizabeth-class battleship"
  },
  {
   "id": "gb_hms_courageous",
   "name": "اچ‌ام‌اس کاریجس",
   "en": "HMS Courageous",
   "role": "ناو هواپیمابر",
   "year": "۱۹۲۸",
   "category": "sea",
   "price": 90000,
   "unit_label": "هر فروند",
   "wiki": "HMS Courageous (50)"
  },
  {
   "id": "gb_county_class",
   "name": "رزمناوهای رده کانتی",
   "en": "County-class",
   "role": "رزمناو سنگین",
   "year": "۱۹۲۸",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "County-class cruiser"
  }
 ],
 "US": [
  {
   "id": "us_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "us_m1918_browning_automatic_rifle",
   "name": "تفنگ خودکار براونینگ BAR",
   "en": "M1918 Browning Automatic Rifle",
   "role": "تفنگ خودکار",
   "year": "۱۹۱۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1918 Browning Automatic Rifle"
  },
  {
   "id": "us_m1917_browning_machine_gun",
   "name": "مسلسل براونینگ M1917",
   "en": "M1917 Browning machine gun",
   "role": "مسلسل متوسط آب‌خنک",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "M1917 Browning machine gun"
  },
  {
   "id": "us_m1917_light_tank",
   "name": "تانک سبک M1917",
   "en": "M1917 light tank",
   "role": "تانک سبک",
   "year": "۱۹۱۸",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "M1917 light tank"
  },
  {
   "id": "us_mark_viii_tank",
   "name": "تانک سنگین مارک ۸ (لیبرتی)",
   "en": "Mark VIII tank",
   "role": "تانک سنگین",
   "year": "۱۹۱۹",
   "category": "land",
   "price": 9000,
   "unit_label": "هر دستگاه",
   "wiki": "Mark VIII tank"
  },
  {
   "id": "us_boeing_p_12",
   "name": "بوئینگ P-12",
   "en": "Boeing P-12",
   "role": "جنگنده",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Boeing P-12"
  },
  {
   "id": "us_curtiss_p_6_hawk",
   "name": "کرتیس P-6 هاوک",
   "en": "Curtiss P-6 Hawk",
   "role": "جنگنده",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Curtiss P-6 Hawk"
  },
  {
   "id": "us_martin_b_10",
   "name": "مارتین B-10",
   "en": "Martin B-10",
   "role": "بمب‌افکن",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Martin B-10"
  },
  {
   "id": "us_boeing_f4b",
   "name": "بوئینگ F4B",
   "en": "Boeing F4B",
   "role": "جنگندهٔ نیروی دریایی",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Boeing F4B"
  },
  {
   "id": "us_uss_lexington_cv_2",
   "name": "یو‌اس‌اس لکسینگتون",
   "en": "USS Lexington (CV-2)",
   "role": "ناو هواپیمابر",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 90000,
   "unit_label": "هر فروند",
   "wiki": "USS Lexington (CV-2)"
  },
  {
   "id": "us_uss_saratoga_cv_3",
   "name": "یو‌اس‌اس ساراتوگا",
   "en": "USS Saratoga (CV-3)",
   "role": "ناو هواپیمابر",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 90000,
   "unit_label": "هر فروند",
   "wiki": "USS Saratoga (CV-3)"
  },
  {
   "id": "us_colorado_class",
   "name": "ناوهای جنگی رده کلرادو",
   "en": "Colorado-class",
   "role": "ناو جنگی",
   "year": "۱۹۲۳",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Colorado-class battleship"
  },
  {
   "id": "us_pensacola_class",
   "name": "رزمناوهای رده پنساکولا",
   "en": "Pensacola-class",
   "role": "رزمناو سنگین",
   "year": "۱۹۳۰",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "Pensacola-class cruiser"
  },
  {
   "id": "us_clemson_class",
   "name": "ناوشکن‌های رده کلمسون",
   "en": "Clemson-class",
   "role": "ناوشکن",
   "year": "۱۹۱۹",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Clemson-class destroyer"
  }
 ],
 "FR": [
  {
   "id": "fr_fusil_lebel_mod_le_1886",
   "name": "تفنگ لبل مدل ۱۸۸۶",
   "en": "Fusil Lebel modèle 1886",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۸۶",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lebel Model 1886 rifle"
  },
  {
   "id": "fr_fusil_berthier",
   "name": "تفنگ برتیه",
   "en": "Fusil Berthier",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Berthier rifle"
  },
  {
   "id": "fr_hotchkiss_mod_le_1914",
   "name": "مسلسل هاچکیس مدل ۱۹۱۴",
   "en": "Hotchkiss modèle 1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "fr_canon_de_75_mod_le_1897",
   "name": "توپ ۷۵ میلی‌متری مدل ۱۸۹۷",
   "en": "Canon de 75 modèle 1897",
   "role": "توپخانهٔ صحرایی",
   "year": "۱۸۹۷",
   "category": "land",
   "price": 4000,
   "unit_label": "هر آتشبار: ۶ قبضه",
   "wiki": "Canon de 75 modèle 1897"
  },
  {
   "id": "fr_renault_ft",
   "name": "رنو FT",
   "en": "Renault FT",
   "role": "تانک سبک",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Renault FT"
  },
  {
   "id": "fr_char_d1",
   "name": "شار D1",
   "en": "Char D1",
   "role": "تانک پیاده‌نظام",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 6000,
   "unit_label": "هر دستگاه",
   "wiki": "Char D1"
  },
  {
   "id": "fr_char_b1",
   "name": "شار B1",
   "en": "Char B1",
   "role": "تانک سنگین؛ نمونه‌های اولیه، تولید از ۱۹۳۵",
   "year": "۱۹۳۵",
   "category": "land",
   "price": 9000,
   "unit_label": "هر دستگاه",
   "wiki": "Char B1"
  },
  {
   "id": "fr_morane_saulnier_m_s_225",
   "name": "مورَن-سولنیه MS.225",
   "en": "Morane-Saulnier M.S.225",
   "role": "جنگنده",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Morane-Saulnier M.S.225"
  },
  {
   "id": "fr_potez_25",
   "name": "پوتز ۲۵",
   "en": "Potez 25",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Potez 25"
  },
  {
   "id": "fr_bloch_mb_200",
   "name": "بلوک MB.200",
   "en": "Bloch MB.200",
   "role": "بمب‌افکن",
   "year": "۱۹۳۳",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Bloch MB.200"
  },
  {
   "id": "fr_breguet_19",
   "name": "برگه ۱۹",
   "en": "Breguet 19",
   "role": "شناسایی و بمب‌افکن",
   "year": "۱۹۲۲",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Breguet 19"
  },
  {
   "id": "fr_courbet_class",
   "name": "ناوهای جنگی رده کوربه",
   "en": "Courbet-class",
   "role": "ناو جنگی",
   "year": "۱۹۱۴",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Courbet-class battleship"
  },
  {
   "id": "fr_bretagne_class",
   "name": "ناوهای جنگی رده برتانی",
   "en": "Bretagne-class",
   "role": "ناو جنگی",
   "year": "۱۹۱۵",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Bretagne-class battleship"
  },
  {
   "id": "fr_b_arn",
   "name": "بئارن",
   "en": "Béarn",
   "role": "ناو هواپیمابر",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 90000,
   "unit_label": "هر فروند",
   "wiki": "French aircraft carrier Béarn"
  },
  {
   "id": "fr_duquesne_class",
   "name": "رزمناوهای رده دوکن",
   "en": "Duquesne-class",
   "role": "رزمناو سنگین",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "Duquesne-class cruiser"
  },
  {
   "id": "fr_dunkerque",
   "name": "دانکرک (در حال ساخت)",
   "en": "Dunkerque",
   "role": "ناو جنگی؛ خوابانده‌شده در ۱۹۳۲، پیش از تکمیل",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Dunkerque-class battleship"
  }
 ],
 "SU": [
  {
   "id": "su_mosin_nagant_m1891_30",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant M1891/30",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "su_pm_m1910",
   "name": "مسلسل ماکسیم PM M1910",
   "en": "PM M1910",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "PM M1910"
  },
  {
   "id": "su_dp_27",
   "name": "مسلسل سبک دگتیارف DP-27",
   "en": "DP-27",
   "role": "مسلسل سبک",
   "year": "۱۹۲۸",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "DP-27"
  },
  {
   "id": "su_t_27",
   "name": "تانکت T-27",
   "en": "T-27",
   "role": "تانکت",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "T-27 tankette"
  },
  {
   "id": "su_t_26",
   "name": "تانک سبک T-26",
   "en": "T-26",
   "role": "تانک سبک",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "T-26"
  },
  {
   "id": "su_bt_2_bt_5",
   "name": "تانک سریع BT",
   "en": "BT-2 / BT-5",
   "role": "تانک سریع",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 6000,
   "unit_label": "هر دستگاه",
   "wiki": "BT tank"
  },
  {
   "id": "su_t_28",
   "name": "تانک متوسط T-28",
   "en": "T-28",
   "role": "تانک متوسط چندبرجکی",
   "year": "۱۹۳۳",
   "category": "land",
   "price": 7000,
   "unit_label": "هر دستگاه",
   "wiki": "T-28"
  },
  {
   "id": "su_t_35",
   "name": "تانک سنگین T-35",
   "en": "T-35",
   "role": "تانک سنگین پنج‌برجکی",
   "year": "۱۹۳۳",
   "category": "land",
   "price": 9000,
   "unit_label": "هر دستگاه",
   "wiki": "T-35"
  },
  {
   "id": "su_polikarpov_i_5",
   "name": "پولیکارپوف I-5",
   "en": "Polikarpov I-5",
   "role": "جنگنده",
   "year": "۱۹۳۱",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Polikarpov I-5"
  },
  {
   "id": "su_polikarpov_i_16",
   "name": "پولیکارپوف I-16",
   "en": "Polikarpov I-16",
   "role": "جنگندهٔ تک‌باله؛ ورود به خدمت ۱۹۳۴",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Polikarpov I-16"
  },
  {
   "id": "su_polikarpov_r_5",
   "name": "پولیکارپوف R-5",
   "en": "Polikarpov R-5",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Polikarpov R-5"
  },
  {
   "id": "su_tupolev_tb_3",
   "name": "توپولف TB-3",
   "en": "Tupolev TB-3",
   "role": "بمب‌افکن سنگین چهارموتوره",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Tupolev TB-3"
  },
  {
   "id": "su_marat",
   "name": "ماراط",
   "en": "Marat",
   "role": "ناو جنگی (ناوگان بالتیک)",
   "year": "۱۹۱۴",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Soviet battleship Marat"
  },
  {
   "id": "su_parizhskaya_kommuna",
   "name": "پاریژسکایا کمونا",
   "en": "Parizhskaya Kommuna",
   "role": "ناو جنگی (ناوگان دریای سیاه)",
   "year": "۱۹۱۴",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Soviet battleship Parizhskaya Kommuna"
  },
  {
   "id": "su_krasny_kavkaz",
   "name": "کراسنی کاوکاز",
   "en": "Krasny Kavkaz",
   "role": "رزمناو سبک",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "Soviet cruiser Krasny Kavkaz"
  },
  {
   "id": "su_shchuka_class_shch",
   "name": "زیردریایی‌های رده شچوکا",
   "en": "Shchuka-class (Shch)",
   "role": "زیردریایی",
   "year": "۱۹۳۰",
   "category": "sea",
   "price": 22000,
   "unit_label": "هر فروند",
   "wiki": "Shchuka-class submarine"
  }
 ],
 "PL": [
  {
   "id": "pl_karabin_mauser_wz_98",
   "name": "تفنگ ماوزر wz. 98",
   "en": "Karabin Mauser wz. 98",
   "role": "تفنگ استاندارد پیاده‌نظام",
   "year": "۱۹۱۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "pl_armata_75_mm_wz_1897",
   "name": "توپ ۷۵ میلی‌متری wz. 1897",
   "en": "Armata 75 mm wz. 1897",
   "role": "توپخانهٔ صحرایی",
   "year": "۱۸۹۷",
   "category": "land",
   "price": 4000,
   "unit_label": "هر آتشبار: ۶ قبضه",
   "wiki": "Canon de 75 modèle 1897"
  },
  {
   "id": "pl_renault_ft",
   "name": "رنو FT",
   "en": "Renault FT",
   "role": "تانک سبک",
   "year": "۱۹۱۹",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Renault FT"
  },
  {
   "id": "pl_tk_3",
   "name": "تانکت TK-3",
   "en": "TK-3",
   "role": "تانکت",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "TK-3"
  },
  {
   "id": "pl_vickers_6_ton_mk_e",
   "name": "ویکرز ۶ تنی (نمونهٔ E)",
   "en": "Vickers 6-Ton Mk E",
   "role": "تانک سبک وارداتی",
   "year": "۱۹۳۳",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Vickers 6-Ton"
  },
  {
   "id": "pl_pzl_p_7",
   "name": "پ‌زد‌ال P.7",
   "en": "PZL P.7",
   "role": "جنگنده",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "PZL P.7"
  },
  {
   "id": "pl_pzl_p_11",
   "name": "پ‌زد‌ال P.11",
   "en": "PZL P.11",
   "role": "جنگندهٔ بال مرغ‌دریایی",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "PZL P.11"
  },
  {
   "id": "pl_breguet_19",
   "name": "برگه ۱۹",
   "en": "Breguet 19",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Breguet 19"
  },
  {
   "id": "pl_orp_burza_orp_wicher",
   "name": "ناوشکن‌های رده ویخر (بوژا و ویخر)",
   "en": "ORP Burza / ORP Wicher",
   "role": "ناوشکن",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Wicher-class destroyer"
  },
  {
   "id": "pl_wilk_class",
   "name": "زیردریایی‌های رده ویلک",
   "en": "Wilk-class",
   "role": "زیردریایی",
   "year": "۱۹۳۱",
   "category": "sea",
   "price": 22000,
   "unit_label": "هر فروند",
   "wiki": "Wilk-class submarine"
  },
  {
   "id": "pl_orp_genera_haller",
   "name": "ناوچهٔ ژنرال هالر",
   "en": "ORP Generał Haller",
   "role": "ناوچهٔ توپدار",
   "year": "۱۹۲۰",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "ORP Generał Haller"
  }
 ],
 "CN": [
  {
   "id": "cn_hanyang_type_88",
   "name": "تفنگ هانیانگ ۸۸",
   "en": "Hanyang Type 88",
   "role": "تفنگ ساخت کارخانهٔ هانیانگ (بر پایهٔ ماوزر گِوِر ۸۸)",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Hanyang 88"
  },
  {
   "id": "cn_mauser_c96",
   "name": "ماوزر C96",
   "en": "Mauser C96",
   "role": "تپانچهٔ پرکاربرد افسران و گارد",
   "year": "۱۸۹۶",
   "category": "land",
   "price": 400,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mauser C96"
  },
  {
   "id": "cn_carden_loyd_tankette",
   "name": "تانکت کاردن-لوید",
   "en": "Carden-Loyd tankette",
   "role": "تانکت وارداتی",
   "year": "۱۹۳۰",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Carden-Loyd tankette"
  },
  {
   "id": "cn_curtiss_hawk_ii",
   "name": "کرتیس هاوک ۲",
   "en": "Curtiss Hawk II",
   "role": "جنگندهٔ وارداتی",
   "year": "۱۹۳۳",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Curtiss Hawk II"
  },
  {
   "id": "cn_ning_hai",
   "name": "نینگ های",
   "en": "Ning Hai",
   "role": "رزمناو سبک",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "Chinese cruiser Ning Hai"
  },
  {
   "id": "cn_chao_ho",
   "name": "چائو هو",
   "en": "Chao Ho",
   "role": "رزمناو سبک",
   "year": "۱۹۱۲",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "Chinese cruiser Chao Ho"
  }
 ],
 "TR": [
  {
   "id": "tr_renault_ft",
   "name": "رنو FT",
   "en": "Renault FT",
   "role": "تانک سبک",
   "year": "۱۹۲۰",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Renault FT"
  },
  {
   "id": "tr_yavuz_sultan_selim_ex_goeben",
   "name": "یاووز (گوبن سابق)",
   "en": "Yavuz Sultan Selim (ex-Goeben)",
   "role": "رزم‌ناو (battlecruiser) و گوهر ناوگان",
   "year": "۱۹۱۱",
   "category": "sea",
   "price": 70000,
   "unit_label": "هر فروند",
   "wiki": "SMS Goeben"
  },
  {
   "id": "tr_hamidiye",
   "name": "حمیدیه",
   "en": "Hamidiye",
   "role": "رزمناو سبک",
   "year": "۱۹۰۳",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "Ottoman cruiser Hamidiye"
  }
 ],
 "HU": [
  {
   "id": "hu_mannlicher_m1895",
   "name": "تفنگ مانلیشر M1895",
   "en": "Mannlicher M1895",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher M1895"
  },
  {
   "id": "hu_schwarzlose_mg_m_07_12",
   "name": "مسلسل شوارتسلوزه",
   "en": "Schwarzlose MG M.07/12",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Schwarzlose MG M.07/12"
  },
  {
   "id": "hu_carden_loyd_tankette",
   "name": "تانکت کاردن-لوید",
   "en": "Carden-Loyd tankette",
   "role": "تانکت",
   "year": "۱۹۳۰",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Carden-Loyd tankette"
  },
  {
   "id": "hu_toldi_i",
   "name": "تانک سبک تولدی",
   "en": "Toldi I",
   "role": "تانک سبک",
   "year": "۱۹۳۸",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "38M Toldi"
  },
  {
   "id": "hu_fiat_cr_32",
   "name": "فیات CR.32",
   "en": "Fiat CR.32",
   "role": "جنگنده",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Fiat CR.32"
  }
 ],
 "RO": [
  {
   "id": "ro_mannlicher_m1893",
   "name": "تفنگ مانلیشر M1893",
   "en": "Mannlicher M1893",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher M1893"
  },
  {
   "id": "ro_zb_vz_26",
   "name": "مسلسل سبک ZB vz. 26",
   "en": "ZB vz. 26",
   "role": "مسلسل سبک",
   "year": "۱۹۲۶",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "ZB vz. 26"
  },
  {
   "id": "ro_renault_ft",
   "name": "رنو FT",
   "en": "Renault FT",
   "role": "تانک سبک",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Renault FT"
  },
  {
   "id": "ro_pzl_p_11",
   "name": "پ‌زد‌ال P.11",
   "en": "PZL P.11",
   "role": "جنگنده",
   "year": "۱۹۳۳",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "PZL P.11"
  },
  {
   "id": "ro_regele_ferdinand",
   "name": "ناوشکن رژله فردیناند",
   "en": "Regele Ferdinand",
   "role": "ناوشکن",
   "year": "۱۹۳۰",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Romanian destroyer Regele Ferdinand"
  }
 ],
 "BG": [
  {
   "id": "bg_mannlicher_m1895",
   "name": "تفنگ مانلیشر M1895",
   "en": "Mannlicher M1895",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher M1895"
  },
  {
   "id": "bg_maxim_gun",
   "name": "مسلسل ماکسیم",
   "en": "Maxim gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Maxim gun"
  },
  {
   "id": "bg_avia_b_534",
   "name": "آویا B-534",
   "en": "Avia B-534",
   "role": "جنگنده",
   "year": "۱۹۳۸",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Avia B-534"
  },
  {
   "id": "bg_drazki",
   "name": "اژدرافکن دراژکی",
   "en": "Drazki",
   "role": "ناو اژدرافکن",
   "year": "۱۹۰۸",
   "category": "sea",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Bulgarian torpedo boat Drazki"
  }
 ],
 "FI": [
  {
   "id": "fi_mosin_nagant",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "fi_suomi_kp_31",
   "name": "مسلسل دستی سومی KP/-31",
   "en": "Suomi KP/-31",
   "role": "مسلسل دستی",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Suomi KP/-31"
  },
  {
   "id": "fi_vickers_6_ton",
   "name": "ویکرز ۶ تنی",
   "en": "Vickers 6-Ton",
   "role": "تانک سبک",
   "year": "۱۹۳۳",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Vickers 6-Ton"
  },
  {
   "id": "fi_fokker_d_xxi",
   "name": "فوکر D.XXI",
   "en": "Fokker D.XXI",
   "role": "جنگنده",
   "year": "۱۹۳۶",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Fokker D.XXI"
  },
  {
   "id": "fi_v_in_m_inen",
   "name": "وایناموینن",
   "en": "Väinämöinen",
   "role": "ناو دفاع ساحلی",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 30000,
   "unit_label": "هر فروند",
   "wiki": "Finnish coastal defence ship Väinämöinen"
  }
 ],
 "TH": [
  {
   "id": "th_siamese_mauser_type_46",
   "name": "تفنگ ماوزر تیپ ۴۶",
   "en": "Siamese Mauser Type 46",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "th_carden_loyd_tankette",
   "name": "تانکت کاردن-لوید",
   "en": "Carden-Loyd tankette",
   "role": "تانکت",
   "year": "۱۹۳۰",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Carden-Loyd tankette"
  },
  {
   "id": "th_curtiss_hawk_iii",
   "name": "کرتیس هاوک ۳",
   "en": "Curtiss Hawk III",
   "role": "جنگنده",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Curtiss Hawk III"
  },
  {
   "id": "th_htms_thonburi",
   "name": "تونبوری",
   "en": "HTMS Thonburi",
   "role": "ناو دفاع ساحلی",
   "year": "۱۹۳۸",
   "category": "sea",
   "price": 30000,
   "unit_label": "هر فروند",
   "wiki": "HTMS Thonburi"
  }
 ],
 "CA": [
  {
   "id": "ca_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "ca_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "ca_armstrong_whitworth_siskin",
   "name": "آرمسترانگ ویتورث سیسکین",
   "en": "Armstrong Whitworth Siskin",
   "role": "جنگنده",
   "year": "۱۹۲۷",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Armstrong Whitworth Siskin"
  },
  {
   "id": "ca_saguenay_class",
   "name": "ناوشکن‌های رده ساگنی",
   "en": "Saguenay-class",
   "role": "ناوشکن",
   "year": "۱۹۳۱",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Saguenay-class destroyer"
  }
 ],
 "AU": [
  {
   "id": "au_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "au_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "au_hawker_demon",
   "name": "هاوکر دمون",
   "en": "Hawker Demon",
   "role": "جنگنده",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Demon"
  },
  {
   "id": "au_hmas_australia",
   "name": "اچ‌ام‌ای‌اس استرالیا",
   "en": "HMAS Australia",
   "role": "رزمناو سنگین",
   "year": "۱۹۲۸",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "HMAS Australia (D84)"
  }
 ],
 "NZ": [
  {
   "id": "nz_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "nz_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "nz_vickers_vildebeest",
   "name": "ویکرز ویلدبیست",
   "en": "Vickers Vildebeest",
   "role": "بمب‌افکن اژدرافکن",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Vickers Vildebeest"
  },
  {
   "id": "nz_hms_achilles",
   "name": "اچ‌ام‌اس آشیلیز",
   "en": "HMS Achilles",
   "role": "رزمناو سبک",
   "year": "۱۹۳۶",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "HMS Achilles (70)"
  }
 ],
 "IN": [
  {
   "id": "in_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "in_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "in_westland_wapiti",
   "name": "وستلند وپیتی",
   "en": "Westland Wapiti",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۲۷",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Westland Wapiti"
  }
 ],
 "ZA": [
  {
   "id": "za_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "za_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "za_hawker_hartbees",
   "name": "هاوکر هارتبیس",
   "en": "Hawker Hartbees",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Hartbees"
  }
 ],
 "NL": [
  {
   "id": "nl_mannlicher_m1895",
   "name": "تفنگ مانلیشر M1895",
   "en": "Mannlicher M1895",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher M1895"
  },
  {
   "id": "nl_lewis_gun",
   "name": "مسلسل سبک لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  },
  {
   "id": "nl_fokker_d_xvii",
   "name": "فوکر D.XVII",
   "en": "Fokker D.XVII",
   "role": "جنگنده",
   "year": "۱۹۳۱",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Fokker D.XVII"
  },
  {
   "id": "nl_hnlms_de_ruyter",
   "name": "رزمناو دی رویتر",
   "en": "HNLMS De Ruyter",
   "role": "رزمناو سبک",
   "year": "۱۹۳۶",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "HNLMS De Ruyter (1935)"
  }
 ],
 "BE": [
  {
   "id": "be_fn_mauser_model_1889",
   "name": "تفنگ ماوزر مدل ۱۸۸۹",
   "en": "FN Mauser Model 1889",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۸۹",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "be_renault_ft",
   "name": "رنو FT",
   "en": "Renault FT",
   "role": "تانک سبک",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Renault FT"
  },
  {
   "id": "be_fairey_fox",
   "name": "فیری فاکس",
   "en": "Fairey Fox",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Fairey Fox"
  }
 ],
 "NO": [
  {
   "id": "no_krag_j_rgensen",
   "name": "تفنگ کراگ-یورگنسن",
   "en": "Krag–Jørgensen",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۸۹",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Krag–Jørgensen"
  },
  {
   "id": "no_fokker_c_v",
   "name": "فوکر C.V",
   "en": "Fokker C.V",
   "role": "شناسایی",
   "year": "۱۹۲۶",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Fokker C.V"
  },
  {
   "id": "no_eidsvold_class",
   "name": "ناوهای دفاع ساحلی رده آیدسوول",
   "en": "Eidsvold-class",
   "role": "ناو دفاع ساحلی",
   "year": "۱۹۰۰",
   "category": "sea",
   "price": 30000,
   "unit_label": "هر فروند",
   "wiki": "Eidsvold-class coastal defence ship"
  }
 ],
 "DK": [
  {
   "id": "dk_krag_j_rgensen",
   "name": "تفنگ کراگ-یورگنسن",
   "en": "Krag–Jørgensen",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۸۹",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Krag–Jørgensen"
  },
  {
   "id": "dk_madsen_machine_gun",
   "name": "مسلسل مادسن",
   "en": "Madsen machine gun",
   "role": "مسلسل سبک",
   "year": "۱۹۰۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Madsen machine gun"
  },
  {
   "id": "dk_fokker_c_v",
   "name": "فوکر C.V",
   "en": "Fokker C.V",
   "role": "شناسایی",
   "year": "۱۹۲۶",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Fokker C.V"
  },
  {
   "id": "dk_hdms_niels_juel",
   "name": "نیلس یول",
   "en": "HDMS Niels Juel",
   "role": "ناو دفاع ساحلی",
   "year": "۱۹۲۳",
   "category": "sea",
   "price": 30000,
   "unit_label": "هر فروند",
   "wiki": "HDMS Niels Juel (1918)"
  }
 ],
 "GR": [
  {
   "id": "gr_mannlicher_sch_nauer",
   "name": "تفنگ مانلیشر-شونائور",
   "en": "Mannlicher–Schönauer",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher–Schönauer"
  },
  {
   "id": "gr_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "gr_potez_25",
   "name": "پوتز ۲۵",
   "en": "Potez 25",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Potez 25"
  },
  {
   "id": "gr_georgios_averof",
   "name": "رزمناو گئورگیوس آوروف",
   "en": "Georgios Averof",
   "role": "رزمناو زرهی",
   "year": "۱۹۱۱",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "Greek cruiser Georgios Averof"
  }
 ],
 "YU": [
  {
   "id": "yu_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "yu_zb_vz_26",
   "name": "مسلسل سبک ZB vz. 26",
   "en": "ZB vz. 26",
   "role": "مسلسل سبک",
   "year": "۱۹۲۶",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "ZB vz. 26"
  },
  {
   "id": "yu_ikarus_ik_2",
   "name": "ایکاروس IK-2",
   "en": "Ikarus IK-2",
   "role": "جنگنده",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Ikarus IK-2"
  },
  {
   "id": "yu_dubrovnik",
   "name": "ناوشکن دوبروونیک",
   "en": "Dubrovnik",
   "role": "ناوشکن",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 20000,
   "unit_label": "هر فروند",
   "wiki": "Yugoslav destroyer Dubrovnik"
  }
 ],
 "CZ": [
  {
   "id": "cz_zb_vz_26",
   "name": "مسلسل سبک ZB vz. 26",
   "en": "ZB vz. 26",
   "role": "مسلسل سبک",
   "year": "۱۹۲۶",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "ZB vz. 26"
  },
  {
   "id": "cz_lt_vz_34",
   "name": "تانک سبک LT vz. 34",
   "en": "LT vz. 34",
   "role": "تانک سبک",
   "year": "۱۹۳۴",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "LT vz. 34"
  },
  {
   "id": "cz_lt_vz_35",
   "name": "تانک سبک LT vz. 35",
   "en": "LT vz. 35",
   "role": "تانک سبک",
   "year": "۱۹۳۵",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "LT vz. 35"
  },
  {
   "id": "cz_avia_b_534",
   "name": "آویا B-534",
   "en": "Avia B-534",
   "role": "جنگنده",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Avia B-534"
  }
 ],
 "LU": [
  {
   "id": "lu_lebel_model_1886",
   "name": "تفنگ لبل",
   "en": "Lebel Model 1886",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۸۶",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lebel Model 1886 rifle"
  }
 ],
 "BR": [
  {
   "id": "br_mauser_model_1908",
   "name": "تفنگ ماوزر مدل ۱۹۰۸",
   "en": "Mauser Model 1908",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "br_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "br_curtiss_falcon",
   "name": "کرتیس فالکن",
   "en": "Curtiss Falcon",
   "role": "شناسایی",
   "year": "۱۹۲۷",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Curtiss Falcon"
  },
  {
   "id": "br_minas_geraes",
   "name": "میناس جرایس",
   "en": "Minas Geraes",
   "role": "ناو جنگی",
   "year": "۱۹۱۰",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Brazilian battleship Minas Geraes"
  }
 ],
 "MX": [
  {
   "id": "mx_mexican_mauser",
   "name": "تفنگ ماوزر مکزیکی",
   "en": "Mexican Mauser",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۳۶",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "mx_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "mx_vought_o2u_corsair",
   "name": "وات O2U کورسر",
   "en": "Vought O2U Corsair",
   "role": "شناسایی",
   "year": "۱۹۳۰",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Vought O2U Corsair"
  }
 ],
 "AR": [
  {
   "id": "ar_mauser_model_1909",
   "name": "تفنگ ماوزر مدل ۱۹۰۹",
   "en": "Mauser Model 1909",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۹",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "ar_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "ar_dewoitine_d_21",
   "name": "دووتین D.21",
   "en": "Dewoitine D.21",
   "role": "جنگنده",
   "year": "۱۹۳۰",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Dewoitine D.21"
  },
  {
   "id": "ar_ara_rivadavia",
   "name": "ریواداویا",
   "en": "ARA Rivadavia",
   "role": "ناو جنگی",
   "year": "۱۹۱۴",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "ARA Rivadavia"
  }
 ],
 "CL": [
  {
   "id": "cl_mauser_model_1912",
   "name": "تفنگ ماوزر مدل ۱۹۱۲",
   "en": "Mauser Model 1912",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "cl_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "cl_almirante_latorre",
   "name": "آلمیرانته لاتوره",
   "en": "Almirante Latorre",
   "role": "ناو جنگی",
   "year": "۱۹۱۵",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Chilean battleship Almirante Latorre"
  }
 ],
 "CO": [
  {
   "id": "co_mauser_model_1912",
   "name": "تفنگ ماوزر مدل ۱۹۱۲",
   "en": "Mauser Model 1912",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "co_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "PE": [
  {
   "id": "pe_mauser_model_1909",
   "name": "تفنگ ماوزر مدل ۱۹۰۹",
   "en": "Mauser Model 1909",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۹",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "pe_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "pe_vought_o2u_corsair",
   "name": "وات O2U کورسر",
   "en": "Vought O2U Corsair",
   "role": "شناسایی",
   "year": "۱۹۳۰",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Vought O2U Corsair"
  },
  {
   "id": "pe_bap_almirante_grau",
   "name": "آلمیرانته گراو",
   "en": "BAP Almirante Grau",
   "role": "رزمناو سبک",
   "year": "۱۹۰۶",
   "category": "sea",
   "price": 35000,
   "unit_label": "هر فروند",
   "wiki": "BAP Almirante Grau"
  }
 ],
 "VE": [
  {
   "id": "ve_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "ve_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "CU": [
  {
   "id": "cu_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "cu_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  }
 ],
 "EE": [
  {
   "id": "ee_mosin_nagant",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "ee_maxim_gun",
   "name": "مسلسل ماکسیم",
   "en": "Maxim gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Maxim gun"
  },
  {
   "id": "ee_kalev",
   "name": "زیردریایی کالِو",
   "en": "Kalev",
   "role": "زیردریایی",
   "year": "۱۹۳۶",
   "category": "sea",
   "price": 22000,
   "unit_label": "هر فروند",
   "wiki": "Estonian submarine Kalev"
  }
 ],
 "LV": [
  {
   "id": "lv_mosin_nagant",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "lv_maxim_gun",
   "name": "مسلسل ماکسیم",
   "en": "Maxim gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Maxim gun"
  },
  {
   "id": "lv_gloster_gladiator",
   "name": "گلاستر گلادیاتور",
   "en": "Gloster Gladiator",
   "role": "جنگنده",
   "year": "۱۹۳۸",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Gloster Gladiator"
  },
  {
   "id": "lv_ronis",
   "name": "زیردریایی رونیس",
   "en": "Ronis",
   "role": "زیردریایی",
   "year": "۱۹۲۶",
   "category": "sea",
   "price": 22000,
   "unit_label": "هر فروند",
   "wiki": "Latvian submarine Ronis"
  }
 ],
 "LT": [
  {
   "id": "lt_mosin_nagant",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "lt_maxim_gun",
   "name": "مسلسل ماکسیم",
   "en": "Maxim gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Maxim gun"
  },
  {
   "id": "lt_anbo_iv",
   "name": "آنبو IV",
   "en": "ANBO-IV",
   "role": "شناسایی",
   "year": "۱۹۳۱",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "ANBO-IV"
  },
  {
   "id": "lt_prezidentas_smetona",
   "name": "پرزیدنتاس اسمتونا",
   "en": "Prezidentas Smetona",
   "role": "ناوچهٔ توپدار",
   "year": "۱۹۲۷",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "Prezidentas Smetona"
  }
 ],
 "TB": [
  {
   "id": "tb_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "tb_lewis_gun",
   "name": "مسلسل سبک لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  }
 ],
 "NP": [
  {
   "id": "np_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "np_martini_henry",
   "name": "تفنگ مارتینی-هنری",
   "en": "Martini–Henry",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۷۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Martini–Henry"
  }
 ],
 "BT": [
  {
   "id": "bt_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "bt_martini_henry",
   "name": "تفنگ مارتینی-هنری",
   "en": "Martini–Henry",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۷۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Martini–Henry"
  }
 ],
 "YE": [
  {
   "id": "ye_carcano_m1891",
   "name": "تفنگ کارکانو",
   "en": "Carcano M1891",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Carcano"
  },
  {
   "id": "ye_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  }
 ],
 "OM": [
  {
   "id": "om_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "om_martini_henry",
   "name": "تفنگ مارتینی-هنری",
   "en": "Martini–Henry",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۷۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Martini–Henry"
  }
 ],
 "IS": [
  {
   "id": "is_icgv_inn",
   "name": "گشتی گارد ساحلی اوتین",
   "en": "ICGV Óðinn",
   "role": "کشتی گارد ساحلی",
   "year": "۱۹۲۶",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "ICGV Óðinn"
  }
 ],
 "AL": [
  {
   "id": "al_mannlicher_m1895",
   "name": "تفنگ مانلیشر M1895",
   "en": "Mannlicher M1895",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher M1895"
  },
  {
   "id": "al_schwarzlose_mg_m_07_12",
   "name": "مسلسل شوارتسلوزه",
   "en": "Schwarzlose MG M.07/12",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Schwarzlose MG M.07/12"
  }
 ],
 "UY": [
  {
   "id": "uy_mauser_model_1895",
   "name": "تفنگ ماوزر مدل ۱۸۹۵",
   "en": "Mauser Model 1895",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "uy_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "uy_potez_25",
   "name": "پوتز ۲۵",
   "en": "Potez 25",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Potez 25"
  }
 ],
 "PY": [
  {
   "id": "py_paraguayan_mauser",
   "name": "تفنگ ماوزر پاراگوئه‌ای",
   "en": "Paraguayan Mauser",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۲۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "py_schwarzlose_mg_m_07_12",
   "name": "مسلسل شوارتسلوزه",
   "en": "Schwarzlose MG M.07/12",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Schwarzlose MG M.07/12"
  },
  {
   "id": "py_potez_25",
   "name": "پوتز ۲۵",
   "en": "Potez 25",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Potez 25"
  },
  {
   "id": "py_humait_class_gunboats",
   "name": "ناوچه‌های رده هومایتا",
   "en": "Humaitá-class gunboats",
   "role": "ناوچهٔ توپدار",
   "year": "۱۹۳۱",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "Paraguayan gunboat Humaitá"
  }
 ],
 "BO": [
  {
   "id": "bo_mauser_model_1907",
   "name": "تفنگ ماوزر مدل ۱۹۰۷",
   "en": "Mauser Model 1907",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "bo_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "bo_curtiss_falcon",
   "name": "کرتیس فالکن",
   "en": "Curtiss Falcon",
   "role": "شناسایی",
   "year": "۱۹۲۷",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Curtiss Falcon"
  }
 ],
 "EC": [
  {
   "id": "ec_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "ec_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "GT": [
  {
   "id": "gt_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "gt_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "HN": [
  {
   "id": "hn_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "hn_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "SV": [
  {
   "id": "sv_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "sv_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "NI": [
  {
   "id": "ni_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "ni_lewis_gun",
   "name": "مسلسل لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  }
 ],
 "CR": [
  {
   "id": "cr_mauser_rifle_export_model",
   "name": "تفنگ ماوزر",
   "en": "Mauser rifle (export model)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۸",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "cr_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  }
 ],
 "PA": [
  {
   "id": "pa_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "pa_m1917_browning_machine_gun",
   "name": "مسلسل براونینگ M1917",
   "en": "M1917 Browning machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "M1917 Browning machine gun"
  }
 ],
 "DO": [
  {
   "id": "do_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "do_lewis_gun",
   "name": "مسلسل لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  }
 ],
 "HT": [
  {
   "id": "ht_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "ht_lewis_gun",
   "name": "مسلسل لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  }
 ],
 "LR": [
  {
   "id": "lr_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "lr_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  }
 ],
 "PH": [
  {
   "id": "ph_m1903_springfield",
   "name": "تفنگ اسپرینگفیلد M1903",
   "en": "M1903 Springfield",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "M1903 Springfield"
  },
  {
   "id": "ph_m1917_browning_machine_gun",
   "name": "مسلسل براونینگ M1917",
   "en": "M1917 Browning machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "M1917 Browning machine gun"
  },
  {
   "id": "ph_boeing_p_12",
   "name": "بوئینگ P-12",
   "en": "Boeing P-12",
   "role": "جنگنده",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Boeing P-12"
  }
 ],
 "SA": [
  {
   "id": "sa_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "sa_lewis_gun",
   "name": "مسلسل لوئیس",
   "en": "Lewis gun",
   "role": "مسلسل سبک",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Lewis gun"
  }
 ],
 "IQ": [
  {
   "id": "iq_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "iq_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "iq_hawker_nisr",
   "name": "هاوکر نسر",
   "en": "Hawker Nisr",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Hart"
  }
 ],
 "EG": [
  {
   "id": "eg_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "eg_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "eg_de_havilland_dh_60_moth",
   "name": "دوهاویلند DH.60 موث",
   "en": "de Havilland DH.60 Moth",
   "role": "آموزشی و شناسایی",
   "year": "۱۹۳۲",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "De Havilland DH.60 Moth"
  }
 ],
 "ET": [
  {
   "id": "et_mauser_vz_24",
   "name": "تفنگ ماوزر vz. 24",
   "en": "Mauser vz. 24",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۲۴",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "et_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "et_potez_25",
   "name": "پوتز ۲۵",
   "en": "Potez 25",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Potez 25"
  }
 ],
 "AF": [
  {
   "id": "af_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "af_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "af_potez_25",
   "name": "پوتز ۲۵",
   "en": "Potez 25",
   "role": "شناسایی و بمب‌افکن سبک",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Potez 25"
  }
 ],
 "IR": [
  {
   "id": "ir_vz_98_29_persian_mauser",
   "name": "تفنگ ماوزر vz. 98/29",
   "en": "Vz. 98/29 (Persian Mauser)",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۳۰",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "ir_zb_vz_26",
   "name": "مسلسل سبک ZB vz. 26",
   "en": "ZB vz. 26",
   "role": "مسلسل سبک",
   "year": "۱۹۲۶",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "ZB vz. 26"
  },
  {
   "id": "ir_hawker_fury_persian",
   "name": "هاوکر فیوری",
   "en": "Hawker Fury (Persian)",
   "role": "جنگنده",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Fury"
  },
  {
   "id": "ir_hawker_audax",
   "name": "هاوکر آداکس",
   "en": "Hawker Audax",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Audax"
  },
  {
   "id": "ir_babr_and_palang",
   "name": "ناوچه‌های ببر و پلنگ",
   "en": "Babr and Palang",
   "role": "ناوچهٔ توپدار",
   "year": "۱۹۳۲",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "Imperial Iranian Navy"
  }
 ],
 "MN": [
  {
   "id": "mn_mosin_nagant",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "mn_maxim_gun",
   "name": "مسلسل ماکسیم",
   "en": "Maxim gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Maxim gun"
  },
  {
   "id": "mn_ba_6",
   "name": "خودروی زرهی BA-6",
   "en": "BA-6",
   "role": "خودروی زرهی",
   "year": "۱۹۳۶",
   "category": "land",
   "price": 3500,
   "unit_label": "هر دستگاه",
   "wiki": "BA-6"
  },
  {
   "id": "mn_polikarpov_r_5",
   "name": "پولیکارپوف R-5",
   "en": "Polikarpov R-5",
   "role": "شناسایی",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Polikarpov R-5"
  }
 ],
 "TU": [
  {
   "id": "tu_mosin_nagant",
   "name": "تفنگ موسین-ناگان",
   "en": "Mosin–Nagant",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۱",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mosin–Nagant"
  },
  {
   "id": "tu_maxim_gun",
   "name": "مسلسل ماکسیم",
   "en": "Maxim gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۰",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Maxim gun"
  }
 ],
 "CP": [
  {
   "id": "cp_hanyang_type_88",
   "name": "تفنگ هانیانگ ۸۸",
   "en": "Hanyang Type 88",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Hanyang 88"
  },
  {
   "id": "cp_mauser_c96",
   "name": "ماوزر C96",
   "en": "Mauser C96",
   "role": "تپانچه",
   "year": "۱۸۹۶",
   "category": "land",
   "price": 400,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mauser C96"
  }
 ],
 "MZ": [
  {
   "id": "mz_type_38_rifle",
   "name": "تفنگ آریساکا تیپ ۳۸",
   "en": "Type 38 rifle",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Type 38 rifle"
  },
  {
   "id": "mz_type_3_heavy_machine_gun",
   "name": "مسلسل سنگین تیپ ۳",
   "en": "Type 3 heavy machine gun",
   "role": "مسلسل سنگین",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Type 3 heavy machine gun"
  },
  {
   "id": "mz_kawasaki_type_88",
   "name": "کاواساکی تیپ ۸۸",
   "en": "Kawasaki Type 88",
   "role": "شناسایی",
   "year": "۱۹۲۹",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Kawasaki Type 88"
  }
 ],
 "AT": [
  {
   "id": "at_mannlicher_m1895",
   "name": "تفنگ مانلیشر M1895",
   "en": "Mannlicher M1895",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۵",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mannlicher M1895"
  },
  {
   "id": "at_schwarzlose_mg_m_07_12",
   "name": "مسلسل شوارتسلوزه",
   "en": "Schwarzlose MG M.07/12",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Schwarzlose MG M.07/12"
  },
  {
   "id": "at_steyr_adgz",
   "name": "خودروی زرهی ADGZ",
   "en": "Steyr ADGZ",
   "role": "خودروی زرهی",
   "year": "۱۹۳۵",
   "category": "land",
   "price": 3500,
   "unit_label": "هر دستگاه",
   "wiki": "ADGZ"
  },
  {
   "id": "at_fiat_cr_20",
   "name": "فیات CR.20",
   "en": "Fiat CR.20",
   "role": "جنگنده",
   "year": "۱۹۲۶",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Fiat CR.20"
  }
 ],
 "ES": [
  {
   "id": "es_mauser_model_1916",
   "name": "تفنگ ماوزر M1916",
   "en": "Mauser Model 1916",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۱۶",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Gewehr 98"
  },
  {
   "id": "es_hotchkiss_m1914",
   "name": "مسلسل هاچکیس M1914",
   "en": "Hotchkiss M1914",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۴",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Hotchkiss M1914 machine gun"
  },
  {
   "id": "es_renault_ft",
   "name": "رنو FT",
   "en": "Renault FT",
   "role": "تانک سبک",
   "year": "۱۹۱۷",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Renault FT"
  },
  {
   "id": "es_hispano_e_34",
   "name": "هیسپانو E-34",
   "en": "Hispano E-34",
   "role": "آموزشی",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 6000,
   "unit_label": "هر فروند",
   "wiki": "Hispano-Suiza"
  },
  {
   "id": "es_jaime_i",
   "name": "خایمه اول",
   "en": "Jaime I",
   "role": "ناو جنگی",
   "year": "۱۹۲۱",
   "category": "sea",
   "price": 80000,
   "unit_label": "هر فروند",
   "wiki": "Spanish battleship Jaime I"
  },
  {
   "id": "es_canarias",
   "name": "رزمناو کاناریاس",
   "en": "Canarias",
   "role": "رزمناو سنگین",
   "year": "۱۹۳۶",
   "category": "sea",
   "price": 45000,
   "unit_label": "هر فروند",
   "wiki": "Spanish cruiser Canarias"
  }
 ],
 "PT": [
  {
   "id": "pt_mauser_vergueiro_m_1904",
   "name": "تفنگ ماوزر-ورگیرو",
   "en": "Mauser–Vergueiro m/1904",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۴",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Mauser-Vergueiro"
  },
  {
   "id": "pt_vickers_machine_gun",
   "name": "مسلسل ویکرز",
   "en": "Vickers machine gun",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۲",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "Vickers machine gun"
  },
  {
   "id": "pt_breguet_19",
   "name": "برگه ۱۹",
   "en": "Breguet 19",
   "role": "شناسایی",
   "year": "۱۹۲۵",
   "category": "air",
   "price": 8000,
   "unit_label": "هر فروند",
   "wiki": "Breguet 19"
  },
  {
   "id": "pt_nrp_afonso_de_albuquerque",
   "name": "آفونسو د آلبوکرکی",
   "en": "NRP Afonso de Albuquerque",
   "role": "ناوچهٔ توپدار",
   "year": "۱۹۳۴",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "NRP Afonso de Albuquerque"
  }
 ],
 "SE": [
  {
   "id": "se_swedish_mauser_m96",
   "name": "تفنگ ماوزر سوئدی M96",
   "en": "Swedish Mauser M96",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۸۹۶",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Swedish Mauser"
  },
  {
   "id": "se_strv_m_31",
   "name": "تانک سبک Strv m/31",
   "en": "Strv m/31",
   "role": "تانک سبک",
   "year": "۱۹۳۱",
   "category": "land",
   "price": 4500,
   "unit_label": "هر دستگاه",
   "wiki": "Strv m/31"
  },
  {
   "id": "se_hawker_hart_b_4",
   "name": "هاوکر هارت",
   "en": "Hawker Hart (B 4)",
   "role": "بمب‌افکن سبک",
   "year": "۱۹۳۵",
   "category": "air",
   "price": 14000,
   "unit_label": "هر فروند",
   "wiki": "Hawker Hart"
  },
  {
   "id": "se_hswms_gustaf_v",
   "name": "گوستاف پنجم",
   "en": "HSwMS Gustaf V",
   "role": "ناو دفاع ساحلی",
   "year": "۱۹۲۲",
   "category": "sea",
   "price": 30000,
   "unit_label": "هر فروند",
   "wiki": "HSwMS Gustaf V"
  }
 ],
 "CH": [
  {
   "id": "ch_karabiner_31",
   "name": "کارابین K31",
   "en": "Karabiner 31",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۳۳",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Schmidt–Rubin"
  },
  {
   "id": "ch_mg_11",
   "name": "مسلسل ماکسیم MG 11",
   "en": "MG 11",
   "role": "مسلسل متوسط",
   "year": "۱۹۱۱",
   "category": "land",
   "price": 900,
   "unit_label": "هر محموله: ۱۰۰ قبضه",
   "wiki": "MG 11"
  },
  {
   "id": "ch_dewoitine_d_27",
   "name": "دووتین D.27",
   "en": "Dewoitine D.27",
   "role": "جنگنده",
   "year": "۱۹۳۰",
   "category": "air",
   "price": 11000,
   "unit_label": "هر فروند",
   "wiki": "Dewoitine D.27"
  }
 ],
 "IE": [
  {
   "id": "ie_lee_enfield_smle",
   "name": "تفنگ لی-انفیلد",
   "en": "Lee–Enfield SMLE",
   "role": "تفنگ پیاده‌نظام",
   "year": "۱۹۰۷",
   "category": "land",
   "price": 500,
   "unit_label": "هر محموله: ۱٬۰۰۰ قبضه",
   "wiki": "Lee–Enfield"
  },
  {
   "id": "ie_rolls_royce_armoured_car",
   "name": "خودروی زرهی رولزرویس",
   "en": "Rolls-Royce Armoured Car",
   "role": "خودروی زرهی",
   "year": "۱۹۲۰",
   "category": "land",
   "price": 3500,
   "unit_label": "هر دستگاه",
   "wiki": "Rolls-Royce Armoured Car"
  },
  {
   "id": "ie_avro_631_cadet",
   "name": "آورو ۶۳۱ کادت",
   "en": "Avro 631 Cadet",
   "role": "آموزشی",
   "year": "۱۹۳۴",
   "category": "air",
   "price": 6000,
   "unit_label": "هر فروند",
   "wiki": "Avro Cadet"
  },
  {
   "id": "ie_muirch",
   "name": "موئیرچو",
   "en": "Muirchú",
   "role": "کشتی گشتی",
   "year": "۱۹۰۸",
   "category": "sea",
   "price": 9000,
   "unit_label": "هر فروند",
   "wiki": "Muirchú"
  }
 ]
}


# ---- extra historical equipment (military_extra.py) merged into each country ----
import re as _re

from military_extra import EXTRA_FORCES, unit_label as _unit_label

_FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def _slug(code, en):
    return code.lower() + "_" + _re.sub(r"^_+|_+$", "", _re.sub(r"[^a-z0-9]+", "_", str(en).lower()))


def _merge_extra():
    for code, extra in EXTRA_FORCES.items():
        items = FORCES.setdefault(code, [])
        seen = {item["id"] for item in items}
        for cat, fa, en, role, year, wiki, price in extra:
            item_id = _slug(code, en)
            if item_id in seen:
                continue
            seen.add(item_id)
            items.append({
                "id": item_id, "name": fa, "en": en, "role": role, "year": str(year).translate(_FA_DIGITS),
                "category": cat, "price": price, "unit_label": _unit_label(cat, price, role), "wiki": wiki,
            })


_merge_extra()


# Offensive power per produced unit, by category and role (first matching keyword wins).
ATTACK_RULES = {
    "sea": [
        ("battlecruiser", 380), ("ناو هواپیمابر", 320), ("پیش‌دردنات", 220), ("ناو جنگی", 420),
        ("رزمناو سنگین", 200), ("رزمناو زرهی", 150), ("رزمناو سبک", 130), ("رزمناو", 150),
        ("ناو دفاع ساحلی", 140), ("ناوشکن", 70), ("زیردریایی", 80), ("ناو اژدرافکن", 40),
        ("ناوچهٔ توپدار", 30), ("گارد ساحلی", 20), ("گشتی", 20),
    ],
    "air": [
        ("بمب‌افکن سنگین", 90), ("بمب‌افکن اژدرافکن", 65), ("بمب‌افکن", 55), ("پرنده‌قایقی", 35),
        ("جنگندهٔ سنگین", 50), ("بمب‌افکن شیرجه‌ای", 60), ("جنگنده", 40), ("آموزشی", 5), ("شناسایی", 12), ("ترابری", 3),
    ],
    "land": [
        ("توپ ضدتانک", 40), ("تفنگ ضدتانک", 20), ("پدافند هوایی سنگین", 45), ("پدافند", 30),
        ("خمپاره", 28), ("کامیون", 2), ("تانک سنگین", 75), ("تانک متوسط", 50), ("تانک پیاده‌نظام", 45), ("تانک سریع", 35),
        ("تانکت", 15), ("تانک سبک", 25), ("تانک", 30), ("خودروی زرهی", 18),
        ("توپخانه", 60), ("هویتزر", 60), ("مسلسل سنگین", 30), ("مسلسل", 22),
        ("تفنگ", 35), ("تپانچه", 10),
    ],
}


def attack_power(item):
    if "attack" in item:
        return int(item["attack"])
    text = " ".join(str(item.get(k) or "") for k in ("role", "name"))
    for key, value in ATTACK_RULES.get(item.get("category"), []):
        if key in text:
            return value
    return max(0, round(int(item.get("price") or 0) / 150))


def _is_vehicle(text):
    text = text.replace("ضدتانک", "")
    return any(k in text for k in ("تانک", "خودرو", "کامیون"))


def production_recipe(item):
    """Resources consumed to produce one unit (oil/food come from the player's stock)."""
    if isinstance(item.get("recipe"), dict):
        return dict(item["recipe"])
    price = int(item.get("price") or 0)
    cat = item.get("category")
    text = " ".join(str(item.get(k) or "") for k in ("role", "name"))
    if item.get("people"):
        return {"food": 300, "iron": 20}
    if cat == "air":
        r = {"bauxite": price * 0.02, "copper": price * 0.006, "rubber": price * 0.003, "oil": price * 0.01}
    elif cat == "sea":
        r = {"iron": price * 0.05, "coal": price * 0.02, "copper": price * 0.004,
             "chromium": price * 0.002, "tungsten": price * 0.001, "oil": price * 0.008}
    elif _is_vehicle(text):
        r = {"iron": price * 0.06, "coal": price * 0.025, "rubber": price * 0.006,
             "chromium": price * 0.003, "oil": price * 0.01}
    elif "توپخانه" in text or "هویتزر" in text or "پدافند" in text or "ضدتانک" in text:
        r = {"iron": 180, "coal": 90, "copper": 30}
    elif any(k in text for k in ("تفنگ", "تپانچه", "مسلسل")):
        r = {"iron": 60, "coal": 30, "copper": 10}
    else:
        r = {"iron": price * 0.05, "coal": price * 0.02}
    return {k: max(1, int(round(v))) for k, v in r.items() if v > 0}


def factory_cost(item):
    return max(15000, int(item.get("price") or 0) * 4)


FACTORY_DAILY_OUTPUT = 1


def production_fields(item):
    """Fields the client needs to show production for an item."""
    return {
        "attack": attack_power(item),
        "recipe": production_recipe(item),
        "factory_cost": factory_cost(item),
        "factory_output": FACTORY_DAILY_OUTPUT,
    }


def country_catalog(code):
    """Return {item_id: item} for a country code (empty dict if unknown)."""
    items = FORCES.get(str(code or "").strip().upper(), [])
    catalog = {}
    for item in items:
        entry = {k: v for k, v in item.items() if k != "id"}
        entry["manufacturer"] = ""
        entry["country"] = str(code).strip().upper()
        entry["force"] = True
        entry.update(production_fields(entry))
        catalog[item["id"]] = entry
    return catalog
