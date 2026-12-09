/* Burnt Kingdoms WW2 (1934) - بخش نیروی نظامی در مدیریت کشور
 * ساختار هر مورد: [نام فارسی، نام اصلی تاریخی، نقش، سال خدمت، عنوان مقالهٔ ویکی‌پدیا برای تصویر]
 * تصاویر هنگام نمایش از ویکی‌پدیا گرفته می‌شوند؛ اگر تصویری پیدا نشود یا بارگذاری نشود،
 * جای آن یک نشان ساده می‌ماند و هیچ تصویر خرابی نمایش داده نمی‌شود. */
(function () {
  'use strict';

  var DATA = {
    DE: {
      note: "ارتش رایش‌سور (۱۰۰٬۰۰۰ نفر) و رایش‌مارینه تحت محدودیت‌های پیمان ورسای. نیروی هوایی در ۱۹۳۴ هنوز رسماً اعلام نشده بود (اعلام رسمی: ۱۹۳۵) و زیردریایی ممنوع بود.",
      ground: [
        ["تفنگ ماوزر گِوِر ۹۸", "Gewehr 98 / Karabiner 98b", "تفنگ استاندارد پیاده‌نظام", "۱۸۹۸", "Gewehr 98"],
        ["مسلسل ماکسیم MG 08/15", "MG 08/15", "مسلسل سبک آب‌خنک", "۱۹۱۷", "MG 08"],
        ["مسلسل سبک درایزه MG 13", "Dreyse MG 13", "مسلسل سبک رایش‌سور", "۱۹۳۰", "MG 13"],
        ["هویتزر سبک ۱۰٫۵ سانتی‌متری", "10.5 cm leFH 16", "توپخانهٔ صحرایی", "۱۹۱۶", "10.5 cm leFH 16"],
        ["لایشت‌تراکتور", "Leichttraktor", "تانک سبک آزمایشی رایش‌سور", "۱۹۳۰", "Leichttraktor"],
        ["پانزر ۱ (نسخهٔ A)", "Panzerkampfwagen I Ausf. A", "تانک سبک آموزشی؛ تحویل از ۱۹۳۴", "۱۹۳۴", "Panzer I"]
      ],
      air: [
        ["آرادو Ar 65", "Arado Ar 65", "جنگندهٔ دوباله", "۱۹۳۱", "Arado Ar 65"],
        ["هاینکل He 45", "Heinkel He 45", "شناسایی و بمب‌افکن سبک", "۱۹۳۲", "Heinkel He 45"],
        ["دورنیه Do 11", "Dornier Do 11", "بمب‌افکن", "۱۹۳۲", "Dornier Do 11"],
        ["یونکرس Ju 52", "Junkers Ju 52/3m", "ترابری و بمب‌افکن", "۱۹۳۲", "Junkers Ju 52"]
      ],
      navy: [
        ["دویچلاند", "Panzerschiff Deutschland", "رزمناو سنگین «جیبی»", "۱۹۳۳", "German cruiser Deutschland"],
        ["آدمیرال شیر", "Panzerschiff Admiral Scheer", "رزمناو سنگین «جیبی»؛ تحویل نوامبر ۱۹۳۴", "۱۹۳۴", "German cruiser Admiral Scheer"],
        ["اِمدن", "Kreuzer Emden", "رزمناو سبک", "۱۹۲۵", "German cruiser Emden"],
        ["کلن", "Kreuzer Köln", "رزمناو سبک", "۱۹۳۰", "German cruiser Köln"],
        ["شلزویگ-هولشتاین", "Linienschiff Schleswig-Holstein", "ناو جنگی قدیمی (پیش‌دردنات)", "۱۹۰۸", "German battleship Schleswig-Holstein"]
      ]
    },
    IT: {
      note: "ارتش سلطنتی (Regio Esercito)، نیروی هوایی سلطنتی (Regia Aeronautica) و نیروی دریایی سلطنتی (Regia Marina).",
      ground: [
        ["تفنگ کارکانو مدل ۱۸۹۱", "Fucile Carcano modello 1891", "تفنگ استاندارد پیاده‌نظام", "۱۸۹۱", "Carcano"],
        ["مسلسل فیات-رولی مدل ۱۹۱۴", "Fiat-Revelli Modello 1914", "مسلسل متوسط", "۱۹۱۴", "Fiat-Revelli Modello 1914"],
        ["هویتزر ۱۰۰/۱۷ مدل ۱۴", "Obice da 100/17 modello 14", "توپخانهٔ صحرایی", "۱۹۱۴", "Obice da 100/17 modello 14"],
        ["فیات ۳۰۰۰", "Fiat 3000", "تانک سبک", "۱۹۲۱", "Fiat 3000"],
        ["کارو وِلوچه CV 33", "Carro Veloce CV 33", "تانکت شناسایی", "۱۹۳۳", "L3/33"]
      ],
      air: [
        ["فیات CR.30", "Fiat CR.30", "جنگنده", "۱۹۳۲", "Fiat CR.30"],
        ["فیات CR.32", "Fiat CR.32", "جنگنده", "۱۹۳۳", "Fiat CR.32"],
        ["ساوویا-مارکتی S.55", "Savoia-Marchetti S.55", "بمب‌افکن و پرنده‌قایقی", "۱۹۲۴", "Savoia-Marchetti S.55"],
        ["ایمام Ro.37", "IMAM Ro.37", "شناسایی", "۱۹۳۳", "IMAM Ro.37"]
      ],
      navy: [
        ["آندره آ دوریا", "Andrea Doria-class", "ناو جنگی", "۱۹۱۶", "Andrea Doria-class battleship"],
        ["کنته دی کاوور", "Conte di Cavour-class", "ناو جنگی", "۱۹۱۵", "Conte di Cavour-class battleship"],
        ["رزمناوهای رده تِرنتو", "Trento-class", "رزمناو سنگین", "۱۹۲۹", "Trento-class cruiser"],
        ["رزمناوهای رده زارا", "Zara-class", "رزمناو سنگین", "۱۹۳۱", "Zara-class cruiser"],
        ["ناوشکن‌های رده ناویگاتوری", "Navigatori-class", "ناوشکن", "۱۹۳۰", "Navigatori-class destroyer"]
      ]
    },
    JP: {
      note: "ارتش امپراتوری ژاپن (Dai-Nippon Teikoku Rikugun) و نیروی دریایی امپراتوری (Dai-Nippon Teikoku Kaigun).",
      ground: [
        ["تفنگ آریساکا تیپ ۳۸", "Type 38 rifle (Arisaka)", "تفنگ استاندارد پیاده‌نظام", "۱۹۰۵", "Type 38 rifle"],
        ["مسلسل سنگین تیپ ۳", "Type 3 heavy machine gun", "مسلسل سنگین", "۱۹۱۴", "Type 3 heavy machine gun"],
        ["تانک متوسط تیپ ۸۹ ای‌گو", "Type 89 I-Go", "تانک متوسط", "۱۹۳۱", "Type 89 I-Go"],
        ["خودروی زرهی سنگین تیپ ۹۲", "Type 92 heavy armoured car", "خودروی زرهی", "۱۹۳۲", "Type 92 heavy armoured car"],
        ["تانکت تیپ ۹۴", "Type 94 tankette", "تانکت شناسایی", "۱۹۳۴", "Type 94 tankette"]
      ],
      air: [
        ["ناکاجیما تیپ ۹۱", "Nakajima Type 91", "جنگندهٔ ارتش", "۱۹۳۲", "Nakajima Type 91"],
        ["ناکاجیما A1N", "Nakajima A1N", "جنگندهٔ ناو هواپیمابر", "۱۹۳۰", "Nakajima A1N"],
        ["کاواساکی تیپ ۸۸", "Kawasaki Type 88", "شناسایی و بمب‌افکن سبک", "۱۹۲۹", "Kawasaki Type 88"],
        ["میتسوبیشی B2M", "Mitsubishi B2M", "بمب‌افکن اژدرافکن ناو هواپیمابر", "۱۹۳۲", "Mitsubishi B2M"]
      ],
      navy: [
        ["ناگاتو", "Nagato-class", "ناو جنگی", "۱۹۲۰", "Nagato-class battleship"],
        ["کنگو", "Kongō-class", "ناو جنگی", "۱۹۱۳", "Kongō-class battleship"],
        ["آکاگی", "Akagi", "ناو هواپیمابر", "۱۹۲۷", "Japanese aircraft carrier Akagi"],
        ["کاگا", "Kaga", "ناو هواپیمابر", "۱۹۲۹", "Japanese aircraft carrier Kaga"],
        ["رزمناوهای رده تاکائو", "Takao-class", "رزمناو سنگین", "۱۹۳۲", "Takao-class cruiser"],
        ["ناوشکن‌های رده فوبوکی", "Fubuki-class", "ناوشکن", "۱۹۲۸", "Fubuki-class destroyer"]
      ]
    },
    GB: {
      note: "ارتش بریتانیا، نیروی هوایی سلطنتی (RAF) و نیروی دریایی سلطنتی (Royal Navy).",
      ground: [
        ["تفنگ لی-انفیلد SMLE", "Short Magazine Lee–Enfield Mk III", "تفنگ استاندارد پیاده‌نظام", "۱۹۰۷", "Lee–Enfield"],
        ["مسلسل ویکرز", "Vickers machine gun", "مسلسل متوسط آب‌خنک", "۱۹۱۲", "Vickers machine gun"],
        ["مسلسل سبک لوئیس", "Lewis gun", "مسلسل سبک", "۱۹۱۴", "Lewis gun"],
        ["توپ ۱۸ پوندی", "Ordnance QF 18-pounder", "توپخانهٔ صحرایی", "۱۹۰۴", "Ordnance QF 18-pounder"],
        ["تانک متوسط ویکرز مارک ۲", "Vickers Medium Mark II", "تانک متوسط", "۱۹۲۵", "Vickers Medium Mark II"],
        ["تانکت کاردن-لوید", "Carden-Loyd tankette", "تانکت", "۱۹۲۶", "Carden-Loyd tankette"]
      ],
      air: [
        ["هاوکر فیوری", "Hawker Fury", "جنگنده", "۱۹۳۱", "Hawker Fury"],
        ["بریستول بولداگ", "Bristol Bulldog", "جنگنده", "۱۹۲۹", "Bristol Bulldog"],
        ["هاوکر هارت", "Hawker Hart", "بمب‌افکن سبک", "۱۹۳۰", "Hawker Hart"],
        ["هندلی پیج هیفورد", "Handley Page Heyford", "بمب‌افکن سنگین", "۱۹۳۳", "Handley Page Heyford"],
        ["سوپرمارین ساوتهمپتون", "Supermarine Southampton", "پرنده‌قایقی گشتی", "۱۹۲۵", "Supermarine Southampton"]
      ],
      navy: [
        ["اچ‌ام‌اس هود", "HMS Hood", "رزم‌ناو (battlecruiser)", "۱۹۲۰", "HMS Hood (51)"],
        ["ناوهای جنگی رده نلسون", "Nelson-class", "ناو جنگی", "۱۹۲۷", "Nelson-class battleship"],
        ["ناوهای جنگی رده الیزابت ملکه", "Queen Elizabeth-class", "ناو جنگی", "۱۹۱۵", "Queen Elizabeth-class battleship"],
        ["اچ‌ام‌اس کاریجس", "HMS Courageous", "ناو هواپیمابر", "۱۹۲۸", "HMS Courageous (50)"],
        ["رزمناوهای رده کانتی", "County-class", "رزمناو سنگین", "۱۹۲۸", "County-class cruiser"]
      ]
    },
    US: {
      note: "ارتش ایالات متحده، سپاه هوایی ارتش (US Army Air Corps)، نیروی دریایی و تفنگداران دریایی.",
      ground: [
        ["تفنگ اسپرینگفیلد M1903", "M1903 Springfield", "تفنگ استاندارد پیاده‌نظام", "۱۹۰۳", "M1903 Springfield"],
        ["تفنگ خودکار براونینگ BAR", "M1918 Browning Automatic Rifle", "تفنگ خودکار", "۱۹۱۸", "M1918 Browning Automatic Rifle"],
        ["مسلسل براونینگ M1917", "M1917 Browning machine gun", "مسلسل متوسط آب‌خنک", "۱۹۱۷", "M1917 Browning machine gun"],
        ["تانک سبک M1917", "M1917 light tank", "تانک سبک", "۱۹۱۸", "M1917 light tank"],
        ["تانک سنگین مارک ۸ (لیبرتی)", "Mark VIII tank", "تانک سنگین", "۱۹۱۹", "Mark VIII tank"]
      ],
      air: [
        ["بوئینگ P-12", "Boeing P-12", "جنگنده", "۱۹۲۹", "Boeing P-12"],
        ["کرتیس P-6 هاوک", "Curtiss P-6 Hawk", "جنگنده", "۱۹۲۹", "Curtiss P-6 Hawk"],
        ["مارتین B-10", "Martin B-10", "بمب‌افکن", "۱۹۳۴", "Martin B-10"],
        ["بوئینگ F4B", "Boeing F4B", "جنگندهٔ نیروی دریایی", "۱۹۲۹", "Boeing F4B"]
      ],
      navy: [
        ["یو‌اس‌اس لکسینگتون", "USS Lexington (CV-2)", "ناو هواپیمابر", "۱۹۲۷", "USS Lexington (CV-2)"],
        ["یو‌اس‌اس ساراتوگا", "USS Saratoga (CV-3)", "ناو هواپیمابر", "۱۹۲۷", "USS Saratoga (CV-3)"],
        ["ناوهای جنگی رده کلرادو", "Colorado-class", "ناو جنگی", "۱۹۲۳", "Colorado-class battleship"],
        ["رزمناوهای رده پنساکولا", "Pensacola-class", "رزمناو سنگین", "۱۹۳۰", "Pensacola-class cruiser"],
        ["ناوشکن‌های رده کلمسون", "Clemson-class", "ناوشکن", "۱۹۱۹", "Clemson-class destroyer"]
      ]
    },
    FR: {
      note: "ارتش فرانسه، نیروی هوایی فرانسه (Armée de l'Air، شاخهٔ مستقل از ۱۹۳۳) و نیروی دریایی ملی (Marine nationale).",
      ground: [
        ["تفنگ لبل مدل ۱۸۸۶", "Fusil Lebel modèle 1886", "تفنگ پیاده‌نظام", "۱۸۸۶", "Lebel Model 1886 rifle"],
        ["تفنگ برتیه", "Fusil Berthier", "تفنگ پیاده‌نظام", "۱۹۰۷", "Berthier rifle"],
        ["مسلسل هاچکیس مدل ۱۹۱۴", "Hotchkiss modèle 1914", "مسلسل متوسط", "۱۹۱۴", "Hotchkiss M1914 machine gun"],
        ["توپ ۷۵ میلی‌متری مدل ۱۸۹۷", "Canon de 75 modèle 1897", "توپخانهٔ صحرایی", "۱۸۹۷", "Canon de 75 modèle 1897"],
        ["رنو FT", "Renault FT", "تانک سبک", "۱۹۱۷", "Renault FT"],
        ["شار D1", "Char D1", "تانک پیاده‌نظام", "۱۹۳۱", "Char D1"],
        ["شار B1", "Char B1", "تانک سنگین؛ نمونه‌های اولیه، تولید از ۱۹۳۵", "۱۹۳۵", "Char B1"]
      ],
      air: [
        ["مورَن-سولنیه MS.225", "Morane-Saulnier M.S.225", "جنگنده", "۱۹۳۲", "Morane-Saulnier M.S.225"],
        ["پوتز ۲۵", "Potez 25", "شناسایی و بمب‌افکن سبک", "۱۹۲۵", "Potez 25"],
        ["بلوک MB.200", "Bloch MB.200", "بمب‌افکن", "۱۹۳۳", "Bloch MB.200"],
        ["برگه ۱۹", "Breguet 19", "شناسایی و بمب‌افکن", "۱۹۲۲", "Breguet 19"]
      ],
      navy: [
        ["ناوهای جنگی رده کوربه", "Courbet-class", "ناو جنگی", "۱۹۱۴", "Courbet-class battleship"],
        ["ناوهای جنگی رده برتانی", "Bretagne-class", "ناو جنگی", "۱۹۱۵", "Bretagne-class battleship"],
        ["بئارن", "Béarn", "ناو هواپیمابر", "۱۹۲۷", "French aircraft carrier Béarn"],
        ["رزمناوهای رده دوکن", "Duquesne-class", "رزمناو سنگین", "۱۹۲۷", "Duquesne-class cruiser"],
        ["دانکرک (در حال ساخت)", "Dunkerque", "ناو جنگی؛ خوابانده‌شده در ۱۹۳۲، پیش از تکمیل", "۱۹۳۲", "Dunkerque-class battleship"]
      ]
    },
    SU: {
      note: "ارتش سرخ کارگران و دهقانان (RKKA)، نیروی هوایی ارتش سرخ و نیروی دریایی کارگران و دهقانان (RKKF).",
      ground: [
        ["تفنگ موسین-ناگان", "Mosin–Nagant M1891/30", "تفنگ استاندارد پیاده‌نظام", "۱۸۹۱", "Mosin–Nagant"],
        ["مسلسل ماکسیم PM M1910", "PM M1910", "مسلسل متوسط", "۱۹۱۰", "PM M1910"],
        ["مسلسل سبک دگتیارف DP-27", "DP-27", "مسلسل سبک", "۱۹۲۸", "DP-27"],
        ["تانکت T-27", "T-27", "تانکت", "۱۹۳۱", "T-27 tankette"],
        ["تانک سبک T-26", "T-26", "تانک سبک", "۱۹۳۱", "T-26"],
        ["تانک سریع BT", "BT-2 / BT-5", "تانک سریع", "۱۹۳۱", "BT tank"],
        ["تانک متوسط T-28", "T-28", "تانک متوسط چندبرجکی", "۱۹۳۳", "T-28"],
        ["تانک سنگین T-35", "T-35", "تانک سنگین پنج‌برجکی", "۱۹۳۳", "T-35"]
      ],
      air: [
        ["پولیکارپوف I-5", "Polikarpov I-5", "جنگنده", "۱۹۳۱", "Polikarpov I-5"],
        ["پولیکارپوف I-16", "Polikarpov I-16", "جنگندهٔ تک‌باله؛ ورود به خدمت ۱۹۳۴", "۱۹۳۴", "Polikarpov I-16"],
        ["پولیکارپوف R-5", "Polikarpov R-5", "شناسایی و بمب‌افکن سبک", "۱۹۲۹", "Polikarpov R-5"],
        ["توپولف TB-3", "Tupolev TB-3", "بمب‌افکن سنگین چهارموتوره", "۱۹۳۲", "Tupolev TB-3"]
      ],
      navy: [
        ["ماراط", "Marat", "ناو جنگی (ناوگان بالتیک)", "۱۹۱۴", "Soviet battleship Marat"],
        ["پاریژسکایا کمونا", "Parizhskaya Kommuna", "ناو جنگی (ناوگان دریای سیاه)", "۱۹۱۴", "Soviet battleship Parizhskaya Kommuna"],
        ["کراسنی کاوکاز", "Krasny Kavkaz", "رزمناو سبک", "۱۹۳۲", "Soviet cruiser Krasny Kavkaz"],
        ["زیردریایی‌های رده شچوکا", "Shchuka-class (Shch)", "زیردریایی", "۱۹۳۰", "Shchuka-class submarine"]
      ]
    },
    PL: {
      note: "ارتش لهستان، نیروی هوایی لهستان و نیروی دریایی لهستان (Marynarka Wojenna).",
      ground: [
        ["تفنگ ماوزر wz. 98", "Karabin Mauser wz. 98", "تفنگ استاندارد پیاده‌نظام", "۱۹۱۸", "Gewehr 98"],
        ["توپ ۷۵ میلی‌متری wz. 1897", "Armata 75 mm wz. 1897", "توپخانهٔ صحرایی", "۱۸۹۷", "Canon de 75 modèle 1897"],
        ["رنو FT", "Renault FT", "تانک سبک", "۱۹۱۹", "Renault FT"],
        ["تانکت TK-3", "TK-3", "تانکت", "۱۹۳۱", "TK-3"],
        ["ویکرز ۶ تنی (نمونهٔ E)", "Vickers 6-Ton Mk E", "تانک سبک وارداتی", "۱۹۳۳", "Vickers 6-Ton"]
      ],
      air: [
        ["پ‌زد‌ال P.7", "PZL P.7", "جنگنده", "۱۹۳۲", "PZL P.7"],
        ["پ‌زد‌ال P.11", "PZL P.11", "جنگندهٔ بال مرغ‌دریایی", "۱۹۳۴", "PZL P.11"],
        ["برگه ۱۹", "Breguet 19", "شناسایی و بمب‌افکن سبک", "۱۹۲۵", "Breguet 19"]
      ],
      navy: [
        ["ناوشکن‌های رده ویخر (بوژا و ویخر)", "ORP Burza / ORP Wicher", "ناوشکن", "۱۹۳۲", "Wicher-class destroyer"],
        ["زیردریایی‌های رده ویلک", "Wilk-class", "زیردریایی", "۱۹۳۱", "Wilk-class submarine"],
        ["ناوچهٔ ژنرال هالر", "ORP Generał Haller", "ناوچهٔ توپدار", "۱۹۲۰", "ORP Generał Haller"]
      ]
    },
    CN: {
      note: "ارتش ملی انقلابی جمهوری چین (کومینتانگ) با تجهیزات متنوع و وارداتی.",
      ground: [
        ["تفنگ هانیانگ ۸۸", "Hanyang Type 88", "تفنگ ساخت کارخانهٔ هانیانگ (بر پایهٔ ماوزر گِوِر ۸۸)", "۱۸۹۵", "Hanyang 88"],
        ["ماوزر C96", "Mauser C96", "تپانچهٔ پرکاربرد افسران و گارد", "۱۸۹۶", "Mauser C96"],
        ["تانکت کاردن-لوید", "Carden-Loyd tankette", "تانکت وارداتی", "۱۹۳۰", "Carden-Loyd tankette"]
      ],
      air: [
        ["کرتیس هاوک ۲", "Curtiss Hawk II", "جنگندهٔ وارداتی", "۱۹۳۳", "Curtiss Hawk II"]
      ],
      navy: [
        ["نینگ های", "Ning Hai", "رزمناو سبک", "۱۹۳۲", "Chinese cruiser Ning Hai"],
        ["چائو هو", "Chao Ho", "رزمناو سبک", "۱۹۱۲", "Chinese cruiser Chao Ho"]
      ]
    },
    TR: {
      note: "فقط مواردی ثبت شده که با اطمینان به وضعیت ۱۹۳۴ مربوط‌اند.",
      ground: [
        ["رنو FT", "Renault FT", "تانک سبک", "۱۹۲۰", "Renault FT"]
      ],
      air: [],
      navy: [
        ["یاووز (گوبن سابق)", "Yavuz Sultan Selim (ex-Goeben)", "رزم‌ناو (battlecruiser) و گوهر ناوگان", "۱۹۱۱", "SMS Goeben"],
        ["حمیدیه", "Hamidiye", "رزمناو سبک", "۱۹۰۳", "Ottoman cruiser Hamidiye"]
      ]
    }
  };


  /* ---- کشورهای دیگر: حداقل تجهیزات (۱۹۳۴ تا حدود ۱۹۳۸) ---- */
  function A(fa_, en, role, y, w) { return [fa_, en, role, y, w]; }
  var LE = A("تفنگ لی-انفیلد", "Lee–Enfield SMLE", "تفنگ پیاده‌نظام", "1907", "Lee–Enfield");
  var VK = A("مسلسل ویکرز", "Vickers machine gun", "مسلسل متوسط", "1912", "Vickers machine gun");
  var MZR = A("تفنگ ماوزر", "Mauser rifle (export model)", "تفنگ پیاده‌نظام", "1898", "Gewehr 98");
  var MOS = A("تفنگ موسین-ناگان", "Mosin–Nagant", "تفنگ پیاده‌نظام", "1891", "Mosin–Nagant");
  var KRAG = A("تفنگ کراگ-یورگنسن", "Krag–Jørgensen", "تفنگ پیاده‌نظام", "1889", "Krag–Jørgensen");
  var MAN = A("تفنگ مانلیشر M1895", "Mannlicher M1895", "تفنگ پیاده‌نظام", "1895", "Mannlicher M1895");
  var SCH = A("مسلسل شوارتسلوزه", "Schwarzlose MG M.07/12", "مسلسل متوسط", "1912", "Schwarzlose MG M.07/12");
  var SPR = A("تفنگ اسپرینگفیلد M1903", "M1903 Springfield", "تفنگ پیاده‌نظام", "1903", "M1903 Springfield");
  var CAR = A("تانکت کاردن-لوید", "Carden-Loyd tankette", "تانکت", "1930", "Carden-Loyd tankette");
  var RFT = A("رنو FT", "Renault FT", "تانک سبک", "1917", "Renault FT");
  var P25 = A("پوتز ۲۵", "Potez 25", "شناسایی و بمب‌افکن سبک", "1925", "Potez 25");
  var ZB = A("مسلسل سبک ZB vz. 26", "ZB vz. 26", "مسلسل سبک", "1926", "ZB vz. 26");
  var HOT = A("مسلسل هاچکیس M1914", "Hotchkiss M1914", "مسلسل متوسط", "1914", "Hotchkiss M1914 machine gun");
  var EXTRA = {
    HU: { ground: [MAN, SCH, CAR, A("تانک سبک تولدی", "Toldi I", "تانک سبک", "1938", "38M Toldi")], air: [A("فیات CR.32", "Fiat CR.32", "جنگنده", "1935", "Fiat CR.32")], navy: [] },
    RO: { ground: [A("تفنگ مانلیشر M1893", "Mannlicher M1893", "تفنگ پیاده‌نظام", "1893", "Mannlicher M1893"), ZB, RFT], air: [A("پ‌زد‌ال P.11", "PZL P.11", "جنگنده", "1933", "PZL P.11")], navy: [A("ناوشکن رژله فردیناند", "Regele Ferdinand", "ناوشکن", "1930", "Romanian destroyer Regele Ferdinand")] },
    BG: { ground: [MAN, A("مسلسل ماکسیم", "Maxim gun", "مسلسل متوسط", "1910", "Maxim gun")], air: [A("آویا B-534", "Avia B-534", "جنگنده", "1938", "Avia B-534")], navy: [A("اژدرافکن دراژکی", "Drazki", "ناو اژدرافکن", "1908", "Bulgarian torpedo boat Drazki")] },
    FI: { ground: [MOS, A("مسلسل دستی سومی KP/-31", "Suomi KP/-31", "مسلسل دستی", "1931", "Suomi KP/-31"), A("ویکرز ۶ تنی", "Vickers 6-Ton", "تانک سبک", "1933", "Vickers 6-Ton")], air: [A("فوکر D.XXI", "Fokker D.XXI", "جنگنده", "1936", "Fokker D.XXI")], navy: [A("وایناموینن", "Väinämöinen", "ناو دفاع ساحلی", "1932", "Finnish coastal defence ship Väinämöinen")] },
    TH: { ground: [A("تفنگ ماوزر تیپ ۴۶", "Siamese Mauser Type 46", "تفنگ پیاده‌نظام", "1903", "Gewehr 98"), CAR], air: [A("کرتیس هاوک ۳", "Curtiss Hawk III", "جنگنده", "1935", "Curtiss Hawk III")], navy: [A("تونبوری", "HTMS Thonburi", "ناو دفاع ساحلی", "1938", "HTMS Thonburi")] },
    CA: { ground: [LE, VK], air: [A("آرمسترانگ ویتورث سیسکین", "Armstrong Whitworth Siskin", "جنگنده", "1927", "Armstrong Whitworth Siskin")], navy: [A("ناوشکن‌های رده ساگنی", "Saguenay-class", "ناوشکن", "1931", "Saguenay-class destroyer")] },
    AU: { ground: [LE, VK], air: [A("هاوکر دمون", "Hawker Demon", "جنگنده", "1935", "Hawker Demon")], navy: [A("اچ‌ام‌ای‌اس استرالیا", "HMAS Australia", "رزمناو سنگین", "1928", "HMAS Australia (D84)")] },
    NZ: { ground: [LE, VK], air: [A("ویکرز ویلدبیست", "Vickers Vildebeest", "بمب‌افکن اژدرافکن", "1935", "Vickers Vildebeest")], navy: [A("اچ‌ام‌اس آشیلیز", "HMS Achilles", "رزمناو سبک", "1936", "HMS Achilles (70)")] },
    IN: { ground: [LE, VK], air: [A("وستلند وپیتی", "Westland Wapiti", "بمب‌افکن سبک", "1927", "Westland Wapiti")], navy: [] },
    ZA: { ground: [LE, VK], air: [A("هاوکر هارتبیس", "Hawker Hartbees", "بمب‌افکن سبک", "1935", "Hawker Hartbees")], navy: [] },
    NL: { ground: [MAN, A("مسلسل سبک لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun")], air: [A("فوکر D.XVII", "Fokker D.XVII", "جنگنده", "1931", "Fokker D.XVII")], navy: [A("رزمناو دی رویتر", "HNLMS De Ruyter", "رزمناو سبک", "1936", "HNLMS De Ruyter (1935)")] },
    BE: { ground: [A("تفنگ ماوزر مدل ۱۸۸۹", "FN Mauser Model 1889", "تفنگ پیاده‌نظام", "1889", "Gewehr 98"), RFT], air: [A("فیری فاکس", "Fairey Fox", "بمب‌افکن سبک", "1932", "Fairey Fox")], navy: [] },
    NO: { ground: [KRAG], air: [A("فوکر C.V", "Fokker C.V", "شناسایی", "1926", "Fokker C.V")], navy: [A("ناوهای دفاع ساحلی رده آیدسوول", "Eidsvold-class", "ناو دفاع ساحلی", "1900", "Eidsvold-class coastal defence ship")] },
    DK: { ground: [KRAG, A("مسلسل مادسن", "Madsen machine gun", "مسلسل سبک", "1902", "Madsen machine gun")], air: [A("فوکر C.V", "Fokker C.V", "شناسایی", "1926", "Fokker C.V")], navy: [A("نیلس یول", "HDMS Niels Juel", "ناو دفاع ساحلی", "1923", "HDMS Niels Juel (1918)")] },
    GR: { ground: [A("تفنگ مانلیشر-شونائور", "Mannlicher–Schönauer", "تفنگ پیاده‌نظام", "1903", "Mannlicher–Schönauer"), HOT], air: [P25], navy: [A("رزمناو گئورگیوس آوروف", "Georgios Averof", "رزمناو زرهی", "1911", "Greek cruiser Georgios Averof")] },
    YU: { ground: [MZR, ZB], air: [A("ایکاروس IK-2", "Ikarus IK-2", "جنگنده", "1935", "Ikarus IK-2")], navy: [A("ناوشکن دوبروونیک", "Dubrovnik", "ناوشکن", "1932", "Yugoslav destroyer Dubrovnik")] },
    CZ: { ground: [ZB, A("تانک سبک LT vz. 34", "LT vz. 34", "تانک سبک", "1934", "LT vz. 34"), A("تانک سبک LT vz. 35", "LT vz. 35", "تانک سبک", "1935", "LT vz. 35")], air: [A("آویا B-534", "Avia B-534", "جنگنده", "1934", "Avia B-534")], navy: [] },
    LU: { ground: [A("تفنگ لبل", "Lebel Model 1886", "تفنگ پیاده‌نظام", "1886", "Lebel Model 1886 rifle")], air: [], navy: [] },
    BR: { ground: [A("تفنگ ماوزر مدل ۱۹۰۸", "Mauser Model 1908", "تفنگ پیاده‌نظام", "1908", "Gewehr 98"), VK], air: [A("کرتیس فالکن", "Curtiss Falcon", "شناسایی", "1927", "Curtiss Falcon")], navy: [A("میناس جرایس", "Minas Geraes", "ناو جنگی", "1910", "Brazilian battleship Minas Geraes")] },
    MX: { ground: [A("تفنگ ماوزر مکزیکی", "Mexican Mauser", "تفنگ پیاده‌نظام", "1936", "Gewehr 98"), HOT], air: [A("وات O2U کورسر", "Vought O2U Corsair", "شناسایی", "1930", "Vought O2U Corsair")], navy: [] },
    AR: { ground: [A("تفنگ ماوزر مدل ۱۹۰۹", "Mauser Model 1909", "تفنگ پیاده‌نظام", "1909", "Gewehr 98"), VK], air: [A("دووتین D.21", "Dewoitine D.21", "جنگنده", "1930", "Dewoitine D.21")], navy: [A("ریواداویا", "ARA Rivadavia", "ناو جنگی", "1914", "ARA Rivadavia")] },
    CL: { ground: [A("تفنگ ماوزر مدل ۱۹۱۲", "Mauser Model 1912", "تفنگ پیاده‌نظام", "1912", "Gewehr 98"), HOT], air: [], navy: [A("آلمیرانته لاتوره", "Almirante Latorre", "ناو جنگی", "1915", "Chilean battleship Almirante Latorre")] },
    CO: { ground: [A("تفنگ ماوزر مدل ۱۹۱۲", "Mauser Model 1912", "تفنگ پیاده‌نظام", "1912", "Gewehr 98"), HOT], air: [], navy: [] },
    PE: { ground: [A("تفنگ ماوزر مدل ۱۹۰۹", "Mauser Model 1909", "تفنگ پیاده‌نظام", "1909", "Gewehr 98"), VK], air: [A("وات O2U کورسر", "Vought O2U Corsair", "شناسایی", "1930", "Vought O2U Corsair")], navy: [A("آلمیرانته گراو", "BAP Almirante Grau", "رزمناو سبک", "1906", "BAP Almirante Grau")] },
    VE: { ground: [MZR, HOT], air: [], navy: [] },
    CU: { ground: [SPR, VK], air: [], navy: [] },
    EE: { ground: [MOS, A("مسلسل ماکسیم", "Maxim gun", "مسلسل متوسط", "1910", "Maxim gun")], air: [], navy: [A("زیردریایی کالِو", "Kalev", "زیردریایی", "1936", "Estonian submarine Kalev")] },
    LV: { ground: [MOS, A("مسلسل ماکسیم", "Maxim gun", "مسلسل متوسط", "1910", "Maxim gun")], air: [A("گلاستر گلادیاتور", "Gloster Gladiator", "جنگنده", "1938", "Gloster Gladiator")], navy: [A("زیردریایی رونیس", "Ronis", "زیردریایی", "1926", "Latvian submarine Ronis")] },
    LT: { ground: [MOS, A("مسلسل ماکسیم", "Maxim gun", "مسلسل متوسط", "1910", "Maxim gun")], air: [A("آنبو IV", "ANBO-IV", "شناسایی", "1931", "ANBO-IV")], navy: [A("پرزیدنتاس اسمتونا", "Prezidentas Smetona", "ناوچهٔ توپدار", "1927", "Prezidentas Smetona")] },
    TB: { ground: [LE, A("مسلسل سبک لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun")], air: [], navy: [] },
    NP: { ground: [LE, A("تفنگ مارتینی-هنری", "Martini–Henry", "تفنگ پیاده‌نظام", "1871", "Martini–Henry")], air: [], navy: [] },
    BT: { ground: [LE, A("تفنگ مارتینی-هنری", "Martini–Henry", "تفنگ پیاده‌نظام", "1871", "Martini–Henry")], air: [], navy: [] },
    YE: { ground: [A("تفنگ کارکانو", "Carcano M1891", "تفنگ پیاده‌نظام", "1891", "Carcano"), MZR], air: [], navy: [] },
    OM: { ground: [LE, A("تفنگ مارتینی-هنری", "Martini–Henry", "تفنگ پیاده‌نظام", "1871", "Martini–Henry")], air: [], navy: [] },
    IS: { ground: [], air: [], navy: [A("گشتی گارد ساحلی اوتین", "ICGV Óðinn", "کشتی گارد ساحلی", "1926", "ICGV Óðinn")] },
    AL: { ground: [MAN, SCH], air: [], navy: [] },
    UY: { ground: [A("تفنگ ماوزر مدل ۱۸۹۵", "Mauser Model 1895", "تفنگ پیاده‌نظام", "1895", "Gewehr 98"), HOT], air: [P25], navy: [] },
    PY: { ground: [A("تفنگ ماوزر پاراگوئه‌ای", "Paraguayan Mauser", "تفنگ پیاده‌نظام", "1927", "Gewehr 98"), A("مسلسل شوارتسلوزه", "Schwarzlose MG M.07/12", "مسلسل متوسط", "1912", "Schwarzlose MG M.07/12")], air: [P25], navy: [A("ناوچه‌های رده هومایتا", "Humaitá-class gunboats", "ناوچهٔ توپدار", "1931", "Paraguayan gunboat Humaitá")] },
    BO: { ground: [A("تفنگ ماوزر مدل ۱۹۰۷", "Mauser Model 1907", "تفنگ پیاده‌نظام", "1907", "Gewehr 98"), VK], air: [A("کرتیس فالکن", "Curtiss Falcon", "شناسایی", "1927", "Curtiss Falcon")], navy: [] },
    EC: { ground: [MZR, HOT], air: [], navy: [] },
    GT: { ground: [MZR, HOT], air: [], navy: [] },
    HN: { ground: [MZR, HOT], air: [], navy: [] },
    SV: { ground: [MZR, HOT], air: [], navy: [] },
    NI: { ground: [SPR, A("مسلسل لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun")], air: [], navy: [] },
    CR: { ground: [MZR, HOT], air: [], navy: [] },
    PA: { ground: [SPR, A("مسلسل براونینگ M1917", "M1917 Browning machine gun", "مسلسل متوسط", "1917", "M1917 Browning machine gun")], air: [], navy: [] },
    DO: { ground: [SPR, A("مسلسل لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun")], air: [], navy: [] },
    HT: { ground: [SPR, A("مسلسل لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun")], air: [], navy: [] },
    LR: { ground: [SPR, VK], air: [], navy: [] },
    PH: { ground: [SPR, A("مسلسل براونینگ M1917", "M1917 Browning machine gun", "مسلسل متوسط", "1917", "M1917 Browning machine gun")], air: [A("بوئینگ P-12", "Boeing P-12", "جنگنده", "1929", "Boeing P-12")], navy: [] },
    SA: { ground: [LE, A("مسلسل لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun")], air: [], navy: [] },
    IQ: { ground: [LE, VK], air: [A("هاوکر نسر", "Hawker Nisr", "بمب‌افکن سبک", "1934", "Hawker Hart")], navy: [] },
    EG: { ground: [LE, VK], air: [A("دوهاویلند DH.60 موث", "de Havilland DH.60 Moth", "آموزشی و شناسایی", "1932", "De Havilland DH.60 Moth")], navy: [] },
    ET: { ground: [A("تفنگ ماوزر vz. 24", "Mauser vz. 24", "تفنگ پیاده‌نظام", "1924", "Gewehr 98"), HOT], air: [P25], navy: [] },
    AF: { ground: [LE, A("مسلسل ویکرز", "Vickers machine gun", "مسلسل متوسط", "1912", "Vickers machine gun")], air: [P25], navy: [] },
    IR: { ground: [A("تفنگ ماوزر vz. 98/29", "Vz. 98/29 (Persian Mauser)", "تفنگ پیاده‌نظام", "1930", "Gewehr 98"), ZB], air: [A("هاوکر فیوری", "Hawker Fury (Persian)", "جنگنده", "1934", "Hawker Fury"), A("هاوکر آداکس", "Hawker Audax", "بمب‌افکن سبک", "1935", "Hawker Audax")], navy: [A("ناوچه‌های ببر و پلنگ", "Babr and Palang", "ناوچهٔ توپدار", "1932", "Imperial Iranian Navy")] },
    MN: { ground: [MOS, A("مسلسل ماکسیم", "Maxim gun", "مسلسل متوسط", "1910", "Maxim gun"), A("خودروی زرهی BA-6", "BA-6", "خودروی زرهی", "1936", "BA-6")], air: [A("پولیکارپوف R-5", "Polikarpov R-5", "شناسایی", "1929", "Polikarpov R-5")], navy: [] },
    TU: { ground: [MOS, A("مسلسل ماکسیم", "Maxim gun", "مسلسل متوسط", "1910", "Maxim gun")], air: [], navy: [] },
    CP: { ground: [A("تفنگ هانیانگ ۸۸", "Hanyang Type 88", "تفنگ پیاده‌نظام", "1895", "Hanyang 88"), A("ماوزر C96", "Mauser C96", "تپانچه", "1896", "Mauser C96")], air: [], navy: [] },
    MZ: { ground: [A("تفنگ آریساکا تیپ ۳۸", "Type 38 rifle", "تفنگ پیاده‌نظام", "1905", "Type 38 rifle"), A("مسلسل سنگین تیپ ۳", "Type 3 heavy machine gun", "مسلسل سنگین", "1914", "Type 3 heavy machine gun")], air: [A("کاواساکی تیپ ۸۸", "Kawasaki Type 88", "شناسایی", "1929", "Kawasaki Type 88")], navy: [] },
    AT: { ground: [MAN, SCH, A("خودروی زرهی ADGZ", "Steyr ADGZ", "خودروی زرهی", "1935", "ADGZ")], air: [A("فیات CR.20", "Fiat CR.20", "جنگنده", "1926", "Fiat CR.20")], navy: [] },
    ES: { ground: [A("تفنگ ماوزر M1916", "Mauser Model 1916", "تفنگ پیاده‌نظام", "1916", "Gewehr 98"), HOT, RFT], air: [A("هیسپانو E-34", "Hispano E-34", "آموزشی", "1934", "Hispano-Suiza")], navy: [A("خایمه اول", "Jaime I", "ناو جنگی", "1921", "Spanish battleship Jaime I"), A("رزمناو کاناریاس", "Canarias", "رزمناو سنگین", "1936", "Spanish cruiser Canarias")] },
    PT: { ground: [A("تفنگ ماوزر-ورگیرو", "Mauser–Vergueiro m/1904", "تفنگ پیاده‌نظام", "1904", "Mauser-Vergueiro"), VK], air: [A("برگه ۱۹", "Breguet 19", "شناسایی", "1925", "Breguet 19")], navy: [A("آفونسو د آلبوکرکی", "NRP Afonso de Albuquerque", "ناوچهٔ توپدار", "1934", "NRP Afonso de Albuquerque")] },
    SE: { ground: [A("تفنگ ماوزر سوئدی M96", "Swedish Mauser M96", "تفنگ پیاده‌نظام", "1896", "Swedish Mauser"), A("تانک سبک Strv m/31", "Strv m/31", "تانک سبک", "1931", "Strv m/31")], air: [A("هاوکر هارت", "Hawker Hart (B 4)", "بمب‌افکن سبک", "1935", "Hawker Hart")], navy: [A("گوستاف پنجم", "HSwMS Gustaf V", "ناو دفاع ساحلی", "1922", "HSwMS Gustaf V")] },
    CH: { ground: [A("کارابین K31", "Karabiner 31", "تفنگ پیاده‌نظام", "1933", "Schmidt–Rubin"), A("مسلسل ماکسیم MG 11", "MG 11", "مسلسل متوسط", "1911", "MG 11")], air: [A("دووتین D.27", "Dewoitine D.27", "جنگنده", "1930", "Dewoitine D.27")], navy: [] },
    IE: { ground: [LE, A("خودروی زرهی رولزرویس", "Rolls-Royce Armoured Car", "خودروی زرهی", "1920", "Rolls-Royce Armoured Car")], air: [A("آورو ۶۳۱ کادت", "Avro 631 Cadet", "آموزشی", "1934", "Avro Cadet")], navy: [A("موئیرچو", "Muirchú", "کشتی گشتی", "1908", "Muirchú")] }
  };
  Object.keys(EXTRA).forEach(function (k) { if (!DATA[k]) DATA[k] = EXTRA[k]; });

  var BRANCHES = [
    { id: "ground", fa: "نیروی زمینی", icon: "🪖" },
    { id: "air", fa: "نیروی هوایی", icon: "✈️" },
    { id: "navy", fa: "نیروی دریایی", icon: "⚓" }
  ];
  var tab = "ground";
  var COVER_IMG = "https://commons.wikimedia.org/wiki/Special:FilePath/Medium_Tank_Mk_II_and_a_Scammell_Pioneer_tank_transporter.jpg?width=1280";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function fa(n) {
    try { return new Intl.NumberFormat("fa-IR").format(Number(n) || 0); } catch (e) { return String(n); }
  }

  /* ---- تصاویر: خواندن تصویر اصلی مقاله از ویکی‌پدیا، با ذخیرهٔ محلی ---- */
  var memo = {};
  function lookup(title) {
    if (memo[title]) return memo[title];
    var key = "bk_mil_img2:" + title, cached = "";
    try { cached = localStorage.getItem(key) || ""; } catch (e) {}
    if (cached) { memo[title] = Promise.resolve(cached); return memo[title]; }
    var url = "https://en.wikipedia.org/w/api.php?action=query&format=json&origin=*&redirects=1&prop=pageimages&piprop=thumbnail&pithumbsize=480&titles=" + encodeURIComponent(title);
    memo[title] = fetch(url)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        var u = "";
        var pages = j && j.query && j.query.pages;
        if (pages) Object.keys(pages).forEach(function (k) {
          if (!u && pages[k].thumbnail && pages[k].thumbnail.source) u = pages[k].thumbnail.source;
        });
        if (u) { try { localStorage.setItem(key, u); } catch (e) {} }
        return u;
      })
      .catch(function () { return ""; });
    return memo[title];
  }
  function hydrate(root) {
    var imgs = root.querySelectorAll("img[data-wiki]");
    Array.prototype.forEach.call(imgs, function (img) {
      var t = img.getAttribute("data-wiki");
      if (!t) return;
      lookup(t).then(function (u) {
        if (!u) return;
        img.onerror = function () {
          img.onerror = null; img.classList.remove("ok"); img.removeAttribute("src");
          if (img.parentNode) img.parentNode.classList.remove("has-img");
        };
        img.onload = function () {
          img.classList.add("ok");
          if (img.parentNode) img.parentNode.classList.add("has-img");
        };
        img.src = u;
      });
    });
  }

  /* ---- استایل ---- */
  function injectCss() {
    if (document.getElementById("bk-mil-css")) return;
    var st = document.createElement("style");
    st.id = "bk-mil-css";
    st.textContent =
      ".mil-photo{position:relative;overflow:hidden;background:#0d1a2b}" +
      ".mil-photo.has-img:before{display:none}" +
      ".mil-photo:before{content:attr(data-ph);position:absolute;inset:0;display:grid;place-items:center;font-size:34px;background:linear-gradient(135deg,#17283e,#0a1320);opacity:.9}" +
      ".mil-photo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .3s}" +
      ".mil-photo img.ok{opacity:1}" +
      ".mil-tabs{display:flex;gap:7px;margin:12px 0}" +
      ".mil-tabs button{flex:1;appearance:none;border:1px solid var(--border-bright);border-radius:10px;background:#111e33;color:#cbd5e1;padding:9px 6px;font-family:inherit;font-size:12px;cursor:pointer}" +
      ".mil-tabs button.active{color:#fbbf24;background:rgba(245,158,11,.12);border-color:rgba(245,158,11,.35)}" +
      ".mil-meta{display:flex;flex-direction:column;gap:3px;color:var(--text-muted);font-size:10px;line-height:1.7}" +
      ".mil-meta b{color:#e2e8f0;font-weight:700;direction:ltr;text-align:right;overflow-wrap:anywhere}" +
      ".mil-unit{font-size:10px;color:var(--text-muted)}" +
      ".mil-card .military-buy-row input{width:52px}" +
      ".mil-year{align-self:flex-start;font-size:10px;color:#fbbf24;border:1px solid rgba(245,158,11,.3);background:rgba(245,158,11,.08);border-radius:7px;padding:2px 7px}";
    document.head.appendChild(st);
  }

  /* ---- نمایش ---- */
  var CAT_OF = { ground: "land", air: "air", navy: "sea" };
  function serverCatalog() {
    return (typeof S !== "undefined" && S && S.military_catalog) || {};
  }
  /* قیمت و شناسهٔ خرید هر مورد از فهرست سرور (military_forces.py) پیدا می‌شود؛
     نام، نقش، سال و تصویر فقط از DATA همین فایل می‌آید. */
  /* قیمت پایهٔ هر نقش (همان قیمت‌های سرور در military_forces.py)؛ فقط وقتی سرور فهرست را نفرستد استفاده می‌شود. */
  var PRICE = {"land|تفنگ استاندارد پیاده‌نظام": [500, "هر محموله: ۱٬۰۰۰ قبضه"], "land|مسلسل سبک آب‌خنک": [900, "هر محموله: ۱۰۰ قبضه"], "land|مسلسل سبک رایش‌سور": [900, "هر محموله: ۱۰۰ قبضه"], "land|توپخانهٔ صحرایی": [4000, "هر آتشبار: ۶ قبضه"], "land|تانک سبک آزمایشی رایش‌سور": [4500, "هر دستگاه"], "land|تانک سبک آموزشی؛ تحویل از ۱۹۳۴": [4500, "هر دستگاه"], "air|جنگندهٔ دوباله": [11000, "هر فروند"], "air|شناسایی و بمب‌افکن سبک": [14000, "هر فروند"], "air|بمب‌افکن": [14000, "هر فروند"], "air|ترابری و بمب‌افکن": [14000, "هر فروند"], "sea|رزمناو سنگین «جیبی»": [45000, "هر فروند"], "sea|رزمناو سنگین «جیبی»؛ تحویل نوامبر ۱۹۳۴": [45000, "هر فروند"], "sea|رزمناو سبک": [35000, "هر فروند"], "sea|ناو جنگی قدیمی (پیش‌دردنات)": [80000, "هر فروند"], "land|مسلسل متوسط": [900, "هر محموله: ۱۰۰ قبضه"], "land|تانک سبک": [4500, "هر دستگاه"], "land|تانکت شناسایی": [4500, "هر دستگاه"], "air|جنگنده": [11000, "هر فروند"], "air|بمب‌افکن و پرنده‌قایقی": [13000, "هر فروند"], "air|شناسایی": [8000, "هر فروند"], "sea|ناو جنگی": [80000, "هر فروند"], "sea|رزمناو سنگین": [45000, "هر فروند"], "sea|ناوشکن": [20000, "هر فروند"], "land|مسلسل سنگین": [900, "هر محموله: ۱۰۰ قبضه"], "land|تانک متوسط": [7000, "هر دستگاه"], "land|خودروی زرهی": [3500, "هر دستگاه"], "air|جنگندهٔ ارتش": [11000, "هر فروند"], "air|جنگندهٔ ناو هواپیمابر": [11000, "هر فروند"], "air|بمب‌افکن اژدرافکن ناو هواپیمابر": [14000, "هر فروند"], "sea|ناو هواپیمابر": [90000, "هر فروند"], "land|مسلسل متوسط آب‌خنک": [900, "هر محموله: ۱۰۰ قبضه"], "land|مسلسل سبک": [900, "هر محموله: ۱۰۰ قبضه"], "land|تانکت": [4500, "هر دستگاه"], "air|بمب‌افکن سبک": [14000, "هر فروند"], "air|بمب‌افکن سنگین": [20000, "هر فروند"], "air|پرنده‌قایقی گشتی": [13000, "هر فروند"], "sea|رزم‌ناو (battlecruiser)": [70000, "هر فروند"], "land|تفنگ خودکار": [500, "هر محموله: ۱٬۰۰۰ قبضه"], "land|تانک سنگین": [9000, "هر دستگاه"], "air|جنگندهٔ نیروی دریایی": [11000, "هر فروند"], "land|تفنگ پیاده‌نظام": [500, "هر محموله: ۱٬۰۰۰ قبضه"], "land|تانک پیاده‌نظام": [6000, "هر دستگاه"], "land|تانک سنگین؛ نمونه‌های اولیه، تولید از ۱۹۳۵": [9000, "هر دستگاه"], "air|شناسایی و بمب‌افکن": [14000, "هر فروند"], "sea|ناو جنگی؛ خوابانده‌شده در ۱۹۳۲، پیش از تکمیل": [80000, "هر فروند"], "land|تانک سریع": [6000, "هر دستگاه"], "land|تانک متوسط چندبرجکی": [7000, "هر دستگاه"], "land|تانک سنگین پنج‌برجکی": [9000, "هر دستگاه"], "air|جنگندهٔ تک‌باله؛ ورود به خدمت ۱۹۳۴": [11000, "هر فروند"], "air|بمب‌افکن سنگین چهارموتوره": [20000, "هر فروند"], "sea|ناو جنگی (ناوگان بالتیک)": [80000, "هر فروند"], "sea|ناو جنگی (ناوگان دریای سیاه)": [80000, "هر فروند"], "sea|زیردریایی": [22000, "هر فروند"], "land|تانک سبک وارداتی": [4500, "هر دستگاه"], "air|جنگندهٔ بال مرغ‌دریایی": [11000, "هر فروند"], "sea|ناوچهٔ توپدار": [9000, "هر فروند"], "land|تفنگ ساخت کارخانهٔ هانیانگ (بر پایهٔ ماوزر گِوِر ۸۸)": [500, "هر محموله: ۱٬۰۰۰ قبضه"], "land|تپانچهٔ پرکاربرد افسران و گارد": [400, "هر محموله: ۱٬۰۰۰ قبضه"], "land|تانکت وارداتی": [4500, "هر دستگاه"], "air|جنگندهٔ وارداتی": [11000, "هر فروند"], "sea|رزم‌ناو (battlecruiser) و گوهر ناوگان": [70000, "هر فروند"], "sea|ناو اژدرافکن": [8000, "هر فروند"], "land|مسلسل دستی": [900, "هر محموله: ۱۰۰ قبضه"], "sea|ناو دفاع ساحلی": [30000, "هر فروند"], "air|بمب‌افکن اژدرافکن": [14000, "هر فروند"], "sea|رزمناو زرهی": [35000, "هر فروند"], "sea|کشتی گارد ساحلی": [9000, "هر فروند"], "air|آموزشی و شناسایی": [8000, "هر فروند"], "land|تپانچه": [400, "هر محموله: ۱٬۰۰۰ قبضه"], "air|آموزشی": [6000, "هر فروند"], "sea|کشتی گشتی": [9000, "هر فروند"]};
  function itemId(code, en) {
    return code.toLowerCase() + "_" + String(en).toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  }
  function shopFor(code, cat, item) {
    var id = itemId(code, item[1]), sc = serverCatalog()[id];
    if (sc) return { id: id, price: sc.price, unit: sc.unit_label };
    var p = PRICE[cat + "|" + item[2]];
    return { id: id, price: p ? p[0] : 0, unit: p ? p[1] : "هر واحد" };
  }
  function card(item, icon, shop, owned) {
    var buy = "";
    if (shop) {
      var sid = esc(shop.id);
      buy = '<span class="mil-unit">' + esc(shop.unit || "هر واحد") + '</span>' +
        '<div class="military-item-price"><b>' + fa(shop.price) + ' دلار</b><span class="military-item-owned">موجودی: ' + fa(owned) + '</span></div>' +
        '<div class="military-buy-row" style="margin-top:0"><input id="military-qty-' + sid + '" type="number" min="1" max="50" value="1" inputmode="numeric" aria-label="تعداد خرید">' +
        '<button class="btn btn-gold" onclick="purchaseMilitaryItem(\'' + sid + '\')">خرید</button></div>';
    }
    return '<article class="management-building-card mil-card">' +
      '<div class="management-photo mil-photo" data-ph="' + icon + '"><img data-wiki="' + esc(item[4]) + '" alt="' + esc(item[0]) + '" loading="lazy"></div>' +
      '<div class="management-building-content"><strong>' + esc(item[0]) + '</strong>' +
      '<div class="mil-meta"><span>' + esc(item[2]) + '</span><b>' + esc(item[1]) + '</b></div>' +
      '<span class="mil-year">' + esc(String(item[3]).replace(/[0-9]/g, function (c) { return "۰۱۲۳۴۵۶۷۸۹"[c]; })) + '</span>' + buy + '</div></article>';
  }

  function viewHtml() {
    var r = S.p, code = String(r.c || "").toUpperCase();
    var d = DATA[code];
    var cname = (typeof COUNTRIES !== "undefined" && COUNTRIES[code] && COUNTRIES[code].name_fa) || code;
    var back = '<button type="button" class="management-back" onclick="setManagementSection(\'overview\')">بازگشت به مدیریت کشور</button>';
    var head = '<div class="management-section-title"><div><small>توان رزمی · ۱۹۳۴</small><h3>نیروی نظامی · ' + esc(cname) + '</h3></div></div>';
    var hero = '<div class="intelligence-cover management-section-hero"><img src="' + COVER_IMG + '" alt="تصویر نیروی نظامی" loading="eager" decoding="async" onerror="if(!this.dataset.fallback){this.dataset.fallback=\'1\';this.src=\'static/military/infantry.svg\'}else{this.onerror=null;this.parentElement.classList.add(\'image-missing\');this.remove()}">' +
      '<div class="intelligence-cover-copy"><small>ارتش کشور</small><strong>نیروی نظامی</strong><span>در این بخش ترکیب نیروی زمینی، هوایی و دریایی کشور در سال ۱۹۳۴ را می‌بینید: نام دقیق تاریخی هر یگان و تجهیزات، نقش آن در ارتش و سال ورودش به خدمت. می‌توانید هر مورد را بخرید؛ هزینه از خزانهٔ کشور کسر می‌شود.</span></div></div>';
    var inv = r.military_inventory || {};
    var total = Object.keys(inv).reduce(function (a, k) { return a + (Number(inv[k]) || 0); }, 0);
    var strip = '<div class="management-resource-strip"><div><small>خزانه</small><strong>' + fa(r.money) + ' دلار</strong></div><div><small>اقلام خریداری‌شده</small><strong>' + fa(total) + '</strong></div></div>';
    if (!d) return back + head + hero + strip;
    var avail = BRANCHES.filter(function (x) { return (d[x.id] || []).length; });
    if (avail.length && !avail.some(function (x) { return x.id === tab; })) tab = avail[0].id;
    var tabs = '<div class="mil-tabs">' + avail.map(function (b) {
      return '<button type="button" class="' + (b.id === tab ? "active" : "") + '" onclick="setMilitaryTab(\'' + b.id + '\')">' + b.icon + " " + b.fa + "</button>";
    }).join("") + "</div>";
    var b = BRANCHES.filter(function (x) { return x.id === tab; })[0] || BRANCHES[0];
    var items = d[b.id] || [];
    var list = '<div class="management-building-grid">' + items.map(function (it) {
      var sh = shopFor(code, CAT_OF[b.id], it);
      return card(it, b.icon, sh, Number(inv[sh.id]) || 0);
    }).join("") + "</div>";
    return back + head + hero + strip + tabs + list;
  }

  function overviewCard() {
    return '<button class="management-root-card" type="button" onclick="setManagementSection(\'military\')">' +
      '<div class="management-photo"><img src="' + COVER_IMG + '" alt="نیروی نظامی" loading="lazy" onerror="this.onerror=null;this.src=\'static/military/infantry.svg\'"></div>' +
      "<span><small>ارتش و تدارکات</small><strong>نیروی نظامی</strong><em>نیروی زمینی، هوایی و دریایی · خرید و موجودی ارتش</em></span><b>‹</b></button>";
  }

  function augment() {
    var dossier = document.getElementById("player-command-dossier");
    if (!dossier || typeof S === "undefined" || !S || !S.p || !S.p.c || S.p.alive === false) return;
    injectCss();
    var sec = typeof managementSection !== "undefined" ? managementSection : "overview";
    if (sec === "military") {
      dossier.innerHTML = '<div class="management-dashboard">' + viewHtml() + "</div>";
      var title = document.getElementById("season-screen-title");
      if (title) title.textContent = "نیروی نظامی";
      hydrate(dossier);
    } else if (sec === "overview") {
      var grid = dossier.querySelector(".management-root-grid");
      if (grid) {
        Array.prototype.forEach.call(grid.querySelectorAll("button.management-root-card"), function (b) {
          var oc = b.getAttribute("onclick") || "";
          if (oc.indexOf("'military'") !== -1 && !b.hasAttribute("data-bk-mil")) b.parentNode.removeChild(b);
        });
      }
      if (grid && !grid.querySelector("[data-bk-mil]")) {
        var wrap = document.createElement("div");
        wrap.innerHTML = overviewCard();
        var el = wrap.firstChild;
        el.setAttribute("data-bk-mil", "1");
        grid.appendChild(el);
      }
    }
  }

  window.setMilitaryTab = function (t) {
    tab = t || "ground";
    if (typeof window.showManagementView === "function") window.showManagementView();
  };

  /* ---- نصب روی تابع نمایش مدیریت کشور (پس از بارگذاری اسکریپت اصلی) ---- */
  var tries = 0;
  (function install() {
    if (window.__bkMilInstalled) return;
    if (typeof window.showManagementView === "function") {
      var orig = window.showManagementView;
      window.showManagementView = function () {
        var res = orig.apply(this, arguments);
        try { augment(); } catch (e) { if (window.console) console.error("[bk-military]", e); }
        return res;
      };
      window.__bkMilInstalled = true;
      try { if (typeof liveTab !== "undefined" && liveTab === "manage") window.showManagementView(); } catch (e) {}
      return;
    }
    if (++tries < 150) setTimeout(install, 200);
  })();
})();
