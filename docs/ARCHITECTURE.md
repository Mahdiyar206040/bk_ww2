# Architecture | معماری پروژه

## English

### System overview

Burnt Kingdoms is currently implemented as a **single Python application process** that hosts both the Telegram bot and the Telegram Mini App web server.

- **Telegram interface:** `aiogram` handles bot commands, callbacks, membership checks, and player entry points.
- **HTTP application:** `aiohttp` serves the Mini App, static assets, the public country catalog, world geography data, and the game API.
- **Browser client:** `index.html` is the Mini App shell. Feature-specific JavaScript modules live in `static/`.
- **Persistence:** `database.py` selects PostgreSQL when `DATABASE_URL` is configured and retains SQLite as a local/lightweight fallback. SQLite storage can use the provider-neutral `DATA_DIR`/`DB_PATH` settings.
- **Background processing:** the application starts asynchronous loops for recurring game/economy processing and trade processing.

### Request and runtime flow

1. A player opens the Telegram bot and launches the Mini App.
2. The browser sends Telegram WebApp initialization data to the server through the game API.
3. The server validates the Telegram data and resolves the player's persistent state.
4. The API returns the state needed by the Mini App; game actions are processed server-side.
5. Persistent player, country-politics, season, and settings data are stored through the database layer.
6. Scheduled application tasks process recurring game systems independently of browser requests.

### Main components

| Path | Responsibility |
| --- | --- |
| `bot.py` | Application entry point, Telegram bot handlers, HTTP routes, API actions, authentication, and recurring task orchestration |
| `database.py` | PostgreSQL/SQLite persistence, schema initialization, player records, settings, country catalog, politics, and season/audit history |
| `game_data.py` | Static country, faction, ideology, resource, and building catalogs |
| `country_profiles.py` | Country starting profiles and daily baseline values |
| `government.py`, `regimes.py` | Government, political institutions, and regime rules |
| `national_focus.py`, `research.py` | National focus and technology progression |
| `military_forces.py`, `military_extra.py` | Military equipment catalogs and related military data |
| `trade.py` | International trade routes, offers, and convoy state |
| `crises.py` | Historical crises and their gameplay effects |
| `world_events.py` | Recurring international events, registration, scoring, and rewards |
| `static/` | Mini App JavaScript, CSS, flags, icons, and other client assets |
| `index.html` | Mini App document and client entry point |

### HTTP surface

The current server registers these main route groups:

- `GET /` — serves the Mini App.
- `GET /health` — lightweight health response; deliberately does not query the database.
- `GET /catalog` — public country, faction, and ideology catalog.
- `GET /world_geo.json` — world geography data.
- `GET /static/*` — static client assets.
- `POST /api/{action}` and `OPTIONS /api/{action}` — game API actions and preflight handling.
- `GET /flag/*`, `GET /revolution-leader/*`, `GET /intel-seal/*` — image/asset helper routes.

The API action names and payloads are implemented in `bot.py`; consult that file when changing the client/server contract.

### Persistence model

The database schema is initialized by `database.init_db()`. The current schema includes:

- `players` — player identity, selected country, and serialized player state.
- `settings` — shared key/value settings such as season and game-clock values.
- `country_catalog` — synchronized country metadata.
- `country_politics` — persistent country-level political state.
- `season_history` — season-related history.
- `audit_log` — administrative/action audit records.

The same logical schema is created for PostgreSQL and SQLite. PostgreSQL is selected by setting `DATABASE_URL`; otherwise SQLite uses `DB_PATH`, `SQLITE_PATH`, `DATA_DIR`, the legacy `RAILWAY_VOLUME_MOUNT_PATH`, or the local repository path in that order. The deployment image is provider-neutral (`Dockerfile`). Do not commit real credentials or production database URLs.

### Development boundaries

- Keep authoritative game rules and state mutations on the server.
- Treat browser state as a presentation layer, not as the source of truth for player progress.
- Keep secrets in environment variables; use `.env.example` only as a template.
- Preserve existing database records and schema compatibility when changing persistence code.
- Add or update tests when changing pure game calculations or business rules.
- The current project is a single-process application; do not assume that background loops are distributed workers.

### Local checks

```bash
python -m pip install -r requirements.txt
python -m compileall -q .
python -m unittest discover -s tests -v
```

## فارسی

### نمای کلی سامانه

Burnt Kingdoms در وضعیت فعلی به‌صورت **یک برنامهٔ پایتون با یک فرایند اجرایی** پیاده‌سازی شده است که هم‌زمان ربات تلگرام و وب‌سرور Mini App را میزبانی می‌کند.

- **رابط تلگرام:** کتابخانهٔ `aiogram` فرمان‌ها، callbackها، بررسی عضویت و ورود بازیکنان را مدیریت می‌کند.
- **وب‌سرور:** `aiohttp` صفحهٔ Mini App، فایل‌های ایستا، فهرست عمومی کشورها، داده‌های جغرافیایی و API بازی را ارائه می‌دهد.
- **سمت کاربر:** فایل `index.html` پوستهٔ Mini App است و ماژول‌های JavaScript در پوشهٔ `static/` قرار دارند.
- **ذخیره‌سازی:** فایل `database.py` در صورت وجود `DATABASE_URL` از PostgreSQL استفاده می‌کند و SQLite را برای توسعهٔ محلی یا استقرار سبک نگه می‌دارد. مسیر SQLite با `DATA_DIR` و `DB_PATH` مستقل از ارائه‌دهنده تنظیم می‌شود.
- **پردازش پس‌زمینه:** حلقه‌های ناهمگام برنامه، پردازش‌های دوره‌ای اقتصاد و تجارت را اجرا می‌کنند.

### جریان درخواست و اجرای برنامه

۱. بازیکن ربات تلگرام را باز می‌کند و Mini App را اجرا می‌کند.  
۲. مرورگر دادهٔ راه‌اندازی Telegram WebApp را از طریق API بازی به سرور می‌فرستد.  
۳. سرور دادهٔ تلگرام را اعتبارسنجی و وضعیت ذخیره‌شدهٔ بازیکن را بازیابی می‌کند.  
۴. API اطلاعات موردنیاز Mini App را برمی‌گرداند و تغییرات بازی در سمت سرور پردازش می‌شوند.  
۵. اطلاعات بازیکنان، سیاست کشورها، فصل و تنظیمات از طریق لایهٔ دیتابیس ذخیره می‌شوند.  
۶. وظایف دوره‌ای برنامه، سامانه‌های زمان‌بندی‌شدهٔ بازی را مستقل از درخواست‌های مرورگر پردازش می‌کنند.

### اجزای اصلی

| مسیر | مسئولیت |
| --- | --- |
| `bot.py` | نقطهٔ ورود برنامه، handlerهای تلگرام، مسیرهای HTTP، عملیات API، احراز هویت و هماهنگی وظایف دوره‌ای |
| `database.py` | ذخیره‌سازی PostgreSQL/SQLite، ساختار دیتابیس، بازیکنان، تنظیمات، کاتالوگ کشورها، سیاست و سوابق فصل |
| `game_data.py` | داده‌های پایهٔ کشورها، جناح‌ها، ایدئولوژی‌ها، منابع و ساختمان‌ها |
| `country_profiles.py` | پروفایل آغازین کشورها و مقادیر پایهٔ روزانه |
| `government.py`، `regimes.py` | دولت، نهادهای سیاسی و قواعد نظام حکومتی |
| `national_focus.py`، `research.py` | مسیر تمرکز ملی و پیشرفت فناوری |
| `military_forces.py`، `military_extra.py` | فهرست تجهیزات و داده‌های نظامی |
| `trade.py` | مسیرهای تجارت بین‌المللی، پیشنهادها و وضعیت کاروان‌ها |
| `crises.py` | بحران‌های تاریخی و اثرات آن‌ها در بازی |
| `world_events.py` | رویدادهای بین‌المللی دوره‌ای، ثبت‌نام، امتیازدهی و پاداش |
| `static/` | JavaScript، CSS، پرچم‌ها، آیکون‌ها و منابع سمت کاربر |
| `index.html` | سند اصلی و نقطهٔ ورود رابط Mini App |

### مسیرهای اصلی HTTP

- `GET /` — ارائهٔ Mini App.
- `GET /health` — پاسخ سلامت سبک؛ عمداً دیتابیس را فراخوانی نمی‌کند.
- `GET /catalog` — کاتالوگ عمومی کشورها، جناح‌ها و ایدئولوژی‌ها.
- `GET /world_geo.json` — داده‌های جغرافیایی جهان.
- `GET /static/*` — فایل‌های ایستای رابط کاربری.
- `POST /api/{action}` و `OPTIONS /api/{action}` — عملیات API بازی و درخواست‌های preflight.
- `GET /flag/*`، `GET /revolution-leader/*`، `GET /intel-seal/*` — مسیرهای کمکی تصاویر و منابع.

نام عملیات API و قالب داده‌های ارسالی در `bot.py` پیاده‌سازی شده‌اند؛ هنگام تغییر قرارداد سمت کاربر و سرور، همان فایل مرجع است.

### مدل ذخیره‌سازی

ساختار دیتابیس با `database.init_db()` آماده می‌شود و جدول‌های فعلی عبارت‌اند از:

- `players` — شناسهٔ بازیکن، کشور انتخاب‌شده و وضعیت سریال‌شدهٔ بازیکن.
- `settings` — تنظیمات کلیدی مشترک مانند فصل و ساعت بازی.
- `country_catalog` — اطلاعات همگام‌شدهٔ کشورها.
- `country_politics` — وضعیت سیاسی ماندگار هر کشور.
- `season_history` — تاریخچهٔ رویدادهای مربوط به فصل.
- `audit_log` — سوابق عملیات مدیریتی و ثبت رخدادها.

ساختار منطقی در PostgreSQL و SQLite یکسان است. با تنظیم `DATABASE_URL`، PostgreSQL انتخاب می‌شود؛ در غیر این صورت مسیر SQLite به ترتیب از `DB_PATH`، `SQLITE_PATH`، `DATA_DIR`، متغیر قدیمی `RAILWAY_VOLUME_MOUNT_PATH` یا مسیر محلی انتخاب می‌شود. فایل `Dockerfile` نیز برای استقرار مستقل از ارائه‌دهنده فراهم شده است. اطلاعات اتصال واقعی را هرگز وارد مخزن نکنید.

### اصول توسعه

- قواعد اصلی بازی و تغییر وضعیت بازیکنان باید در سمت سرور باقی بمانند.
- وضعیت مرورگر فقط برای نمایش است و منبع معتبر پیشرفت بازیکن نیست.
- اطلاعات محرمانه باید در متغیرهای محیطی باشند؛ فایل `.env.example` صرفاً الگو است.
- هنگام تغییر دیتابیس، داده‌های موجود و سازگاری ساختار را حفظ کنید.
- برای تغییر محاسبات یا قواعد مستقل بازی، تست اضافه یا به‌روزرسانی کنید.
- پروژه در حال حاضر تک‌فرایندی است؛ حلقه‌های پس‌زمینه را نباید workerهای توزیع‌شده فرض کرد.

### اجرای بررسی‌های محلی

```bash
python -m pip install -r requirements.txt
python -m compileall -q .
python -m unittest discover -s tests -v
```
