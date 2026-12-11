"""Extra historical equipment per country (1934-1939), merged into military_forces.FORCES.

Each entry: (category, Persian name, original name, role, service year, Wikipedia title, price class).
Shared export designs are defined once and given to every country that fielded them.
The same list is mirrored into static/bk_military.js so the client shows the same items.
"""

UNIT_LABELS = {
    ("land", 400): "هر محموله: ۱٬۰۰۰ قبضه", ("land", 500): "هر محموله: ۱٬۰۰۰ قبضه",
    ("land", 900): "هر محموله: ۱۰۰ قبضه", ("land", 1500): "هر آتشبار: ۶ قبضه",
    ("land", 3000): "هر آتشبار: ۶ قبضه", ("land", 3500): "هر آتشبار: ۶ قبضه",
    ("land", 4000): "هر آتشبار: ۶ قبضه", ("land", 4500): "هر آتشبار: ۶ قبضه", ("land", 5000): "هر آتشبار: ۴ قبضه",
}


def unit_label(cat, price, role):
    if cat == "land" and ("تانک" in role or "خودرو" in role):
        return "هر دستگاه"
    if cat in ("air", "sea"):
        return "هر فروند"
    return UNIT_LABELS.get((cat, price), "هر واحد")


def L(fa, en, role, year, wiki, price):
    return ("land", fa, en, role, year, wiki, price)


def A(fa, en, role, year, wiki, price):
    return ("air", fa, en, role, year, wiki, price)


def N(fa, en, role, year, wiki, price):
    return ("sea", fa, en, role, year, wiki, price)


# ---------- shared designs ----------
# infantry weapons
ZB26 = L("مسلسل سبک ZB vz. 26", "ZB vz. 26", "مسلسل سبک", "1926", "ZB vz. 26", 900)
MADSEN = L("مسلسل سبک مدسن", "Madsen machine gun", "مسلسل سبک", "1902", "Madsen machine gun", 900)
LEWIS = L("مسلسل لوئیس", "Lewis gun", "مسلسل سبک", "1914", "Lewis gun", 900)
VICKERS = L("مسلسل ویکرز", "Vickers machine gun", "مسلسل متوسط آب‌خنک", "1912", "Vickers machine gun", 900)
M1919 = L("مسلسل براونینگ M1919", "M1919 Browning machine gun", "مسلسل متوسط", "1919", "M1919 Browning machine gun", 900)
BREDA30 = L("مسلسل سبک بردا M30", "Breda M30", "مسلسل سبک", "1930", "Breda 30", 900)
BREDA37 = L("مسلسل سنگین بردا M37", "Breda M37", "مسلسل سنگین", "1937", "Breda M37", 900)
BREN = L("مسلسل سبک برن", "Bren light machine gun", "مسلسل سبک", "1938", "Bren light machine gun", 900)
MG34 = L("مسلسل چندمنظورهٔ MG 34", "MG 34", "مسلسل سنگین چندمنظوره", "1936", "MG 42", 900)
DSHK = L("مسلسل سنگین DShK", "DShK", "مسلسل سنگین", "1938", "DShK", 900)
TYPE11 = L("مسلسل سبک تیپ ۱۱", "Type 11 light machine gun", "مسلسل سبک", "1922", "Type 11 light machine gun", 900)
TYPE92MG = L("مسلسل سنگین تیپ ۹۲", "Type 92 heavy machine gun", "مسلسل سنگین", "1932", "Type 92 heavy machine gun", 900)
CHATELLERAULT = L("مسلسل سبک شاتلرو FM 24/29", "FM 24/29", "مسلسل سبک", "1929", "FM 24/29 light machine gun", 900)
BROWNING_LMG = L("مسلسل سبک براونینگ wz. 28", "Browning wz. 1928", "مسلسل سبک", "1928", "Browning wz. 1928", 900)
KG_M40 = L("مسلسل سبک کنور-برمزه", "Knorr-Bremse MG 35/36", "مسلسل سبک", "1935", "Kulsprutegevär m/40", 900)
THOMPSON = L("مسلسل دستی تامپسون", "Thompson M1928", "مسلسل دستی", "1928", "Thompson submachine gun", 900)
MP28 = L("مسلسل دستی MP 28", "MP 28", "مسلسل دستی", "1928", "MP 18", 900)
MP38 = L("مسلسل دستی MP 38", "MP 38", "مسلسل دستی", "1938", "MP 40", 900)
SUOMI = L("مسلسل دستی سوئومی", "Suomi KP/-31", "مسلسل دستی", "1931", "Suomi KP/-31", 900)
BERETTA38 = L("مسلسل دستی برتا M1938", "Beretta Model 1938", "مسلسل دستی", "1938", "Beretta M1918", 900)
PPD = L("مسلسل دستی PPD-34", "PPD-34", "مسلسل دستی", "1934", "PPD-40", 900)
ZK383 = L("مسلسل دستی ZK-383", "ZK-383", "مسلسل دستی", "1938", "ZK-383", 900)
EMP = L("مسلسل دستی ارما EMP", "Erma EMP", "مسلسل دستی", "1931", "Erma EMP", 900)
STEN_LIKE_LANCH = L("مسلسل دستی استایر-سولوتورن S1-100", "Steyr-Solothurn S1-100", "مسلسل دستی", "1930", "9×25mm Mauser", 900)
SVT38 = L("تفنگ نیمه‌خودکار SVT-38", "SVT-38", "تفنگ خودکار", "1938", "SVT-40", 500)
GARAND = L("تفنگ نیمه‌خودکار M1 گرند", "M1 Garand", "تفنگ خودکار", "1936", "M1 Garand", 500)
K98K = L("تفنگ کارابین ۹۸k", "Karabiner 98k", "تفنگ پیاده‌نظام", "1935", "Karabiner 98k", 500)
VZ24 = L("تفنگ ماوزر vz. 24", "vz. 24", "تفنگ پیاده‌نظام", "1924", "ZB vz. 26", 500)
FN24 = L("تفنگ ماوزر FN مدل ۱۹۲۴", "FN Model 24 and Model 30", "تفنگ پیاده‌نظام", "1924", "FN Model 24 and Model 30", 500)
ARISAKA99 = L("تفنگ آریساکا تیپ ۹۹", "Type 99 rifle", "تفنگ پیاده‌نظام", "1939", "Type 99 rifle", 500)
MAS36 = L("تفنگ MAS-36", "MAS-36", "تفنگ پیاده‌نظام", "1936", "MAS-36 rifle", 500)
LEE_NO4 = L("تفنگ لی-انفیلد شمارهٔ ۴", "Lee–Enfield No. 4", "تفنگ پیاده‌نظام", "1939", "Lee–Enfield", 500)
CARCANO38 = L("تفنگ کارکانو M38", "Carcano M38", "تفنگ پیاده‌نظام", "1938", "Carcano", 500)
CHIANG = L("تفنگ چیانگ کای‌شک", "Chiang Kai-shek rifle", "تفنگ پیاده‌نظام", "1935", "Chiang Kai-shek rifle", 500)
WZ29 = L("تفنگ ماوزر wz. 29", "Karabinek wz. 29", "تفنگ پیاده‌نظام", "1929", "Karabinek wz. 1929", 500)
# pistols
HIPOWER = L("تپانچهٔ براونینگ های‌پاور", "Browning Hi-Power", "تپانچه", "1935", "Browning Hi-Power", 400)
FN1910 = L("تپانچهٔ FN M1910", "FN Model 1910", "تپانچه", "1910", "FN Model 1910", 400)
LUGER = L("تپانچهٔ لوگر P08", "Luger P08", "تپانچه", "1908", "Luger pistol", 400)
WALTHER = L("تپانچهٔ والتر P38", "Walther P38", "تپانچه", "1938", "Walther P38", 400)
NAGANT = L("هفت‌تیر ناگان M1895", "Nagant M1895", "تپانچه", "1895", "Nagant M1895", 400)
COLT = L("تپانچهٔ کلت M1911", "Colt M1911", "تپانچه", "1911", "M1911 pistol", 400)
WEBLEY = L("هفت‌تیر وبلی", "Webley Revolver", "تپانچه", "1887", "Webley Revolver", 400)
ENFIELD2 = L("هفت‌تیر انفیلد شمارهٔ ۲", "Enfield No. 2", "تپانچه", "1932", "Enfield No. 2", 400)
STEYR12 = L("تپانچهٔ اشتایر M1912", "Steyr M1912", "تپانچه", "1912", "Steyr M1912", 400)
ASTRA = L("تپانچهٔ آسترا ۴۰۰", "Astra 400", "تپانچه", "1921", "Astra 400", 400)
TT33 = L("تپانچهٔ توکارف TT-33", "TT-33", "تپانچه", "1933", "TT pistol", 400)
NAMBU = L("تپانچهٔ نامبو تیپ ۱۴", "Nambu Type 14", "تپانچه", "1927", "Nambu pistol", 400)
VIS = L("تپانچهٔ ویس wz. 35", "Vis wz. 35", "تپانچه", "1935", "FB Vis", 400)
LAHTI = L("تپانچهٔ لاهتی L-35", "Lahti L-35", "تپانچه", "1935", "Lahti L-35", 400)
BERETTA34 = L("تپانچهٔ برتا M1934", "Beretta M1934", "تپانچه", "1934", "Beretta M1934", 400)
MAB1935 = L("تپانچهٔ MAS مدل ۱۹۳۵", "MAS 1935A", "تپانچه", "1935", "Pistolet automatique modèle 1935A", 400)
VZ27 = L("تپانچهٔ CZ vz. 27", "CZ vz. 27", "تپانچه", "1927", "CZ vz. 27", 400)
FROMMER = L("تپانچهٔ فرومر استاپ", "Frommer Stop", "تپانچه", "1912", "Frommer Stop", 400)
# mortars
BRANDT = L("خمپاره‌انداز ۸۱ میلی‌متری برانت", "Brandt Mle 27/31", "خمپاره‌انداز", "1927", "Brandt Mle 27/31", 1500)
STOKES = L("خمپاره‌انداز استوکس", "Stokes mortar", "خمپاره‌انداز", "1915", "Stokes mortar", 1500)
ML3IN = L("خمپاره‌انداز ۳ اینچی", "Ordnance ML 3-inch mortar", "خمپاره‌انداز", "1933", "Ordnance ML 3-inch mortar", 1500)
GRW34 = L("خمپاره‌انداز ۸ سانتی GrW 34", "8 cm Granatwerfer 34", "خمپاره‌انداز", "1934", "8 cm Granatwerfer 34", 1500)
BM37 = L("خمپاره‌انداز ۸۲ میلی‌متری BM-37", "82-BM-37", "خمپاره‌انداز", "1937", "82-BM-37", 1500)
M1_81 = L("خمپاره‌انداز ۸۱ میلی‌متری M1", "M1 mortar", "خمپاره‌انداز", "1935", "M1 mortar", 1500)
TYPE97M = L("خمپاره‌انداز ۸۱ میلی‌متری تیپ ۹۷", "Type 97 81 mm infantry mortar", "خمپاره‌انداز", "1937", "Type 97 81 mm infantry mortar", 1500)
MORTAIO81 = L("خمپاره‌انداز ۸۱ میلی‌متری مدل ۳۵", "Mortaio da 81/14 Modello 35", "خمپاره‌انداز", "1935", "Mortaio da 81/14 Modello 35", 1500)
WZ31 = L("خمپاره‌انداز ۸۱ میلی‌متری wz. 31", "81 mm moździerz wz. 31", "خمپاره‌انداز", "1931", "Brandt Mle 27/31", 1500)
# anti-tank guns
PAK36 = L("توپ ضدتانک ۳٫۷ سانتی Pak 36", "3.7 cm Pak 36", "توپ ضدتانک", "1936", "3.7 cm Pak 36", 3000)
BOFORS37 = L("توپ ضدتانک بوفورس ۳۷ میلی‌متری", "Bofors 37 mm", "توپ ضدتانک", "1934", "Bofors 37 mm", 3000)
SKODA47 = L("توپ ضدتانک اشکودا ۴۷ میلی‌متری", "4.7 cm KPÚV vz. 38", "توپ ضدتانک", "1936", "4.7 cm KPÚV vz. 38", 3000)
HOTCHKISS25 = L("توپ ضدتانک هاچکیس ۲۵ میلی‌متری", "25 mm Hotchkiss", "توپ ضدتانک", "1934", "25 mm Hotchkiss anti-tank gun", 3000)
APX47 = L("توپ ضدتانک ۴۷ میلی‌متری APX", "47 mm APX anti-tank gun", "توپ ضدتانک", "1937", "47 mm APX anti-tank gun", 3000)
K53 = L("توپ ضدتانک ۴۵ میلی‌متری 53-K", "45 mm anti-tank gun M1937 (53-K)", "توپ ضدتانک", "1937", "45 mm anti-tank gun M1937 (53-K)", 3000)
K19 = L("توپ ضدتانک ۴۵ میلی‌متری 19-K", "45 mm anti-tank gun M1932 (19-K)", "توپ ضدتانک", "1932", "45 mm anti-tank gun M1932 (19-K)", 3000)
BOHLER = L("توپ ضدتانک بوهلر ۴۷ میلی‌متری", "Böhler 47 mm", "توپ ضدتانک", "1935", "Cannone da 47/32", 3000)
TYPE94AT = L("توپ ضدتانک ۳۷ میلی‌متری تیپ ۹۴", "Type 94 37 mm anti-tank gun", "توپ ضدتانک", "1934", "Type 94 37 mm anti-tank gun", 3000)
QF2PDR = L("توپ ضدتانک ۲ پوندی", "Ordnance QF 2-pounder", "توپ ضدتانک", "1936", "Ordnance QF 2-pounder", 3000)
M3_37 = L("توپ ضدتانک ۳۷ میلی‌متری M3", "37 mm gun M3", "توپ ضدتانک", "1938", "37 mm gun M3", 3000)
BOYS = L("تفنگ ضدتانک بویز", "Boys anti-tank rifle", "تفنگ ضدتانک", "1937", "Boys anti-tank rifle", 500)
WZ35 = L("تفنگ ضدتانک wz. 35", "Karabin przeciwpancerny wz. 35", "تفنگ ضدتانک", "1935", "Wz. 35 anti-tank rifle", 500)
# air defence
BOFORS40 = L("پدافند بوفورس ۴۰ میلی‌متری", "Bofors 40 mm", "توپ پدافند هوایی", "1934", "Bofors 40 mm L/60 gun", 3500)
FLAK30 = L("پدافند ۲ سانتی FlaK 30", "2 cm FlaK 30", "توپ پدافند هوایی", "1934", "2 cm FlaK 30/38/Flakvierling", 3500)
FLAK18 = L("پدافند سنگین ۸٫۸ سانتی FlaK 18", "8.8 cm FlaK 18", "توپ پدافند هوایی سنگین", "1933", "8.8 cm Flak 18/36/37/41", 5000)
OERLIKON = L("پدافند اورلیکن ۲۰ میلی‌متری", "Oerlikon 20 mm", "توپ پدافند هوایی", "1934", "Oerlikon 20 mm cannon", 3500)
QF37 = L("پدافند سنگین ۳٫۷ اینچی", "QF 3.7-inch AA gun", "توپ پدافند هوایی سنگین", "1937", "QF 3.7-inch AA gun", 5000)
K61 = L("پدافند ۳۷ میلی‌متری 61-K", "37 mm automatic air defense gun M1939 (61-K)", "توپ پدافند هوایی", "1939", "37 mm automatic air defense gun M1939 (61-K)", 3500)
K3_76 = L("پدافند سنگین ۷۶ میلی‌متری 3-K", "76 mm air defense gun M1931", "توپ پدافند هوایی سنگین", "1931", "76 mm air defense gun M1931", 5000)
TYPE88AA = L("پدافند سنگین ۷۵ میلی‌متری تیپ ۸۸", "Type 88 75 mm AA gun", "توپ پدافند هوایی سنگین", "1928", "Type 88 75 mm AA gun", 5000)
BREDA20 = L("پدافند بردا ۲۰ میلی‌متری", "Breda 20/65 Mod. 35", "توپ پدافند هوایی", "1935", "Breda 20/65 mod.35", 3500)
M1_3IN = L("پدافند سنگین ۳ اینچی M3", "3-inch M1918 AA gun", "توپ پدافند هوایی سنگین", "1928", "3-inch gun M1918", 5000)
CANON75AA = L("پدافند سنگین ۷۵ میلی‌متری شنایدر", "Canon de 75 CA modèle 1932", "توپ پدافند هوایی سنگین", "1932", "Canon de 75 CA modèle 1940 Schneider", 5000)
# artillery
SKODA75 = L("توپ کوهستانی اشکودا ۷۵ میلی‌متری", "Škoda 75 mm Model 1928", "توپخانهٔ کوهستانی", "1928", "Škoda 75 mm Model 1928", 4000)
SKODA75_36 = L("توپ کوهستانی اشکودا ۷۵ مدل ۱۹۳۶", "Škoda 105 mm Model 1939", "توپخانهٔ کوهستانی", "1936", "Škoda 105 mm Model 1939", 4000)
BOFORS75 = L("توپ کوهستانی بوفورس ۷۵ میلی‌متری", "Bofors 75 mm Model 1934", "توپخانهٔ کوهستانی", "1934", "Bofors 75 mm Model 1934", 4000)
M1897 = L("توپ ۷۵ میلی‌متری مدل ۱۸۹۷", "Canon de 75 modèle 1897", "توپخانهٔ صحرایی", "1897", "Canon de 75 modèle 1897", 4000)
SCHNEIDER105 = L("توپ ۱۰۵ میلی‌متری شنایدر", "Canon de 105 mle 1913 Schneider", "توپخانهٔ صحرایی", "1913", "Canon de 105 mle 1913 Schneider", 4000)
SCHNEIDER155 = L("هویتزر ۱۵۵ میلی‌متری شنایدر", "Canon de 155 C modèle 1917 Schneider", "هویتزر", "1917", "Canon de 155 C modèle 1917 Schneider", 5000)
QF18 = L("توپ ۱۸ پوندی", "Ordnance QF 18-pounder", "توپخانهٔ صحرایی", "1904", "Ordnance QF 18-pounder", 4000)
QF45 = L("هویتزر ۴٫۵ اینچی", "QF 4.5-inch howitzer", "هویتزر", "1908", "QF 4.5-inch howitzer", 4000)
QF25 = L("توپ ۲۵ پوندی", "Ordnance QF 25-pounder", "توپخانهٔ صحرایی", "1938", "Ordnance QF 25-pounder", 4500)
BL60 = L("توپ سنگین ۶۰ پوندی", "BL 60-pounder gun", "توپخانهٔ سنگین", "1905", "BL 60-pounder gun", 5000)
KRUPP75 = L("توپ کوهستانی کروپ ۷۵ میلی‌متری", "Krupp 7.5 cm mountain gun", "توپخانهٔ کوهستانی", "1904", "7.5 cm Gebirgsgeschütz 36", 4000)
SKODA100 = L("هویتزر اشکودا ۱۰۰ میلی‌متری", "10 cm M. 14 Feldhaubitze", "هویتزر", "1919", "10 cm M. 14 Feldhaubitze", 4500)
SKODA105 = L("توپ اشکودا ۱۰۵ میلی‌متری vz. 35", "10 cm hruby kanon vz. 35", "توپخانهٔ صحرایی", "1935", "10.5 cm hrubý kanón vz. 35", 4500)
M1902 = L("توپ ۷۶ میلی‌متری M1902/30", "76 mm divisional gun M1902/30", "توپخانهٔ صحرایی", "1930", "76 mm divisional gun M1902/30", 4000)
F22 = L("توپ ۷۶ میلی‌متری F-22", "76 mm divisional gun M1936 (F-22)", "توپخانهٔ صحرایی", "1936", "76 mm divisional gun M1936 (F-22)", 4000)
M1910_30 = L("هویتزر ۱۲۲ میلی‌متری M1910/30", "122 mm howitzer M1910/30", "هویتزر", "1930", "122 mm howitzer M1910/30", 4500)
ML20 = L("توپ-هویتزر ۱۵۲ میلی‌متری ML-20", "152 mm howitzer-gun M1937 (ML-20)", "هویتزر", "1937", "152 mm howitzer-gun M1937 (ML-20)", 5000)
TYPE38_75 = L("توپ صحرایی تیپ ۳۸", "Type 38 75 mm field gun", "توپخانهٔ صحرایی", "1905", "Type 38 75 mm field gun", 4000)
TYPE41_75 = L("توپ کوهستانی تیپ ۴۱", "Type 41 75 mm mountain gun", "توپخانهٔ کوهستانی", "1908", "Type 41 75 mm mountain gun", 4000)
TYPE91_105 = L("هویتزر ۱۰ سانتی تیپ ۹۱", "Type 91 10 cm howitzer", "هویتزر", "1931", "Type 91 10 cm howitzer", 4500)
TYPE96_150 = L("هویتزر ۱۵ سانتی تیپ ۹۶", "Type 96 15 cm howitzer", "هویتزر", "1936", "Type 96 15 cm howitzer", 5000)
M1897US = L("توپ ۷۵ میلی‌متری M1897", "75 mm gun M1897", "توپخانهٔ صحرایی", "1917", "75 mm field gun M1897 on M2 carriage", 4000)
M1918_155 = L("هویتزر ۱۵۵ میلی‌متری M1918", "155 mm howitzer M1918", "هویتزر", "1918", "155 mm howitzer M1918", 5000)
M116 = L("هویتزر بسته‌ای ۷۵ میلی‌متری M1", "M116 pack howitzer", "هویتزر", "1927", "M116 howitzer", 4000)
LEFH18 = L("هویتزر سبک ۱۰٫۵ سانتی leFH 18", "10.5 cm leFH 18", "هویتزر", "1935", "10.5 cm leFH 18", 4500)
SFH18 = L("هویتزر سنگین ۱۵ سانتی sFH 18", "15 cm sFH 18", "هویتزر", "1934", "15 cm sFH 18", 5000)
IG18 = L("توپ پیاده‌نظام ۷٫۵ سانتی leIG 18", "7.5 cm leichtes Infanteriegeschütz 18", "توپخانهٔ پیاده‌نظام", "1932", "7.5 cm leichtes Infanteriegeschütz 18", 4000)
OBICE75 = L("هویتزر ۷۵/۱۸ مدل ۳۴", "Obice da 75/18 modello 34", "هویتزر", "1934", "Obice da 75/18 modello 34", 4000)
CANNONE75 = L("توپ ۷۵/۲۷ مدل ۱۱", "Cannone da 75/27 modello 11", "توپخانهٔ صحرایی", "1912", "Cannone da 75/27 modello 11", 4000)
OBICE149 = L("هویتزر ۱۴۹/۱۳", "15 cm schwere Feldhaubitze M 14", "هویتزر", "1914", "15 cm schwere Feldhaubitze M 14", 5000)
SCHNEIDER75_PL = L("توپ ۷۵ میلی‌متری wz. 02/26", "Armata 75 mm wz.02/26", "توپخانهٔ صحرایی", "1926", "Armata 75 mm wz.02/26", 4000)
WZ14_19 = L("هویتزر ۱۰۰ میلی‌متری wz. 14/19", "100 mm howitzer wz. 14/19", "هویتزر", "1919", "10 cm M. 14 Feldhaubitze", 4500)
# armour
V6T = L("تانک سبک ویکرز ۶ تنی", "Vickers 6-Ton", "تانک سبک", "1928", "Vickers 6-ton", 4500)
CL = L("تانکت کاردن-لوید", "Carden-Loyd tankette", "تانکت", "1927", "Carden Loyd tankette", 4500)
RFT = L("تانک سبک رنو FT", "Renault FT", "تانک سبک", "1917", "Renault FT", 4500)
R35 = L("تانک پیاده‌نظام رنو R35", "Renault R35", "تانک پیاده‌نظام", "1936", "Renault R35", 6000)
H35 = L("تانک سبک هاچکیس H35", "Hotchkiss H35", "تانک سبک", "1936", "Hotchkiss H35", 4500)
FT17_CHAR = L("تانکت رنو UE", "Renault UE", "تانکت", "1932", "Renault UE Chenillette", 4500)
AMR35 = L("تانک سبک شناسایی AMR 35", "AMR 35", "تانک سبک", "1936", "AMR 35", 4500)
CV33 = L("تانکت CV-33", "CV-33", "تانکت", "1933", "L3/33", 4500)
CV35 = L("تانکت CV-35", "CV-35", "تانکت", "1935", "L3/35", 4500)
PZ1B = L("پانزر ۱ (نسخهٔ B)", "Panzer I Ausf. B", "تانک سبک", "1935", "Panzer I", 4500)
PZ2 = L("پانزر ۲", "Panzer II", "تانک سبک", "1936", "Panzer II", 4500)
PZ3 = L("پانزر ۳", "Panzer III", "تانک متوسط", "1937", "Panzer III", 7000)
PZ4 = L("پانزر ۴", "Panzer IV", "تانک متوسط", "1937", "Panzer IV", 7000)
LT35 = L("تانک سبک LT vz. 35", "LT vz. 35", "تانک سبک", "1936", "LT vz. 35", 4500)
LT38 = L("تانک سبک LT vz. 38", "LT vz. 38", "تانک سبک", "1938", "Panzer 38(t)", 4500)
AH_IV = L("تانکت AH-IV", "AH-IV", "تانکت", "1936", "AH-IV", 4500)
LTL = L("تانک سبک LT-40", "ČKD LTL", "تانک سبک", "1938", "LT-40 (tank)", 4500)
L60 = L("تانک سبک لندزورک L-60", "Landsverk L-60", "تانک سبک", "1934", "Landsverk L-60", 4500)
T26 = L("تانک سبک T-26", "T-26", "تانک سبک", "1931", "T-26", 4500)
BT7 = L("تانک سریع BT-7", "BT-7", "تانک سریع", "1935", "BT-7", 6000)
T37 = L("تانک آبی-خاکی T-37A", "T-37A", "تانک سبک", "1933", "T-37A", 4500)
T38 = L("تانک آبی-خاکی T-38", "T-38", "تانک سبک", "1936", "T-38 tank", 4500)
VMED = L("تانک متوسط ویکرز Mk II", "Vickers Medium Mark II", "تانک متوسط", "1925", "Vickers Medium Mark II", 7000)
LT6 = L("تانک سبک Mk VI", "Light Tank Mk VI", "تانک سبک", "1936", "Light Tank Mk VI", 4500)
VAMPHIB = L("تانک آبی-خاکی ویکرز", "Vickers-Carden-Loyd light amphibious tank", "تانک سبک", "1931", "Vickers-Carden-Loyd light amphibious tank", 4500)
MATILDA1 = L("تانک پیاده‌نظام ماتیلدا ۱", "Matilda I", "تانک پیاده‌نظام", "1938", "Matilda I (tank)", 6000)
A9 = L("تانک کروزر A9", "Cruiser Mk I (A9)", "تانک سریع", "1938", "Cruiser Mk I", 6000)
A11 = L("تانکت یونیورسال کریر", "Universal Carrier", "تانکت", "1934", "Universal Carrier", 4500)
M2LT = L("تانک سبک M2", "M2 light tank", "تانک سبک", "1935", "M2 light tank", 4500)
M1CC = L("خودروی رزمی M1", "M1 Combat Car", "تانک سبک", "1937", "M1 Combat Car", 4500)
M2MED = L("تانک متوسط M2", "M2 medium tank", "تانک متوسط", "1939", "M2 medium tank", 7000)
MH_CTL = L("تانک سبک مارمون-هرینگتون", "Marmon-Herrington CTLS", "تانک سبک", "1935", "Marmon-Herrington CTLS", 4500)
TYPE95 = L("تانک سبک تیپ ۹۵ ها-گو", "Type 95 Ha-Go", "تانک سبک", "1935", "Type 95 Ha-Go", 4500)
TYPE97 = L("تانک متوسط تیپ ۹۷ چی-ها", "Type 97 Chi-Ha", "تانک متوسط", "1938", "Type 97 Chi-Ha", 7000)
TYPE97TE = L("تانکت تیپ ۹۷ ته-که", "Type 97 Te-Ke", "تانکت", "1937", "Type 97 Te-Ke", 4500)
TYPE95HEAVY = L("تانک سنگین تیپ ۹۵", "Type 95 heavy tank", "تانک سنگین", "1934", "Type 95 heavy tank", 9000)
B1BIS = L("تانک سنگین شار B1 bis", "Char B1 bis", "تانک سنگین", "1937", "Char B1", 9000)
S35 = L("تانک متوسط سوموآ S35", "SOMUA S35", "تانک متوسط", "1936", "SOMUA S35", 7000)
D2 = L("تانک متوسط شار D2", "Char D2", "تانک متوسط", "1936", "Char D2", 7000)
FCM36 = L("تانک پیاده‌نظام FCM 36", "FCM 36", "تانک پیاده‌نظام", "1936", "FCM 36", 6000)
M11_39 = L("تانک متوسط M11/39", "M11/39", "تانک متوسط", "1939", "M11/39", 7000)
L6 = L("تانک سبک L6/40", "L6/40", "تانک سبک", "1939", "L6/40", 4500)
TK7 = L("تانک سبک 7TP", "7TP", "تانک سبک", "1935", "7TP", 4500)
TKS = L("تانکت TKS", "TKS", "تانکت", "1934", "TKS", 4500)
TOLDI = L("تانک سبک تولدی", "38M Toldi", "تانک سبک", "1938", "Toldi (tank)", 4500)
STRV38 = L("تانک سبک Strv m/38", "Strv m/38", "تانک سبک", "1938", "Landsverk L-60", 4500)
# armoured cars
ROLLS = L("خودروی زرهی رولزرویس", "Rolls-Royce Armoured Car", "خودروی زرهی", "1920", "Rolls-Royce Armoured Car", 3500)
CROSSLEY = L("خودروی زرهی کراسلی", "Vickers Crossley armoured car", "خودروی زرهی", "1923", "Vickers Crossley armoured car", 3500)
L180 = L("خودروی زرهی لندزورک L180", "Landsverk L180", "خودروی زرهی", "1933", "Landsverk L180", 3500)
BA10 = L("خودروی زرهی BA-10", "BA-10", "خودروی زرهی", "1938", "BA-10", 3500)
BA20 = L("خودروی زرهی BA-20", "BA-20", "خودروی زرهی", "1936", "BA-20", 3500)
SDKFZ221 = L("خودروی زرهی Sd.Kfz. 221", "Sd.Kfz. 221", "خودروی زرهی", "1935", "Leichter Panzerspähwagen", 3500)
SDKFZ231 = L("خودروی زرهی سنگین Sd.Kfz. 231", "Sd.Kfz. 231 (8-Rad)", "خودروی زرهی", "1937", "Schwerer Panzerspähwagen", 3500)
PANHARD = L("خودروی زرهی پانهارد ۱۷۸", "Panhard 178", "خودروی زرهی", "1937", "Panhard 178", 3500)
MARMON = L("خودروی زرهی مارمون-هرینگتون", "Marmon-Herrington Armoured Car", "خودروی زرهی", "1938", "Marmon-Herrington Armoured Car", 3500)
LANCIA = L("خودروی زرهی لانچا 1ZM", "Lancia 1ZM", "خودروی زرهی", "1915", "Lancia 1ZM", 3500)
OA_VZ30 = L("خودروی زرهی OA vz. 30", "OA vz. 30", "خودروی زرهی", "1930", "OA vz. 30", 3500)
WZ34 = L("خودروی زرهی wz. 34", "Samochód pancerny wz. 34", "خودروی زرهی", "1934", "Samochód pancerny wz. 34", 3500)
M1AC = L("خودروی زرهی M1", "M1 Armored Car", "خودروی زرهی", "1931", "M1 armored car", 3500)
TYPE93AC = L("خودروی زرهی تیپ ۹۳", "Type 93 armoured car", "خودروی زرهی", "1933", "Type 93 armoured car", 3500)
FORD_AC = L("خودروی زرهی فورد", "Ford armoured car", "خودروی زرهی", "1930", "Ford Model A", 3500)
TRUCK_FORD = L("کامیون ترابری فورد", "Ford Model BB truck", "کامیون ترابری", "1932", "Ford Model AA", 1500)
TRUCK_OPEL = L("کامیون اوپل بلیتز", "Opel Blitz", "کامیون ترابری", "1930", "Opel Blitz", 1500)
TRUCK_GAZ = L("کامیون GAZ-AA", "GAZ-AA", "کامیون ترابری", "1932", "GAZ-AA", 1500)
TRUCK_ZIS = L("کامیون ZiS-5", "ZiS-5", "کامیون ترابری", "1934", "ZIS-5 (truck)", 1500)
TRUCK_TATRA = L("کامیون تاترا T82", "Tatra T82", "کامیون ترابری", "1935", "Tatra 82", 1500)
TRUCK_FIAT = L("کامیون فیات ۶۳۴", "Fiat 634", "کامیون ترابری", "1931", "Fiat 634", 1500)
TRUCK_BEDFORD = L("کامیون بدفورد", "Bedford WL", "کامیون ترابری", "1931", "Bedford M series", 1500)
TRUCK_ISUZU = L("کامیون ایسوزو تیپ ۹۴", "Isuzu Type 94", "کامیون ترابری", "1934", "List of Japanese military equipment of World War II", 1500)
TRUCK_RENAULT = L("کامیون رنو AGR", "Renault AGR", "کامیون ترابری", "1934", "Renault", 1500)
TRUCK_GMC = L("کامیون GMC", "GMC T-series", "کامیون ترابری", "1935", "GMC (automobile)", 1500)

# aircraft
FURY = A("هاوکر فیوری", "Hawker Fury", "جنگندهٔ دوباله", "1931", "Hawker Fury", 11000)
GLADIATOR = A("گلاستر گلادیاتور", "Gloster Gladiator", "جنگندهٔ دوباله", "1937", "Gloster Gladiator", 11000)
GAUNTLET = A("گلاستر گانتلت", "Gloster Gauntlet", "جنگندهٔ دوباله", "1935", "Gloster Gauntlet", 11000)
CR32 = A("فیات CR.32", "Fiat CR.32", "جنگندهٔ دوباله", "1933", "Fiat CR.32", 11000)
CR42 = A("فیات CR.42", "Fiat CR.42", "جنگندهٔ دوباله", "1939", "Fiat CR.42 Falco", 11000)
HAWK2 = A("کرتیس هاوک ۲", "Curtiss Hawk II", "جنگندهٔ دوباله", "1932", "Curtiss F11C Goshawk", 11000)
HAWK3 = A("کرتیس هاوک ۳", "Curtiss Hawk III", "جنگندهٔ دوباله", "1935", "Curtiss BF2C Goshawk", 11000)
HAWK75 = A("کرتیس هاوک ۷۵", "Curtiss Hawk 75", "جنگندهٔ تک‌باله", "1937", "Curtiss P-36 Hawk", 11000)
P26 = A("بوئینگ P-26 پیشوتر", "Boeing P-26 Peashooter", "جنگندهٔ تک‌باله", "1934", "Boeing P-26 Peashooter", 11000)
D510 = A("دووتین D.510", "Dewoitine D.510", "جنگندهٔ تک‌باله", "1935", "Dewoitine D.500", 11000)
D520 = A("دووتین D.520", "Dewoitine D.520", "جنگندهٔ تک‌باله", "1939", "Dewoitine D.520", 11000)
PZL11 = A("PZL P.11", "PZL P.11", "جنگندهٔ تک‌باله", "1934", "PZL P.11", 11000)
PZL24 = A("PZL P.24", "PZL P.24", "جنگندهٔ تک‌باله", "1936", "PZL P.24", 11000)
B534 = A("آویا B-534", "Avia B-534", "جنگندهٔ دوباله", "1935", "Avia B-534", 11000)
BH33 = A("آویا BH-33", "Avia BH-33", "جنگندهٔ دوباله", "1927", "Avia BH-33", 11000)
I15 = A("پولیکارپوف I-15", "Polikarpov I-15", "جنگندهٔ دوباله", "1934", "Polikarpov I-15", 11000)
I153 = A("پولیکارپوف I-153", "Polikarpov I-153", "جنگندهٔ دوباله", "1939", "Polikarpov I-153", 11000)
I16 = A("پولیکارپوف I-16", "Polikarpov I-16", "جنگندهٔ تک‌باله", "1934", "Polikarpov I-16", 11000)
D21 = A("فوکر D.XXI", "Fokker D.XXI", "جنگندهٔ تک‌باله", "1938", "Fokker D.XXI", 11000)
G1 = A("فوکر G.I", "Fokker G.I", "جنگندهٔ سنگین", "1938", "Fokker G.I", 11000)
HE51 = A("هاینکل He 51", "Heinkel He 51", "جنگندهٔ دوباله", "1935", "Heinkel He 51", 11000)
AR68 = A("آرادو Ar 68", "Arado Ar 68", "جنگندهٔ دوباله", "1936", "Arado Ar 68", 11000)
BF109 = A("مسرشمیت Bf 109", "Messerschmitt Bf 109", "جنگندهٔ تک‌باله", "1937", "Messerschmitt Bf 109", 11000)
BF110 = A("مسرشمیت Bf 110", "Messerschmitt Bf 110", "جنگندهٔ سنگین", "1939", "Messerschmitt Bf 110", 11000)
HURRICANE = A("هاوکر هاریکین", "Hawker Hurricane", "جنگندهٔ تک‌باله", "1937", "Hawker Hurricane", 11000)
P35 = A("سورسکی P-35", "Seversky P-35", "جنگندهٔ تک‌باله", "1937", "Seversky P-35", 11000)
F3F = A("گرومن F3F", "Grumman F3F", "جنگندهٔ ناو هواپیمابر", "1936", "Grumman F3F", 11000)
A5M = A("میتسوبیشی A5M", "Mitsubishi A5M", "جنگندهٔ ناو هواپیمابر", "1936", "Mitsubishi A5M", 11000)
KI10 = A("کاواساکی Ki-10", "Kawasaki Ki-10", "جنگندهٔ دوباله", "1935", "Kawasaki Ki-10", 11000)
KI27 = A("ناکاجیما Ki-27", "Nakajima Ki-27", "جنگندهٔ تک‌باله", "1937", "Nakajima Ki-27", 11000)
MS406 = A("مورن-سولنیه MS.406", "Morane-Saulnier M.S.406", "جنگندهٔ تک‌باله", "1938", "Morane-Saulnier M.S.406", 11000)
BULLDOG = A("بریستول بولداگ", "Bristol Bulldog", "جنگندهٔ دوباله", "1929", "Bristol Bulldog", 11000)
G50 = A("فیات G.50", "Fiat G.50", "جنگندهٔ تک‌باله", "1938", "Fiat G.50", 11000)
C200 = A("ماکی C.200", "Macchi C.200", "جنگندهٔ تک‌باله", "1939", "Macchi C.200 Saetta", 11000)
NID62 = A("نیوپورت-دلاژ NiD 62", "Nieuport-Delage NiD 62", "جنگندهٔ دوباله", "1928", "Nieuport-Delage NiD 62", 11000)
IAR80 = A("IAR 80", "IAR 80", "جنگندهٔ تک‌باله", "1939", "IAR 80", 11000)
POTEZ63 = A("پوتز ۶۳", "Potez 63", "جنگندهٔ سنگین", "1938", "Potez 630", 11000)
DEMON = A("هاوکر دیمن", "Hawker Demon", "جنگندهٔ دوباله", "1933", "Hawker Demon", 11000)
NIMROD = A("هاوکر نیمرود", "Hawker Nimrod", "جنگندهٔ ناو هواپیمابر", "1932", "Hawker Nimrod", 11000)
FOKKER_D16 = A("فوکر D.XVI", "Fokker D.XVI", "جنگندهٔ دوباله", "1930", "Fokker D.XVI", 11000)
FOKKERCV = A("فوکر C.V", "Fokker C.V", "شناسایی و بمب‌افکن سبک", "1924", "Fokker C.V", 14000)
FOKKER_T5 = A("فوکر T.V", "Fokker T.V", "بمب‌افکن", "1938", "Fokker T.V", 14000)
P25 = A("پوتز ۲۵", "Potez 25", "شناسایی و بمب‌افکن سبک", "1925", "Potez 25", 14000)
BR19 = A("برگه ۱۹", "Breguet 19", "شناسایی و بمب‌افکن سبک", "1924", "Breguet 19", 14000)
B10 = A("مارتین B-10", "Martin B-10", "بمب‌افکن", "1934", "Martin B-10", 14000)
SM79 = A("ساووئیا-مارکتی SM.79", "Savoia-Marchetti SM.79", "بمب‌افکن", "1936", "Savoia-Marchetti SM.79 Sparviero", 14000)
SM81 = A("ساووئیا-مارکتی SM.81", "Savoia-Marchetti SM.81", "بمب‌افکن", "1935", "Savoia-Marchetti SM.81", 14000)
BR20 = A("فیات BR.20", "Fiat BR.20", "بمب‌افکن", "1936", "Fiat BR.20 Cicogna", 14000)
BLENHEIM = A("بریستول بلنهایم", "Bristol Blenheim", "بمب‌افکن", "1937", "Bristol Blenheim", 14000)
HE111 = A("هاینکل He 111", "Heinkel He 111", "بمب‌افکن", "1936", "Heinkel He 111", 14000)
DO17 = A("دورنیه Do 17", "Dornier Do 17", "بمب‌افکن", "1937", "Dornier Do 17", 14000)
SB = A("توپولف SB", "Tupolev SB", "بمب‌افکن", "1936", "Tupolev SB", 14000)
DB3 = A("ایلیوشین DB-3", "Ilyushin DB-3", "بمب‌افکن", "1936", "Ilyushin DB-3", 14000)
TB3 = A("توپولف TB-3", "Tupolev TB-3", "بمب‌افکن سنگین", "1932", "Tupolev TB-3", 20000)
G3M = A("میتسوبیشی G3M", "Mitsubishi G3M", "بمب‌افکن", "1935", "Mitsubishi G3M", 14000)
KI21 = A("میتسوبیشی Ki-21", "Mitsubishi Ki-21", "بمب‌افکن", "1938", "Mitsubishi Ki-21", 14000)
KI30 = A("میتسوبیشی Ki-30", "Mitsubishi Ki-30", "بمب‌افکن سبک", "1938", "Mitsubishi Ki-30", 14000)
B5N = A("ناکاجیما B5N", "Nakajima B5N", "بمب‌افکن اژدرافکن ناو هواپیمابر", "1937", "Nakajima B5N", 14000)
D1A = A("آیچی D1A", "Aichi D1A", "بمب‌افکن شیرجه‌ای ناو هواپیمابر", "1936", "Aichi D1A", 14000)
BATTLE = A("فیری بتل", "Fairey Battle", "بمب‌افکن", "1937", "Fairey Battle", 14000)
HART = A("هاوکر هارت", "Hawker Hart", "بمب‌افکن سبک", "1930", "Hawker Hart", 14000)
AUDAX = A("هاوکر آداکس", "Hawker Audax", "بمب‌افکن سبک", "1931", "Hawker Audax", 14000)
HIND = A("هاوکر هایند", "Hawker Hind", "بمب‌افکن سبک", "1935", "Hawker Hind", 14000)
WAPITI = A("وستلند واپیتی", "Westland Wapiti", "شناسایی و بمب‌افکن", "1927", "Westland Wapiti", 14000)
VINCENT = A("ویکرز وینسنت", "Vickers Vincent", "بمب‌افکن", "1934", "Vickers Vildebeest", 14000)
WELLINGTON = A("ویکرز ولینگتون", "Vickers Wellington", "بمب‌افکن", "1938", "Vickers Wellington", 14000)
WHITLEY = A("آرمسترانگ ویتورث ویتلی", "Armstrong Whitworth Whitley", "بمب‌افکن سنگین", "1937", "Armstrong Whitworth Whitley", 20000)
ANSON = A("آورو انسن", "Avro Anson", "شناسایی", "1936", "Avro Anson", 8000)
SWORDFISH = A("فیری سوردفیش", "Fairey Swordfish", "بمب‌افکن اژدرافکن", "1936", "Fairey Swordfish", 14000)
LYSANDER = A("وستلند لایسندر", "Westland Lysander", "شناسایی", "1938", "Westland Lysander", 8000)
O2U = A("ووت کورسیر O2U", "Vought O2U Corsair", "شناسایی", "1927", "Vought O2U Corsair", 8000)
V92 = A("ووت V-92 کورسیر", "Vought V-92 Corsair", "شناسایی", "1933", "Vought O3U Corsair", 8000)
GAMMA = A("نورث‌راپ گاما 2E", "Northrop Gamma 2E", "بمب‌افکن", "1934", "Northrop Gamma", 14000)
A17 = A("نورث‌راپ A-17", "Northrop A-17", "بمب‌افکن سبک", "1935", "Northrop A-17", 14000)
B18 = A("داگلاس B-18", "Douglas B-18 Bolo", "بمب‌افکن", "1937", "Douglas B-18 Bolo", 14000)
B17 = A("بوئینگ B-17", "Boeing B-17 Flying Fortress", "بمب‌افکن سنگین چهارموتوره", "1938", "Boeing B-17 Flying Fortress", 20000)
TBD = A("داگلاس TBD دواستیتور", "Douglas TBD Devastator", "بمب‌افکن اژدرافکن ناو هواپیمابر", "1937", "Douglas TBD Devastator", 14000)
SB2U = A("ووت SB2U ویندیکیتور", "Vought SB2U Vindicator", "بمب‌افکن شیرجه‌ای ناو هواپیمابر", "1937", "Vought SB2U Vindicator", 14000)
AVRO626 = A("آورو ۶۲۶", "Avro 626", "آموزشی", "1930", "Avro Tutor", 6000)
TIGERMOTH = A("دهاویلند تایگر ماث", "de Havilland Tiger Moth", "آموزشی", "1932", "de Havilland Tiger Moth", 6000)
STEARMAN = A("استیرمن کایدت", "Stearman Kaydet", "آموزشی", "1934", "Boeing-Stearman Model 75", 6000)
BU131 = A("بوکر یونگمان Bü 131", "Bücker Bü 131", "آموزشی", "1935", "Bücker Bü 131 Jungmann", 6000)
W34 = A("یونکرس W 34", "Junkers W 34", "ترابری", "1926", "Junkers W 34", 8000)
JU52 = A("یونکرس Ju 52", "Junkers Ju 52", "ترابری و بمب‌افکن", "1932", "Junkers Ju 52", 14000)
JU86 = A("یونکرس Ju 86", "Junkers Ju 86", "بمب‌افکن", "1936", "Junkers Ju 86", 14000)
JU87 = A("یونکرس Ju 87 اشتوکا", "Junkers Ju 87", "بمب‌افکن شیرجه‌ای", "1937", "Junkers Ju 87", 14000)
HS123 = A("هنشل Hs 123", "Henschel Hs 123", "بمب‌افکن شیرجه‌ای", "1936", "Henschel Hs 123", 14000)
DO18 = A("دورنیه Do 18", "Dornier Do 18", "پرنده‌قایقی گشتی", "1938", "Dornier Do 18", 13000)
DO_WAL = A("دورنیه وال", "Dornier Do J Wal", "پرنده‌قایقی گشتی", "1923", "Dornier Do J", 13000)
PZL23 = A("PZL.23 کاراش", "PZL.23 Karaś", "بمب‌افکن سبک", "1936", "PZL.23 Karaś", 14000)
PZL37 = A("PZL.37 ووش", "PZL.37 Łoś", "بمب‌افکن", "1938", "PZL.37 Łoś", 14000)
RWD8 = A("RWD-8", "RWD-8", "آموزشی", "1933", "RWD-8", 6000)
LUBLIN = A("لوبلین R-XIII", "Lublin R-XIII", "شناسایی", "1932", "Lublin R-XIII", 8000)
LETOV328 = A("لتوف Š-328", "Letov Š-328", "شناسایی و بمب‌افکن", "1934", "Letov Š-328", 14000)
AERO_MB200 = A("آویا MB.200", "Avia-built Bloch MB.200", "بمب‌افکن", "1937", "Bloch MB.200", 14000)
CA133 = A("کاپرونی Ca.133", "Caproni Ca.133", "ترابری و بمب‌افکن", "1935", "Caproni Ca.133", 14000)
CA310 = A("کاپرونی Ca.310", "Caproni Ca.310", "بمب‌افکن سبک", "1937", "Caproni Ca.310", 14000)
CA101 = A("کاپرونی Ca.101", "Caproni Ca.101", "بمب‌افکن", "1928", "Caproni Ca.101", 14000)
BA65 = A("بردا Ba.65", "Breda Ba.65", "بمب‌افکن سبک", "1936", "Breda Ba.65", 14000)
RO37 = A("ایمام Ro.37", "IMAM Ro.37", "شناسایی", "1934", "IMAM Ro.37", 8000)
Z501 = A("کانت Z.501", "CANT Z.501", "پرنده‌قایقی گشتی", "1935", "CANT Z.501", 13000)
Z506 = A("کانت Z.506", "CANT Z.506", "بمب‌افکن اژدرافکن", "1937", "CANT Z.506 Airone", 14000)
PBY = A("کانسالیدیتد PBY کاتالینا", "Consolidated PBY Catalina", "پرنده‌قایقی گشتی", "1936", "Consolidated PBY Catalina", 13000)
WALRUS = A("سوپرمارین والروس", "Supermarine Walrus", "پرنده‌قایقی گشتی", "1936", "Supermarine Walrus", 13000)
SUNDERLAND = A("شورت ساندرلند", "Short Sunderland", "پرنده‌قایقی گشتی", "1938", "Short Sunderland", 13000)
R5 = A("پولیکارپوف R-5", "Polikarpov R-5", "شناسایی", "1929", "Polikarpov R-5", 8000)
PO2 = A("پولیکارپوف Po-2", "Polikarpov Po-2", "آموزشی", "1929", "Polikarpov Po-2", 6000)
MBR2 = A("بریف MBR-2", "Beriev MBR-2", "پرنده‌قایقی گشتی", "1934", "Beriev MBR-2", 13000)
TB7 = A("پتلیاکوف TB-7", "Petlyakov Pe-8", "بمب‌افکن سنگین چهارموتوره", "1939", "Petlyakov Pe-8", 20000)
LEO45 = A("لیوره و اولیویه LeO 45", "LeO 45", "بمب‌افکن", "1938", "Lioré et Olivier LeO 45", 14000)
AMIOT143 = A("آمیو ۱۴۳", "Amiot 143", "بمب‌افکن", "1935", "Amiot 143", 14000)
F222 = A("فارمن F.222", "Farman F.222", "بمب‌افکن سنگین", "1936", "Farman F.220", 20000)
MB210 = A("بلوک MB.210", "Bloch MB.210", "بمب‌افکن", "1936", "Bloch MB.210", 14000)
LATE298 = A("لاته‌کوئر ۲۹۸", "Latécoère 28", "بمب‌افکن اژدرافکن", "1938", "Latécoère 28", 14000)
IAR37 = A("IAR 37", "IAR 37", "شناسایی و بمب‌افکن سبک", "1938", "IAR 37", 14000)
IK2 = A("ایکاروس IK-2", "Ikarus IK-2", "جنگندهٔ تک‌باله", "1937", "Ikarus IK-2", 11000)
SAAB17 = A("ساب B 17", "Saab 17", "بمب‌افکن شیرجه‌ای", "1940", "Saab 17", 14000)
J8 = A("گلاستر J 8", "Gloster J 8 (Gladiator)", "جنگندهٔ دوباله", "1937", "Gloster Gladiator", 11000)

SCHWARZ = L("مسلسل شوارتزلوزه", "Schwarzlose MG M.07/12", "مسلسل متوسط", "1907", "Schwarzlose machine gun", 900)
ATLAS = A("آرمسترانگ ویتورث آتلس", "Armstrong Whitworth Atlas", "شناسایی", "1927", "Armstrong Whitworth Atlas", 8000)
HOT = L("مسلسل هاچکیس", "Hotchkiss M1914", "مسلسل متوسط", "1914", "Hotchkiss M1914 machine gun", 900)
BOEING256 = A("بوئینگ ۲۵۶", "Boeing 256", "جنگندهٔ دوباله", "1932", "Boeing F4B", 11000)
FAIREY = A("فیری IIIF", "Fairey IIIF", "شناسایی", "1929", "Fairey IIIF", 8000)
BAR = L("تفنگ خودکار براونینگ BAR", "M1918 Browning Automatic Rifle", "تفنگ خودکار", "1918", "M1918 Browning Automatic Rifle", 500)
DP27 = L("مسلسل سبک DP-27", "DP-27 (Mongolia)", "مسلسل سبک", "1936", "Degtyaryov machine gun", 900)

# ---------- per-country additions ----------
EXTRA_FORCES = {
    "DE": [K98K, MG34, MP38, LUGER, WALTHER, GRW34, PAK36, FLAK30, FLAK18, LEFH18, SFH18, IG18, PZ1B, PZ2, PZ3, PZ4,
           SDKFZ221, SDKFZ231, TRUCK_OPEL, HE51, AR68, BF109, BF110, HE111, DO17, JU87, HS123, JU86, DO18, BU131,
           N("زیردریایی تیپ VII", "Type VII submarine", "زیردریایی", "1936", "Type VII submarine", 22000),
           N("زیردریایی تیپ IIA", "Type IIA submarine", "زیردریایی", "1935", "Type II submarine", 22000),
           N("ناوشکن کلاس ۱۹۳۴", "Type 1934 destroyer", "ناوشکن", "1937", "Type 1934 destroyer", 20000),
           N("آدمیرال گراف اشپه", "Admiral Graf Spee", "رزمناو سنگین «جیبی»", "1936", "German cruiser Admiral Graf Spee", 45000),
           N("رزمناو سبک لایپزیگ", "Kreuzer Leipzig", "رزمناو سبک", "1931", "German cruiser Leipzig", 35000),
           N("ناو جنگی شارنهورست", "Scharnhorst", "ناو جنگی", "1939", "German battleship Scharnhorst", 80000),
           N("رزمناو سنگین آدمیرال هیپر", "Admiral Hipper", "رزمناو سنگین", "1939", "German cruiser Admiral Hipper", 45000)],
    "IT": [CARCANO38, BREDA30, BREDA37, BERETTA38, BERETTA34, MORTAIO81, BOHLER, BREDA20, OBICE75, CANNONE75, OBICE149,
           CV35, M11_39, L6, LANCIA, TRUCK_FIAT, CR42, G50, C200, SM79, SM81, BR20, BA65, CA133, CA310, Z501, Z506,
           N("زیردریایی کلاس آرکیمده", "Archimede-class submarine", "زیردریایی", "1934", "Italian submarine Galileo Galilei", 22000),
           N("رزمناو سبک کلاس کاندوتیری", "Condottieri-class cruiser", "رزمناو سبک", "1931", "Condottieri-class cruiser", 35000),
           N("ناوشکن کلاس مائسترال", "Maestrale-class destroyer", "ناوشکن", "1934", "Maestrale-class destroyer", 20000),
           N("ناو جنگی کلاس لیتوریو", "Littorio-class battleship", "ناو جنگی", "1940", "Littorio-class battleship", 80000)],
    "JP": [ARISAKA99, TYPE11, TYPE92MG, NAMBU, TYPE97M, TYPE94AT, TYPE88AA, TYPE38_75, TYPE41_75, TYPE91_105, TYPE96_150,
           TYPE95, TYPE97, TYPE97TE, TYPE95HEAVY, TYPE93AC, TRUCK_ISUZU, A5M, KI10, KI27, G3M, KI21, KI30, B5N, D1A,
           N("زیردریایی کلاس کایدای", "Kaidai-type submarine", "زیردریایی", "1934", "Japanese submarine I-70", 22000),
           N("ناو هواپیمابر ریوجو", "Ryūjō", "ناو هواپیمابر", "1933", "Japanese aircraft carrier Ryūjō", 90000),
           N("ناو هواپیمابر سوریو", "Sōryū", "ناو هواپیمابر", "1937", "Japanese aircraft carrier Sōryū", 90000),
           N("رزمناو کلاس موگامی", "Mogami-class cruiser", "رزمناو سنگین", "1935", "Mogami-class cruiser", 45000),
           N("ناوشکن کلاس کاگرو", "Kagerō-class destroyer", "ناوشکن", "1939", "Kagerō-class destroyer", 20000)],
    "GB": [LEE_NO4, BREN, ENFIELD2, WEBLEY, ML3IN, BOYS, QF2PDR, QF37, QF45, QF25, BL60, LT6, VAMPHIB, MATILDA1, A9, A11,
           ROLLS, CROSSLEY, TRUCK_BEDFORD, GAUNTLET, GLADIATOR, HURRICANE, DEMON, NIMROD, HIND, BATTLE, BLENHEIM,
           WELLINGTON, WHITLEY, ANSON, SWORDFISH, LYSANDER, WALRUS, SUNDERLAND, TIGERMOTH,
           N("ناوشکن کلاس ترایبال", "Tribal-class destroyer", "ناوشکن", "1938", "Tribal-class destroyer (1936)", 20000),
           N("رزمناو کلاس تاون", "Town-class cruiser", "رزمناو سبک", "1937", "Town-class cruiser (1936)", 35000),
           N("ناو هواپیمابر آرک رویال", "HMS Ark Royal", "ناو هواپیمابر", "1938", "HMS Ark Royal (91)", 90000),
           N("زیردریایی کلاس T", "T-class submarine", "زیردریایی", "1938", "British T-class submarine", 22000)],
    "US": [GARAND, M1919, THOMPSON, COLT, M1_81, M3_37, M1_3IN, M1897US, M1918_155, M116, M2LT, M1CC, M2MED, M1AC,
           TRUCK_GMC, P26, P35, HAWK75, F3F, B18, B17, A17, TBD, SB2U, PBY, STEARMAN, V92,
           N("ناو هواپیمابر یورک‌تاون", "USS Yorktown (CV-5)", "ناو هواپیمابر", "1937", "USS Yorktown (CV-5)", 90000),
           N("رزمناو کلاس بروکلین", "Brooklyn-class cruiser", "رزمناو سبک", "1937", "Brooklyn-class cruiser", 35000),
           N("رزمناو کلاس نیواورلئان", "New Orleans-class cruiser", "رزمناو سنگین", "1934", "New Orleans-class cruiser", 45000),
           N("ناوشکن کلاس ماهان", "Mahan-class destroyer", "ناوشکن", "1936", "Mahan-class destroyer", 20000),
           N("زیردریایی کلاس پورپویز", "United States Porpoise-class submarine", "زیردریایی", "1935", "United States Porpoise-class submarine", 22000),
           N("ناو جنگی کلاس نیومکزیکو", "New Mexico-class battleship", "ناو جنگی", "1918", "New Mexico-class battleship", 80000)],
    "FR": [MAS36, CHATELLERAULT, MAB1935, BRANDT, HOTCHKISS25, APX47, CANON75AA, SCHNEIDER105, SCHNEIDER155, R35, H35,
           FT17_CHAR, AMR35, B1BIS, S35, D2, FCM36, PANHARD, TRUCK_RENAULT, D510, D520, MS406, POTEZ63, NID62, AMIOT143,
           LEO45, F222, MB210, LATE298,
           N("زیردریایی سورکوف", "Surcouf", "زیردریایی", "1934", "French submarine Surcouf", 22000),
           N("ناوشکن کلاس لو فانتاسک", "Le Fantasque-class destroyer", "ناوشکن", "1935", "Le Fantasque-class destroyer", 20000),
           N("رزمناو کلاس لاگالیسونیر", "La Galissonnière-class cruiser", "رزمناو سبک", "1936", "La Galissonnière-class cruiser", 35000),
           N("رزمناو سنگین الجزیره", "Algérie", "رزمناو سنگین", "1934", "French cruiser Algérie", 45000),
           N("ناو جنگی استراسبورگ", "Strasbourg", "ناو جنگی", "1938", "French battleship Strasbourg", 80000)],
    "SU": [SVT38, DSHK, PPD, NAGANT, TT33, BM37, K19, K53, K61, K3_76, M1902, F22, M1910_30, ML20, BT7, T37, T38,
           BA10, BA20, TRUCK_GAZ, TRUCK_ZIS, I15, I153, SB, DB3, MBR2, PO2, TB7,
           N("رزمناو کلاس کیروف", "Kirov-class cruiser", "رزمناو سبک", "1938", "Kirov-class cruiser", 35000),
           N("ناوشکن کلاس گنِوْنی", "Gnevny-class destroyer", "ناوشکن", "1938", "Gnevny-class destroyer", 20000),
           N("ناوشکن رهبر کلاس لنینگراد", "Leningrad-class destroyer", "ناوشکن", "1936", "Leningrad-class destroyer", 20000),
           N("زیردریایی کلاس L (لنینتس)", "Leninets-class submarine", "زیردریایی", "1933", "Leninets-class submarine", 22000),
           N("ناو جنگی اکتیابرسکایا رولوتسیا", "Oktyabrskaya Revolutsiya", "ناو جنگی", "1914", "Soviet battleship Oktyabrskaya Revolutsiya", 80000)],
    "PL": [WZ29, BROWNING_LMG, VIS, WZ31, WZ35, BOFORS37, BOFORS40, SCHNEIDER75_PL, WZ14_19, TK7, TKS, WZ34, PZL24,
           PZL23, PZL37, LUBLIN, RWD8,
           N("ناوشکن کلاس گروم", "Grom-class destroyer", "ناوشکن", "1937", "Grom-class destroyer", 20000),
           N("زیردریایی ORP اورزل", "ORP Orzeł", "زیردریایی", "1939", "ORP Orzeł (1938)", 22000),
           N("مین‌گذار ORP گریف", "ORP Gryf", "ناوچهٔ توپدار", "1938", "ORP Gryf (1936)", 9000)],
    "CN": [CHIANG, ZB26, MP28, FN1910, BRANDT, PAK36, BOFORS37, FLAK30, BOFORS75, KRUPP75, LEFH18, V6T, CV33, PZ1B,
           T26, SDKFZ221, I15, I16, HAWK3, HAWK75, D510, P26, SB, HE111, GAMMA, B10, O2U, W34,
           N("ناوچهٔ توپدار کلاس یات‌سن", "Yat Sen", "ناوچهٔ توپدار", "1931", "Chinese cruiser Yat Sen", 9000),
           N("رزمناو پینگ های", "Ping Hai", "رزمناو سبک", "1935", "Chinese cruiser Ping Hai", 35000)],
    "TR": [L("تفنگ ماوزر ترکی M1938", "Turkish Mauser M1938", "تفنگ پیاده‌نظام", "1938", "Gewehr 98", 500),
           ZB26, MP28, BRANDT, BOFORS37, BOFORS40, SKODA75, SKODA105, R35, T26, BT7, VICKERS, PZL24, HAWK2, HAWK75,
           HURRICANE, MS406, B10, HE111, BLENHEIM, BATTLE,
           N("ناوشکن کلاس کوجاتپه", "Adatepe-class destroyer", "ناوشکن", "1931", "Adatepe-class destroyer", 20000),
           N("زیردریایی کلاس صاقاریا", "Sakarya", "زیردریایی", "1932", "Battle of the Sakarya", 22000)],
    "HU": [L("تفنگ ماوزر 35M", "35M rifle", "تفنگ پیاده‌نظام", "1935", "35M rifle", 500), FROMMER, KG_M40,
           L("مسلسل دستی 39M کیرالی", "Danuvia 39M", "مسلسل دستی", "1939", "Danuvia", 900),
           BOFORS37, BOFORS40, BOFORS75, SKODA100, CV35, TOLDI,
           L("خودروی زرهی 39M چابا", "39M Csaba", "خودروی زرهی", "1939", "39M Csaba", 3500),
           A("ویس WM-21 شولیوم", "Weiss WM-21 Sólyom", "شناسایی", "1938", "Weiss WM-21 Sólyom", 8000), JU86, CA310, CA101, HE111,
           A("ریجیانه Re.2000", "Reggiane Re.2000", "جنگندهٔ تک‌باله", "1939", "Reggiane Re.2000", 11000)],
    "RO": [VZ24, STEYR12, BRANDT, BOFORS37, OERLIKON, SKODA75, SKODA100, R35, AH_IV, OA_VZ30, PZL24, IAR80, IAR37,
           SM79, BLENHEIM, HURRICANE, P25,
           N("ناوشکن رجینا ماریا", "NMS Regina Maria", "ناوشکن", "1930", "NMS Regina Maria", 20000),
           N("زیردریایی دلفینول", "NMS Delfinul", "زیردریایی", "1936", "NMS Delfinul", 22000),
           N("ناو اژدرافکن نالوکا", "Năluca-class torpedo boat", "ناو اژدرافکن", "1914", "NMS Năluca", 8000)],
    "BG": [L("تفنگ ماوزر vz. 24 بلغاری", "Bulgarian vz. 24", "تفنگ پیاده‌نظام", "1936", "ZB vz. 26", 500), ZB26,
           SCHWARZ,
           BRANDT, PAK36, SKODA75, SKODA100, CV33, VMED, L("تانک سبک T-11 (LT vz. 35)", "LT vz. 35 (T-11)", "تانک سبک", "1938", "LT vz. 35", 4500),
           PZL24, A("PZL.43", "PZL.43 Čajka", "بمب‌افکن سبک", "1938", "PZL.23 Karaś", 14000), DO17, AR68,
           A("دار 10", "DAR 10", "بمب‌افکن سبک", "1938", "DAR 10", 14000)],
    "FI": [L("تفنگ M/28-30", "M/28-30", "تفنگ پیاده‌نظام", "1930", "Mosin–Nagant", 500),
           L("مسلسل سبک لاهتی-سالورانتا M/26", "Lahti-Saloranta M/26", "مسلسل سبک", "1926", "Lahti-Saloranta M/26", 900),
           LAHTI, L("خمپاره‌انداز ۸۱ میلی‌متری تامپلا", "81 Krh/32", "خمپاره‌انداز", "1932", "Tampella", 1500),
           BOFORS37, BOFORS40, M1902, BOFORS75, RFT, BULLDOG, GLADIATOR, BLENHEIM, FOKKERCV,
           A("وی‌ال کوتکا", "VL Kotka", "شناسایی", "1931", "VL Kotka", 8000),
           N("زیردریایی وتهینن", "Vetehinen", "زیردریایی", "1931", "Finnish submarine Vetehinen", 22000),
           N("ناو دفاع ساحلی ایلمارینن", "Ilmarinen", "ناو دفاع ساحلی", "1934", "Finnish coastal defence ship Ilmarinen", 30000)],
    "TH": [L("تفنگ آریساکا تیپ ۸۳", "Type 83 rifle", "تفنگ پیاده‌نظام", "1940", "Type 38 rifle", 500), MADSEN, VICKERS,
           STOKES, BOFORS37, BOFORS40, BOFORS75, V6T, L("تانکت ویکرز آبی-خاکی", "Vickers Amphibious (Thai)", "تانک سبک", "1935", "Vickers-Carden-Loyd light amphibious tank", 4500),
           TYPE95, HAWK2, HAWK75, B10, V92, A("مارتین ۱۳۹W", "Martin 139W (Thai)", "بمب‌افکن", "1937", "Martin B-10", 14000),
           N("ناو دفاع ساحلی سری آیوتایا", "HTMS Sri Ayudhya", "ناو دفاع ساحلی", "1938", "HTMS Sri Ayudhya", 30000),
           N("زیردریایی کلاس ماچانو", "HTMS Sri Ayudhya", "زیردریایی", "1938", "HTMS Sri Ayudhya", 22000),
           N("ناو اژدرافکن کلاس تراد", "Trad-class torpedo boat", "ناو اژدرافکن", "1936", "Trad-class torpedo boat", 8000)],
    "CA": [LEWIS, BREN, ENFIELD2, STOKES, QF18, QF45, BOFORS40, CL, LT6, ROLLS, A11, TRUCK_FORD, HURRICANE, ATLAS,
           BATTLE, A("وستلند واپیتی", "Westland Wapiti (RCAF)", "شناسایی و بمب‌افکن", "1930", "Westland Wapiti", 14000),
           A("بلک‌برن شارک", "Blackburn Shark", "بمب‌افکن اژدرافکن", "1936", "Blackburn Shark", 14000), TIGERMOTH,
           N("ناوشکن کلاس ریور", "River-class destroyer (C-class)", "ناوشکن", "1937", "C and D-class destroyer", 20000)],
    "AU": [LEWIS, BREN, WEBLEY, STOKES, QF18, QF45, BOFORS40, CL, LT6, VMED, ROLLS, BULLDOG, ANSON, WAPITI, WALRUS,
           A("سی‌ای‌سی ویرآوی", "CAC Wirraway", "آموزشی و شناسایی", "1939", "CAC Wirraway", 8000), TIGERMOTH,
           N("رزمناو سبک سیدنی", "HMAS Sydney", "رزمناو سبک", "1935", "HMAS Sydney (D48)", 35000),
           N("رزمناو سنگین کانبرا", "HMAS Canberra", "رزمناو سنگین", "1928", "HMAS Canberra (D33)", 45000),
           N("ناوشکن کلاس V (اسکرپ آیرن)", "HMAS Vampire", "ناوشکن", "1933", "HMAS Vampire (D68)", 20000)],
    "NZ": [LEWIS, BREN, WEBLEY, STOKES, QF18, QF45, CL, LT6, A11, ROLLS, A("بلک‌برن بافین", "Blackburn Baffin", "بمب‌افکن اژدرافکن", "1934", "Blackburn Baffin", 14000),
           A("ویکرز ولینگتون", "Vickers Wellington (RNZAF)", "بمب‌افکن", "1939", "Vickers Wellington", 14000),
           A("گلاستر گریب", "Gloster Grebe", "جنگندهٔ دوباله", "1923", "Gloster Grebe", 11000), TIGERMOTH,
           N("رزمناو سبک لیندر", "HMS Leander", "رزمناو سبک", "1933", "HMS Leander (75)", 35000)],
    "IN": [LEWIS, BREN, WEBLEY, STOKES, QF18, QF45, L("توپ کوهستانی ۳٫۷ اینچی", "QF 3.7-inch mountain howitzer", "توپخانهٔ کوهستانی", "1917", "QF 3.7-inch mountain howitzer", 4000),
           CL, LT6, ROLLS, CROSSLEY, HART, AUDAX, LYSANDER,
           N("ناوچهٔ گشتی کلاس اینداس", "HMIS Indus", "ناوچهٔ توپدار", "1935", "HMIS Indus (U67)", 9000)],
    "ZA": [LEWIS, BREN, WEBLEY, STOKES, QF18, QF45, BOFORS40, MARMON, MH_CTL, CROSSLEY, FURY, HIND,
           JU86, BATTLE, WAPITI, TIGERMOTH,
           N("کشتی گشتی پروتئا", "Protea", "کشتی گشتی", "1932", "South African Navy", 9000)],
    "NL": [MADSEN,
           L("مسلسل شوارتزلوزه M.08", "Schwarzlose M.08 (Dutch)", "مسلسل متوسط", "1908", "Schwarzlose machine gun", 900),
           FN1910, BRANDT, BOHLER, BOFORS40, BOFORS75, L("توپ ۷ سانتی‌متری Veld", "7 veld", "توپخانهٔ صحرایی", "1904", "7 veld", 4000),
           L("خودروی زرهی M36 لندزورک", "Landsverk M36", "خودروی زرهی", "1937", "Landsverk L180", 3500), CL, D21, G1, FOKKER_T5, B10,
           FOKKER_D16, A("فوکر T.VIII", "Fokker T.VIII", "بمب‌افکن اژدرافکن", "1939", "Fokker T.VIII", 14000), DO_WAL,
           N("رزمناو سبک ترومپ", "HNLMS Tromp", "رزمناو سبک", "1938", "HNLMS Tromp (1937)", 35000),
           N("رزمناو سبک جاوا", "HNLMS Java", "رزمناو سبک", "1925", "HNLMS Java (1921)", 35000),
           N("ناوشکن کلاس آدمیرالن", "Admiralen-class destroyer", "ناوشکن", "1928", "Admiralen-class destroyer", 20000),
           N("زیردریایی کلاس O 16", "O 19-class submarine", "زیردریایی", "1936", "O 19-class submarine", 22000)],
    "BE": [FN24, L("مسلسل سبک FN مدل D", "M1918 Browning automatic rifle", "مسلسل سبک", "1932", "M1918 Browning automatic rifle", 900), L("مسلسل ماکسیم بلژیکی", "Maxim M/08 (Belgian)", "مسلسل متوسط", "1908", "Maxim gun", 900),
           HIPOWER, FN1910, BRANDT, L("توپ ضدتانک ۴۷ میلی‌متری FRC", "47 mm FRC", "توپ ضدتانک", "1931", "47 mm Model 1931 anti-tank gun", 3000), BOFORS40,
           L("توپ ۷۵ میلی‌متری GP", "Canon de 75 GP II", "توپخانهٔ صحرایی", "1934", "Canon de 75 modèle 1897", 4000), FT17_CHAR,
           L("تانک سبک T-15", "Vickers-Carden-Loyd T.15", "تانک سبک", "1935", "Vickers T-15 light tank", 4500), A("رنار R.31", "Renard R.31", "شناسایی", "1935", "Renard R.31", 8000),
           GLADIATOR, HURRICANE, BATTLE, FURY],
    "NO": [L("مسلسل کولت M/29", "Colt M/29", "مسلسل متوسط", "1929", "M1917 Browning machine gun", 900), MADSEN, L("تپانچهٔ کلت M/1914", "Kongsberg Colt", "تپانچه", "1917", "Kongsberg Colt", 400),
           STOKES, BOFORS40, L("توپ کوهستانی ۷۵ میلی‌متری", "7.5 cm M/27 mountain gun", "توپخانهٔ کوهستانی", "1927", "Bofors 75 mm Model 1934", 4000), L180,
           GLADIATOR, HAWK75,
           A("هاینکل He 115", "Heinkel He 115", "بمب‌افکن اژدرافکن", "1938", "Heinkel He 115", 14000), TIGERMOTH,
           N("ناوشکن کلاس اسلیپنر", "Sleipner-class destroyer", "ناوشکن", "1936", "Sleipner-class destroyer", 20000),
           N("زیردریایی کلاس B", "Norwegian B-class submarine", "زیردریایی", "1923", "Norwegian B-class submarine", 22000),
           N("ناو دفاع ساحلی تورد هاینسن", "HNoMS Tordenskjold", "ناو دفاع ساحلی", "1897", "HNoMS Tordenskjold", 30000)],
    "DK": [FN1910,
           L("مسلسل سبک مدسن M/1924", "Madsen M/1924", "مسلسل سبک", "1924", "Madsen machine gun", 900),
           L("مسلسل دستی مدسن M/1937", "Madsen M/37", "مسلسل دستی", "1937", "Madsen M-50", 900), STOKES,
           L("توپ ضدتانک ۲۰ میلی‌متری مدسن", "Madsen 20 mm cannon", "توپ ضدتانک", "1935", "Madsen 20 mm cannon", 3000), BOFORS40,
           SCHNEIDER105,
           L("خودروی زرهی فورد FP-6", "Ford FP-6", "خودروی زرهی", "1936", "Ford Model AA", 3500), D21, GLADIATOR, A("هاوکر دانکاک", "Hawker Danecock", "جنگندهٔ دوباله", "1926", "Hawker Woodcock", 11000), HART,
           N("زیردریایی کلاس هاوهستن", "Havmanden-class submarine (1911)", "زیردریایی", "1937", "Havmanden-class submarine (1911)", 22000),
           N("ناو اژدرافکن کلاس دراگن", "Najaden-class torpedo boat", "ناو اژدرافکن", "1930", "Najaden-class torpedo boat", 8000)],
    "GR": [L("تفنگ ماوزر یونانی M1930", "FN M1930 (Greek)", "تفنگ پیاده‌نظام", "1930", "FN Model 24 and Model 30", 500), CHATELLERAULT, SCHWARZ, STEYR12, BRANDT, BOFORS37, BOFORS40,
           SKODA75, SCHNEIDER105, CL,
           PZL24, BR19, BLENHEIM, BATTLE, AVRO626,
           N("ناوشکن کلاس واسیلئوس گئورگیوس", "Vasilefs Georgios-class destroyer", "ناوشکن", "1939", "G and H-class destroyer", 20000),
           N("زیردریایی کلاس کاتسونیس", "Katsonis-class submarine", "زیردریایی", "1927", "Katsonis-class submarine", 22000),
           N("ناوشکن کلاس هیدرا", "Dardo-class destroyer (Greek Hydra)", "ناوشکن", "1931", "Kountouriotis-class destroyer", 20000),
           N("رزمناو سبک الی", "Elli", "رزمناو سبک", "1914", "Greek cruiser Elli (1912)", 35000)],
    "YU": [SCHWARZ, L("تپانچهٔ FN M1922", "FN M1922 (Yugoslav)", "تپانچه", "1922", "FN Model 1910", 400), BRANDT, SKODA47, BOFORS40, SKODA75, SKODA100, RFT,
           L("تانک سبک T-32 (اشکودا S-I-D)", "Škoda T-32", "تانک سبک", "1937", "T-32 (Š-I-D)", 4500), FURY, HURRICANE, BLENHEIM, DO17, SM79, BR19, BH33,
           N("ناوشکن کلاس بئوگراد", "Beograd-class destroyer", "ناوشکن", "1939", "Beograd-class destroyer", 20000),
           N("زیردریایی کلاس هرابری", "British L-class submarine", "زیردریایی", "1928", "British L-class submarine", 22000),
           N("رزمناو آموزشی دالماسیا", "Dalmacija", "رزمناو سبک", "1926", "Yugoslav cruiser Dalmacija", 35000)],
    "CZ": [VZ24, L("مسلسل سنگین ZB vz. 37", "ZB vz. 37", "مسلسل سنگین", "1937", "ZB-53", 900), ZK383, VZ27, BRANDT, SKODA47, OERLIKON, SKODA75_36, SKODA100, SKODA105,
           LT38, AH_IV, OA_VZ30, TRUCK_TATRA, BH33, LETOV328, AERO_MB200, A("آئرو A.100", "Aero A.100", "شناسایی و بمب‌افکن", "1934", "Aero A.100", 14000),
           A("آویا B-71", "Avia B-71", "بمب‌افکن", "1938", "Tupolev SB", 14000)],
    "LU": [L("تفنگ ماوزر بلژیکی FN", "FN Model 1924 (Luxembourg)", "تفنگ پیاده‌نظام", "1924", "FN Model 24 and Model 30", 500),
           L("مسلسل ماکسیم M08", "Maxim MG 08 (Luxembourg)", "مسلسل متوسط", "1908", "MG 08", 900), FN1910, HIPOWER,
           L("خودروی زرهی رنو", "Renault armoured car (Corps des Gendarmes)", "خودروی زرهی", "1925", "Renault", 3500), TRUCK_RENAULT,
           STOKES],
    "BR": [L("مسلسل مدسن برزیل", "Madsen (Brazilian)", "مسلسل سبک", "1934", "Madsen machine gun", 900), HOT,
           COLT, BRANDT, BOFORS37, BOFORS40, M1897, KRUPP75, CV35, RFT, TRUCK_FORD, A("فوکه‌ولف Fw 58", "Focke-Wulf Fw 58", "آموزشی و شناسایی", "1937", "Focke-Wulf Fw 58", 8000),
           BOEING256, V92, STEARMAN,
           N("رزمناو باهیا", "Bahia", "رزمناو سبک", "1910", "Brazilian cruiser Bahia", 35000),
           N("ناوشکن کلاس مارسیلیو دیاس", "Marcílio Dias-class destroyer", "ناوشکن", "1940", "Marcílio Dias-class destroyer", 20000),
           N("زیردریایی هومایتا", "Humaytá", "زیردریایی", "1929", "Brazilian submarine Humaytá", 22000),
           N("ناو دفاع ساحلی ساوپائولو", "São Paulo", "ناو جنگی", "1910", "Brazilian battleship São Paulo", 80000)],
    "MX": [L("مسلسل سبک مندوسا RM2", "Mendoza RM2", "مسلسل سبک", "1934", "Mendoza RM2", 900), COLT, L("تفنگ خودکار موندراگون", "Mondragón rifle", "تفنگ خودکار", "1908", "Mondragón rifle", 500),
           STOKES, SCHNEIDER105, M1897, L("خودروی زرهی فورد مکزیکی", "Mexican Ford armoured car", "خودروی زرهی", "1932", "Ford Model A", 3500), TRUCK_FORD,
           A("TNCA آزتکا", "TNCA Azteca", "آموزشی", "1932", "TNCA", 6000), BOEING256, A("داگلاس O-2", "Douglas O-2", "شناسایی", "1926", "Douglas O-2", 8000),
           N("ناوچهٔ توپدار کلاس دوراندو", "Durango", "ناوچهٔ توپدار", "1936", "ARM Durango (1935)", 9000),
           N("ناوچهٔ توپدار کلاس گواناخواتو", "ARM Durango (1935)", "ناوچهٔ توپدار", "1936", "ARM Durango (1935)", 9000)],
    "AR": [L("مسلسل سبک مدسن آرژانتین", "Madsen M1926 (Argentine)", "مسلسل سبک", "1926", "Madsen machine gun", 900), COLT, BRANDT, BOFORS40, BOFORS75,
           L("توپ کروپ ۷۵ مدل ۱۹۰۹", "Krupp 75 mm M1909", "توپخانهٔ صحرایی", "1909", "7.7 cm FK 96 n.A.", 4000), V6T, CL, A("کرتیس هاوک ۷۵O", "Curtiss Hawk 75O", "جنگندهٔ تک‌باله", "1938", "Curtiss P-36 Hawk", 11000),
           B10, GAMMA, A("FMA AeC.2", "FMA AeC.2", "شناسایی", "1936", "FMA AeC.2", 8000), JU52,
           N("رزمناو سبک لا آرخنتینا", "ARA La Argentina", "رزمناو سبک", "1939", "ARA La Argentina (C-3)", 35000),
           N("رزمناو سنگین آلمیرانته براون", "ARA Almirante Brown", "رزمناو سنگین", "1931", "Veinticinco de Mayo-class cruiser", 45000),
           N("ناوشکن کلاس بوئنوس آیرس", "Buenos Aires-class destroyer", "ناوشکن", "1938", "Buenos Aires-class destroyer", 20000),
           N("زیردریایی کلاس سانتافه", "Santa Fe-class submarine", "زیردریایی", "1933", "Santa Fe-class submarine", 22000)],
    "CL": [L("مسلسل سبک مدسن شیلی", "Madsen (Chilean)", "مسلسل سبک", "1925", "Madsen machine gun", 900), VICKERS, FN1910, STOKES, BOFORS75,
           L("توپ کروپ ۷۵ مدل ۱۹۱۱", "Krupp 75 mm M1911", "توپخانهٔ صحرایی", "1911", "7.7 cm FK 96 n.A.", 4000), V6T, CL, JU86, HAWK2, FAIREY, AVRO626,
           N("ناوشکن کلاس سرانو", "Serrano-class destroyer", "ناوشکن", "1928", "Serrano-class destroyer", 20000),
           N("زیردریایی کلاس کاپیتان اوبریگون", "Capitan O'Brien-class submarine (1928)", "زیردریایی", "1929", "Capitan O'Brien-class submarine (1928)", 22000),
           N("رزمناو اوهیگینز", "O'Higgins", "رزمناو زرهی", "1898", "Chilean cruiser O'Higgins (1897)", 35000)],
    "CO": [VZ24, MADSEN, COLT, BRANDT, SCHNEIDER105, CL,
           HAWK2, A("کرتیس فالکن", "Curtiss Falcon (Colombia)", "شناسایی و بمب‌افکن", "1932", "Curtiss Falcon", 14000), JU52, W34,
           N("ناوشکن کلاس آنتیوکیا", "Antioquia-class destroyer", "ناوشکن", "1934", "Antioquia-class destroyer", 20000),
           N("ناوچهٔ توپدار باراکا", "Colombian Navy", "ناوچهٔ توپدار", "1930", "Colombian Navy", 9000)],
    "PE": [VZ24, ZB26, FN1910, BRANDT, BOFORS40, SCHNEIDER105, L("تانک سبک LTP", "Praga LTP", "تانک سبک", "1938", "Panzer 38(t)", 4500), V6T, CA310, CA133,
           A("کاپرونی Ca.114", "Caproni Ca.114", "جنگندهٔ دوباله", "1933", "Caproni Ca.114", 11000), A("نورث‌راپ ۸A", "Northrop 8A", "بمب‌افکن سبک", "1938", "Northrop A-17", 14000),
           N("رزمناو کرونل بولونسی", "BAP Coronel Bolognesi (1906)", "رزمناو سبک", "1907", "BAP Coronel Bolognesi (1906)", 35000),
           N("زیردریایی کلاس R", "Peruvian R-class submarine", "زیردریایی", "1926", "United States R-class submarine", 22000)],
    "VE": [MADSEN, COLT, BRANDT, SCHNEIDER105, FT17_CHAR, L("خودروی زرهی فورد ونزوئلا", "Ford armoured car (Venezuela)", "خودروی زرهی", "1934", "Ford Model A", 3500),
           CR32, CA310, AVRO626,
           N("ناوچهٔ توپدار ماریسکال سوکره", "Mariscal Sucre", "ناوچهٔ توپدار", "1906", "Venezuelan Navy", 9000)],
    "CU": [THOMPSON, COLT, BAR, STOKES, M1897US, M1AC,
           RFT, HAWK2, V92,
           N("ناوچهٔ توپدار کوبا", "Cuba", "رزمناو سبک", "1911", "Cuban Navy", 35000),
           N("کشتی گشتی کلاس پاتریا", "Patria", "کشتی گشتی", "1911", "Cuban Navy", 9000)],
    "EE": [L("تفنگ آریساکا", "Arisaka (Estonian)", "تفنگ پیاده‌نظام", "1915", "Type 38 rifle", 500), LEWIS, L("مسلسل دستی تالین ۱۹۲۳", "Tallinn 1923", "مسلسل دستی", "1923", "MP 18", 900),
           BROWNING_LMG, STOKES, BOFORS40, QF18, CROSSLEY,
           RFT, A("هاوکر هارت", "Hawker Hart (Estonia)", "بمب‌افکن سبک", "1932", "Hawker Hart", 14000), A("آورو ۶۲۶", "Avro 626 (Estonia)", "آموزشی", "1932", "Avro Tutor", 6000),
           N("زیردریایی لمبیت", "EML Lembit", "زیردریایی", "1937", "EML Lembit", 22000)],
    "LV": [L("تفنگ انفیلد P14", "Pattern 1914 Enfield", "تفنگ پیاده‌نظام", "1914", "Pattern 1914 Enfield", 500), LEWIS, VICKERS, L("مسلسل دستی VEF M-19/K", "MP 18", "مسلسل دستی", "1938", "MP 18", 900),
           STOKES, BOFORS40, QF18, VAMPHIB, RFT, L("خودروی زرهی لاچپلسیس", "Lāčplēsis armoured car", "خودروی زرهی", "1920", "Latvian Army", 3500),
           A("بریستول بولداگ", "Bristol Bulldog (Latvia)", "جنگندهٔ دوباله", "1929", "Bristol Bulldog", 11000), A("VEF I-12", "VEF I-12", "آموزشی", "1937", "VEF I-12", 6000),
           N("زیردریایی اسپیدولا", "Spīdola", "زیردریایی", "1927", "Latvian Naval Forces", 22000)],
    "LT": [FN24, MADSEN, L("تپانچهٔ FN های‌پاور", "Browning Hi-Power (Lithuania)", "تپانچه", "1935", "Browning Hi-Power", 400),
           BRANDT, OERLIKON, SCHNEIDER105, L("تانک سبک لندزورک L-120", "Landsverk L-120", "تانک سبک", "1936", "Landsverk L-120", 4500),
           CL, L("خودروی زرهی لندزورک L-181", "Landsverk L-181", "خودروی زرهی", "1937", "Landsverk L180", 3500), A("فیات CR.20", "Fiat CR.20 (Lithuania)", "جنگندهٔ دوباله", "1931", "Fiat CR.20", 11000),
           A("ANBO-41", "ANBO-41", "شناسایی", "1937", "ANBO 41", 8000), A("دووتین D.501", "Dewoitine D.501 (Lithuania)", "جنگندهٔ تک‌باله", "1937", "Dewoitine D.500", 11000)],
    "TB": [L("تفنگ ماوزر تبتی", "Tibetan Mauser", "تفنگ پیاده‌نظام", "1920", "Gewehr 98", 500), L("مسلسل ماکسیم", "Maxim gun (Tibet)", "مسلسل متوسط", "1914", "Maxim gun", 900),
           L("توپ کوهستانی ۲٫۷۵ اینچی", "BL 2.75-inch mountain gun", "توپخانهٔ کوهستانی", "1914", "BL 2.75-inch mountain gun", 4000), STOKES,
           L("هفت‌تیر وبلی", "Webley (Tibet)", "تپانچه", "1915", "Webley Revolver", 400)],
    "NP": [L("مسلسل لوئیس", "Lewis gun (Nepal)", "مسلسل سبک", "1920", "Lewis gun", 900), VICKERS, WEBLEY, STOKES,
           L("توپ کوهستانی ۳٫۷ اینچی", "QF 3.7-inch mountain howitzer (Nepal)", "توپخانهٔ کوهستانی", "1930", "QF 3.7-inch mountain howitzer", 4000)],
    "BT": [L("مسلسل لوئیس", "Lewis gun (Bhutan)", "مسلسل سبک", "1930", "Lewis gun", 900), WEBLEY, STOKES,
           L("توپ کوهستانی ۲٫۷۵ اینچی", "BL 2.75-inch mountain gun (Bhutan)", "توپخانهٔ کوهستانی", "1920", "BL 2.75-inch mountain gun", 4000)],
    "YE": [L("مسلسل ماکسیم", "Maxim gun (Yemen)", "مسلسل متوسط", "1920", "Maxim gun", 900), BREDA30, BERETTA34, STOKES,
           L("توپ کوهستانی ۶۵ میلی‌متری", "Cannone da 65/17", "توپخانهٔ کوهستانی", "1913", "Cannone da 65/17 modello 13", 4000), CV33],
    "OM": [L("مسلسل لوئیس", "Lewis gun (Oman)", "مسلسل سبک", "1925", "Lewis gun", 900), VICKERS, WEBLEY, STOKES,
           L("توپ کوهستانی ۲٫۷۵ اینچی", "BL 2.75-inch mountain gun (Oman)", "توپخانهٔ کوهستانی", "1920", "BL 2.75-inch mountain gun", 4000),
           N("کشتی گشتی سلطنتی", "Al-Said", "کشتی گشتی", "1938", "Royal Navy of Oman", 9000)],
    "IS": [L("تفنگ کراگ-یورگنسن", "Krag–Jørgensen (Iceland)", "تفنگ پیاده‌نظام", "1910", "Krag–Jørgensen", 500), MADSEN,
           L("تپانچهٔ FN M1910", "FN Model 1910 (Iceland)", "تپانچه", "1925", "FN Model 1910", 400),
           N("کشتی گارد ساحلی اگیر", "ICGV Ægir", "کشتی گارد ساحلی", "1929", "ICGV Ægir", 9000),
           N("کشتی گارد ساحلی تور", "ICGV Þór", "کشتی گشتی", "1930", "Icelandic Coast Guard", 9000)],
    "AL": [L("تفنگ کارکانو M1891", "Carcano M1891 (Albania)", "تفنگ پیاده‌نظام", "1930", "Carcano", 500), BREDA30, BERETTA34, STOKES,
           L("توپ کوهستانی ۷۵/۱۳", "Skoda 75 mm Model 15", "توپخانهٔ کوهستانی", "1915", "Skoda 75 mm Model 15", 4000), CV33, L("تانک سبک فیات ۳۰۰۰", "Fiat 3000 (Albania)", "تانک سبک", "1930", "Fiat 3000", 4500),
           N("کشتی گشتی شقیپریا", "Shqipëria", "کشتی گشتی", "1926", "Albanian Naval Force", 9000)],
    "UY": [L("تفنگ FN M1937", "FN M1937 (Uruguay)", "تفنگ پیاده‌نظام", "1937", "FN Model 24 and Model 30", 500), MADSEN, COLT, STOKES, SCHNEIDER105, RFT, BOFORS40,
           A("ایمام Ro.37bis", "IMAM Ro.37bis (Uruguay)", "شناسایی", "1936", "IMAM Ro.37", 8000), AVRO626,
           N("ناوچهٔ توپدار اوروگوئه", "ROU Uruguay", "ناوچهٔ توپدار", "1910", "Uruguayan Navy", 9000)],
    "PY": [MADSEN, L("مسلسل دستی ارما", "Erma EMP (Paraguay)", "مسلسل دستی", "1932", "Erma EMP", 900), STOKES, BRANDT, SCHNEIDER105,
           L("تفنگ ماوزر FN M1927", "FN M1927 (Paraguay)", "تفنگ پیاده‌نظام", "1927", "FN Model 24 and Model 30", 500), CR32, A("فیات CR.20", "Fiat CR.20 (Paraguay)", "جنگندهٔ دوباله", "1933", "Fiat CR.20", 11000),
           A("کاپرونی Ca.101", "Caproni Ca.101 (Paraguay)", "بمب‌افکن", "1934", "Caproni Ca.101", 14000)],
    "BO": [VZ24, ZB26, L("مسلسل دستی ZK-383", "ZK-383 (Bolivia)", "مسلسل دستی", "1938", "ZK-383", 900), STOKES, BOFORS75,
           V6T, CL, A("کرتیس هاوک ۲", "Curtiss Hawk II (Bolivia)", "جنگندهٔ دوباله", "1933", "Curtiss F11C Goshawk", 11000), JU52, JU86, W34],
    "EC": [VZ24, ZB26, FN1910, STOKES, SCHNEIDER105, A("ایمام Ro.37", "IMAM Ro.37 (Ecuador)", "شناسایی", "1937", "IMAM Ro.37", 8000),
           A("کرتیس-رایت CW-19", "Curtiss-Wright CW-19", "آموزشی", "1937", "Curtiss-Wright CW-19", 6000),
           N("ناوچهٔ توپدار آبدون کالدرون", "BAE Abdón Calderón", "ناوچهٔ توپدار", "1884", "BAE Abdón Calderón", 9000)],
    "GT": [ZB26, THOMPSON, COLT, STOKES, SCHNEIDER105, L("تانک سبک CTL مارمون-هرینگتون", "Marmon-Herrington CTL-3 (Guatemala)", "تانک سبک", "1938", "Marmon-Herrington CTLS", 4500),
           A("بوئینگ P-26", "Boeing P-26 (Guatemala)", "جنگندهٔ تک‌باله", "1937", "Boeing P-26 Peashooter", 11000), STEARMAN],
    "HN": [THOMPSON, MADSEN, COLT, STOKES, SCHNEIDER105, A("کرتیس-رایت CW-22", "Curtiss-Wright CW-22", "شناسایی", "1938", "Curtiss-Wright CW-21", 8000),
           A("ووت کورسیر", "Vought Corsair (Honduras)", "شناسایی", "1937", "Vought O2U Corsair", 8000)],
    "SV": [THOMPSON, MADSEN, COLT, STOKES, SCHNEIDER105, A("کاپرونی Ca.114", "Caproni Ca.114 (El Salvador)", "جنگندهٔ دوباله", "1938", "Caproni Ca.114", 11000),
           A("کاپرونی Ca.310", "Caproni Ca.310 (El Salvador)", "بمب‌افکن سبک", "1938", "Caproni Ca.310", 14000)],
    "NI": [THOMPSON, COLT, BAR, VICKERS, STOKES, M1897US, L("خودروی زرهی فورد", "Ford armoured car (Nicaragua)", "خودروی زرهی", "1935", "Ford Model A", 3500),
           A("ووت کورسیر", "Vought Corsair (Nicaragua)", "شناسایی", "1935", "Vought O2U Corsair", 8000)],
    "CR": [MADSEN, THOMPSON, COLT, STOKES, SCHNEIDER105, A("واکو ترآوِلِر", "Waco UMF", "آموزشی", "1935", "Waco Aircraft Company", 6000),
           N("کشتی گشتی کاستاریکا", "Costa Rica patrol boat", "کشتی گشتی", "1930", "Island-class patrol boat", 9000)],
    "PA": [THOMPSON, COLT, BAR, LEWIS, STOKES, M1897US, A("داگلاس O-38", "Douglas O-38 (Panama)", "شناسایی", "1935", "Douglas O-38", 8000),
           N("کشتی گشتی پاناما", "Panama patrol boat", "کشتی گشتی", "1935", "Panamanian Public Forces", 9000)],
    "DO": [THOMPSON, COLT, BAR, VICKERS, STOKES, M1897US, L("خودروی زرهی مارمون-هرینگتون", "Marmon-Herrington (Dominican)", "خودروی زرهی", "1938", "Marmon-Herrington Armoured Car", 3500),
           A("ووت کورسیر", "Vought Corsair (Dominican)", "شناسایی", "1934", "Vought O2U Corsair", 8000),
           N("ناوچهٔ توپدار پرزیدنته تروخیو", "Presidente Trujillo", "ناوچهٔ توپدار", "1935", "Dominican Navy", 9000)],
    "HT": [THOMPSON, COLT, BAR, VICKERS, STOKES, M1897US, A("داگلاس O-2", "Douglas O-2 (Haiti)", "شناسایی", "1934", "Douglas O-2", 8000),
           N("کشتی گشتی هائیتی", "Haitian patrol boat", "کشتی گشتی", "1930", "Haitian Coast Guard", 9000)],
    "LR": [L("تفنگ کراگ-یورگنسن", "Krag–Jørgensen (Liberia)", "تفنگ پیاده‌نظام", "1910", "Krag–Jørgensen", 500), LEWIS, COLT, STOKES,
           L("توپ کوهستانی ۷۵ میلی‌متری", "75 mm mountain gun (Liberia)", "توپخانهٔ کوهستانی", "1920", "Krupp", 4000),
           N("کشتی گشتی لیبریا", "Liberian patrol boat", "کشتی گشتی", "1930", "Armed Forces of Liberia", 9000)],
    "PH": [BAR, THOMPSON, COLT, LEWIS, STOKES, M1897US, M116, M1AC, A("بوئینگ P-26", "Boeing P-26 (Philippines)", "جنگندهٔ تک‌باله", "1937", "Boeing P-26 Peashooter", 11000),
           STEARMAN, A("مارتین B-10", "Martin B-10 (Philippines)", "بمب‌افکن", "1938", "Martin B-10", 14000),
           N("قایق اژدرافکن Q-111", "Q-111 Luzon (Thornycroft MTB)", "ناو اژدرافکن", "1939", "Philippine Navy", 8000)],
    "SA": [VICKERS, WEBLEY, STOKES, L("توپ کوهستانی ۷۵ میلی‌متری", "Krupp 75 mm (Saudi)", "توپخانهٔ کوهستانی", "1915", "Krupp", 4000),
           L("خودروی زرهی فورد", "Ford armoured car (Saudi)", "خودروی زرهی", "1935", "Ford Model A", 3500), BREDA30,
           A("دهاویلند DH.9", "Airco DH.9 (Saudi)", "بمب‌افکن", "1930", "Airco DH.9", 14000)],
    "IQ": [BREN, BREDA30, WEBLEY, STOKES, QF18, QF45, L("تانکت فیات-انسالدو CV-35", "CV-35 (Iraq)", "تانکت", "1937", "L3/35", 4500), CROSSLEY,
           A("گلاستر گلادیاتور", "Gloster Gladiator (Iraq)", "جنگندهٔ دوباله", "1937", "Gloster Gladiator", 11000), A("بردا Ba.65", "Breda Ba.65 (Iraq)", "بمب‌افکن سبک", "1938", "Breda Ba.65", 14000),
           A("ساووئیا-مارکتی SM.79", "SM.79B (Iraq)", "بمب‌افکن", "1938", "Savoia-Marchetti SM.79 Sparviero", 14000), AUDAX],
    "EG": [BREN, LEWIS, WEBLEY, STOKES, QF18, QF45, L("خودروی زرهی رولزرویس", "Rolls-Royce (Egypt)", "خودروی زرهی", "1925", "Rolls-Royce Armoured Car", 3500), CL,
           A("گلاستر گلادیاتور", "Gloster Gladiator (Egypt)", "جنگندهٔ دوباله", "1939", "Gloster Gladiator", 11000), A("آورو ۶۲۶", "Avro 626 (Egypt)", "آموزشی", "1934", "Avro Tutor", 6000),
           A("وستلند لایسندر", "Westland Lysander (Egypt)", "شناسایی", "1939", "Westland Lysander", 8000),
           N("کشتی سلطنتی الامیر فاروق", "El Amir Farouq", "کشتی گشتی", "1926", "Egyptian Navy", 9000)],
    "ET": [L("تفنگ گراس", "Gras rifle (Ethiopia)", "تفنگ پیاده‌نظام", "1880", "Fusil Gras mle 1874", 500), L("مسلسل مدسن", "Madsen (Ethiopia)", "مسلسل سبک", "1930", "Madsen machine gun", 900),
           FN1910, STOKES, L("توپ ضدتانک اورلیکن", "Oerlikon 20 mm (Ethiopia)", "توپ ضدتانک", "1935", "Oerlikon 20 mm cannon", 3000),
           L("توپ کوهستانی اشنایدر ۷۵", "Schneider 75 mm (Ethiopia)", "توپخانهٔ کوهستانی", "1920", "Schneider et Cie", 4000), L("تانک سبک فیات ۳۰۰۰", "Fiat 3000 (Ethiopia)", "تانک سبک", "1930", "Fiat 3000", 4500),
           A("یونکرس W 33", "Junkers W 33 (Ethiopia)", "ترابری", "1934", "Junkers W 33", 8000)],
    "AF": [L("مسلسل ZB vz. 26", "ZB vz. 26 (Afghanistan)", "مسلسل سبک", "1936", "ZB vz. 26", 900), WEBLEY, STOKES,
           L("توپ کوهستانی کروپ", "Krupp mountain gun (Afghanistan)", "توپخانهٔ کوهستانی", "1920", "Krupp", 4000), L("تانکت CV-33", "CV-33 (Afghanistan)", "تانکت", "1937", "L3/33", 4500),
           A("هاوکر هایند", "Hawker Hind (Afghanistan)", "بمب‌افکن سبک", "1938", "Hawker Hind", 14000), A("ایمام Ro.37", "IMAM Ro.37 (Afghanistan)", "شناسایی", "1937", "IMAM Ro.37", 8000)],
    "IR": [L("مسلسل سنگین ZB vz. 37", "ZB vz. 37 (Persian)", "مسلسل سنگین", "1938", "ZB-53", 900), L("تپانچهٔ پارابلوم", "Luger (Persian)", "تپانچه", "1936", "Luger pistol", 400),
           BRANDT, BOFORS37, BOFORS40, BOFORS75, SKODA100, L("تانک سبک TNH", "Praga TNH (Persia)", "تانک سبک", "1935", "Panzer 38(t)", 4500), AH_IV,
           L("خودروی زرهی مارمون-هرینگتون", "Marmon-Herrington (Persia)", "خودروی زرهی", "1938", "Marmon-Herrington Armoured Car", 3500), A("هاوکر هایند", "Hawker Hind (Persian)", "بمب‌افکن سبک", "1938", "Hawker Hind", 14000), TIGERMOTH,
           N("ناوچهٔ شاهرخ", "Shahrokh", "کشتی گشتی", "1932", "Imperial Iranian Navy", 9000),
           N("کشتی گشتی سیمرغ", "Simorgh", "کشتی گشتی", "1932", "Imperial Iranian Navy", 9000)],
    "MN": [DP27, NAGANT, BM37, M1902, K19,
           L("تانک سبک T-26", "T-26 (Mongolia)", "تانک سبک", "1938", "T-26", 4500), BA20, I15, A("پولیکارپوف I-16", "Polikarpov I-16 (Mongolia)", "جنگندهٔ تک‌باله", "1939", "Polikarpov I-16", 11000)],
    "TU": [L("مسلسل سبک DP-27", "DP-27 (Tuva)", "مسلسل سبک", "1936", "Degtyaryov machine gun", 900), NAGANT, BM37, M1902, BA20, A("پولیکارپوف R-5", "Polikarpov R-5 (Tuva)", "شناسایی", "1936", "Polikarpov R-5", 8000)],
    "CP": [L("مسلسل ماکسیم تیپ ۲۴", "Type 24 Maxim", "مسلسل متوسط", "1935", "Maxim gun", 900), ZB26, L("تفنگ چیانگ کای‌شک", "Chiang Kai-shek rifle (captured)", "تفنگ پیاده‌نظام", "1936", "Chiang Kai-shek rifle", 500),
           STOKES, L("توپ کوهستانی تیپ ۴۱", "Type 41 mountain gun (captured)", "توپخانهٔ کوهستانی", "1937", "Type 41 75 mm mountain gun", 4000), TRUCK_GAZ],
    "MZ": [TYPE11, NAMBU, TYPE97M, TYPE41_75, TYPE97TE, TYPE93AC, KI10, A("ناکاجیما Ki-27", "Nakajima Ki-27 (Manchukuo)", "جنگندهٔ تک‌باله", "1938", "Nakajima Ki-27", 11000),
           N("ناوچهٔ توپدار هایلونگ", "Hailung", "ناوچهٔ توپدار", "1934", "Manchukuo Imperial Navy", 9000)],
    "AT": [L("کارابین اشتایر-مانلیخر M95/30", "Steyr-Mannlicher M95/30", "تفنگ پیاده‌نظام", "1930", "Mannlicher M1895", 500), STEN_LIKE_LANCH, STEYR12, STOKES, BOHLER, OERLIKON,
           SKODA75, L("هویتزر ۱۰۰ میلی‌متری M14/19", "10 cm M.14/19 (Austria)", "هویتزر", "1919", "10 cm M. 14 Feldhaubitze", 4500), CV35, CR32, A("فیات A.120", "Fiat A.120 (Austria)", "شناسایی", "1935", "Fiat A.120", 8000),
           CA133, A("هوپفنر HV-628", "Hopfner HV-628", "آموزشی", "1936", "Hopfner HV-6/28", 6000)],
    "ES": [L("تفنگ ماوزر اسپانیایی M1893", "Spanish Mauser M1893", "تفنگ پیاده‌نظام", "1893", "Mauser C96", 500), L("مسلسل سبک تروبیا M1928", "Trubia M1928", "مسلسل سبک", "1928", "Lewis gun", 900),
           ASTRA, BRANDT, PAK36, BOHLER, OERLIKON, SCHNEIDER105, L("توپ کوهستانی ۷۰ میلی‌متری", "Obús de montaña 70 mm", "توپخانهٔ کوهستانی", "1909", "Schneider et Cie", 4000),
           CV33, PZ1B, T26, BT7, L("خودروی زرهی بیلبائو", "Bilbao armoured car", "خودروی زرهی", "1932", "Siege of Oviedo", 3500), I15, I16, CR32, HE51, SB, SM79,
           N("ناوشکن کلاس چوروکا", "Churruca-class destroyer", "ناوشکن", "1928", "Churruca-class destroyer", 20000),
           N("رزمناو سبک آلمیرانته سروِرا", "Almirante Cervera", "رزمناو سبک", "1928", "Spanish cruiser Almirante Cervera", 35000),
           N("زیردریایی کلاس C", "Spanish C-class submarine", "زیردریایی", "1928", "Spanish C-class submarine", 22000)],
    "PT": [L("تفنگ ماوزر m/937", "Mauser m/937", "تفنگ پیاده‌نظام", "1937", "Karabiner 98k", 500), MADSEN, L("مسلسل دستی ارما", "Erma EMP (Portugal)", "مسلسل دستی", "1935", "Erma EMP", 900),
           FN1910, STOKES, BOFORS40, L("توپ ۷۵ میلی‌متری m/1917", "75 mm m/1917 (Schneider)", "توپخانهٔ صحرایی", "1917", "Canon de 75 modèle 1897", 4000), V6T, CL,
           GLADIATOR, A("یونکرس Ju 52", "Junkers Ju 52 (Portugal)", "ترابری و بمب‌افکن", "1937", "Junkers Ju 52", 14000), A("هاوکر فیوری", "Hawker Fury (Portugal)", "جنگندهٔ دوباله", "1934", "Hawker Fury", 11000),
           N("ناوشکن کلاس ووگا", "Vouga-class destroyer", "ناوشکن", "1933", "Vouga-class destroyer", 20000),
           N("زیردریایی کلاس دلفین", "Delfim-class submarine", "زیردریایی", "1934", "Delfim-class submarine", 22000)],
    "SE": [L("مسلسل سبک m/21", "Kulsprutegevär m/21", "مسلسل سبک", "1921", "Kulsprutegevär m/40", 900), L("مسلسل m/36", "M1917 Browning machine gun", "مسلسل متوسط", "1936", "M1917 Browning machine gun", 900),
           L("تپانچهٔ m/07", "Pistol m/07", "تپانچه", "1907", "FN Model 1903", 400), L("خمپاره‌انداز ۸ سانتی m/29", "8 cm granatkastare m/29", "خمپاره‌انداز", "1929", "Stokes mortar", 1500),
           BOFORS37, BOFORS40, BOFORS75, L180, L60, STRV38, A("بریستول بولداگ", "Bristol Bulldog (Sweden)", "جنگندهٔ دوباله", "1931", "Bristol Bulldog", 11000), J8, JU86, SAAB17,
           A("فوکر C.V-E", "Fokker C.V-E (Sweden)", "شناسایی", "1930", "Fokker C.V", 8000),
           N("ناو دفاع ساحلی اسوریگه", "HSwMS Sverige", "ناو دفاع ساحلی", "1917", "HSwMS Sverige", 30000),
           N("رزمناو هواپیمابر گوتلند", "HSwMS Gotland", "رزمناو سبک", "1934", "HSwMS Gotland (1933)", 35000),
           N("ناوشکن کلاس گوتنبرگ", "Göteborg-class destroyer", "ناوشکن", "1936", "Göteborg-class destroyer", 20000),
           N("زیردریایی کلاس شولیونت", "Sjölejonet-class submarine", "زیردریایی", "1938", "Sjölejonet-class submarine", 22000)],
    "CH": [L("مسلسل سبک LMG 25", "Furrer LMG 25", "مسلسل سبک", "1925", "Lmg-Pist 41/44", 900), LUGER, L("خمپاره‌انداز ۸۱ میلی‌متری Mw 33", "8.1 cm Minenwerfer 33", "خمپاره‌انداز", "1933", "Brandt Mle 27/31", 1500),
           L("توپ پیاده‌نظام ۴۷ میلی‌متری Ik 35", "4.7 cm Infanteriekanone 35", "توپ ضدتانک", "1935", "Cannone da 47/32", 3000), OERLIKON, BOFORS75,
           L("تانک سبک LTH (Pz 39)", "Praga LTH (Panzerwagen 39)", "تانک سبک", "1939", "Praga (company)", 4500), CL,
           A("EKW C-35", "EKW C-35", "شناسایی و بمب‌افکن سبک", "1937", "EKW C-35", 14000), A("مسرشمیت Bf 109 D", "Messerschmitt Bf 109D (Swiss)", "جنگندهٔ تک‌باله", "1938", "Messerschmitt Bf 109", 11000), MS406],
    "IE": [L("مسلسل ویکرز", "Vickers machine gun (Ireland)", "مسلسل متوسط", "1922", "Vickers machine gun", 900), LEWIS, WEBLEY, STOKES, QF18, QF45,
           L("تانک سبک لندزورک L-60", "Landsverk L-60 (Ireland)", "تانک سبک", "1935", "Landsverk L-60", 4500), VMED, L("خودروی زرهی لیلند", "Leyland Armoured Car", "خودروی زرهی", "1934", "Leyland Armoured Car", 3500),
           A("گلاستر گلادیاتور", "Gloster Gladiator (Ireland)", "جنگندهٔ دوباله", "1938", "Gloster Gladiator", 11000), A("وستلند لایسندر", "Westland Lysander (Ireland)", "شناسایی", "1939", "Westland Lysander", 8000),
           A("آورو انسن", "Avro Anson (Ireland)", "شناسایی", "1937", "Avro Anson", 8000),
           N("کشتی گشتی ماکا", "Macha", "کشتی گشتی", "1939", "Irish Naval Service", 9000)],
}
