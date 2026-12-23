<!--
  Burnt Kingdoms: WW2
  Bilingual project documentation (English / فارسی)
-->

<div align="center">

# ⚔️ BURNT KINGDOMS
### WORLD WAR II · GRAND STRATEGY · TELEGRAM MINI APP

**A persistent multiplayer grand-strategy experience set in an alternate path through the years 1934–1950.**

**یک تجربهٔ راهبردی چندنفره و ماندگار در بستر تلگرام، با محوریت مدیریت کشور در سال‌های ۱۹۳۴ تا ۱۹۵۰.**

<p>
  <a href="https://github.com/Mahdiyar206040/bk_ww2"><img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github" alt="GitHub Repository"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Platform-Telegram-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram">
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/License-All%20Rights%20Reserved-8B1E1E?style=for-the-badge" alt="All Rights Reserved">
</p>

<p>
  <a href="docs/DETAILS.md">Project Details / جزئیات پروژه</a> ·
  <a href="docs/ARCHITECTURE.md">Architecture / معماری</a> ·
  <a href="CHANGELOG.md">Changelog / تاریخچهٔ تغییرات</a> ·
  <a href="CONTRIBUTING.md">Contributing / مشارکت</a> ·
  <a href="docs/RELEASING.md">Release Process / فرایند انتشار</a> ·
  <a href="#-english">English</a> ·
  <a href="#-فارسی">فارسی</a> ·
  <a href="#-project-overview">Project Overview</a> ·
  <a href="#-راهاندازی-محلی">راه‌اندازی</a>
</p>

</div>

## 📸 Screenshots | تصاویر محیط بازی

<p align="center">نمایی از بخش‌های مختلف بازی · A glimpse into the game interface</p>

<table>
  <tr>
    <th align="center">🌍 World Chronicle<br>رویدادهای تاریخی</th>
    <th align="center">🏛️ Country Overview<br>مدیریت کشور</th>
    <th align="center">🤝 Faction Overview<br>نمای جناح‌ها</th>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="screenshots/world-chronicle.webp">
        <img src="screenshots/world-chronicle.webp" alt="World Chronicle" width="100%">
      </a>
    </td>
    <td align="center" width="33%">
      <a href="screenshots/country-overview.webp">
        <img src="screenshots/country-overview.webp" alt="Country Overview" width="100%">
      </a>
    </td>
    <td align="center" width="33%">
      <a href="screenshots/faction-overview.webp">
        <img src="screenshots/faction-overview.webp" alt="Faction Overview" width="100%">
      </a>
    </td>
  </tr>
</table>

<sub align="center">Click an image to open it at full resolution. · برای مشاهدهٔ تصویر با اندازهٔ کامل، روی آن کلیک کنید.</sub>

---

<a id="-english"></a>
# 🇬🇧 English

## Project Overview

**Burnt Kingdoms: WW2** is a persistent, multiplayer grand-strategy game delivered through a Telegram Bot and Telegram Mini App. Players take responsibility for a country and guide its development through interconnected political, economic, diplomatic, technological, and military-management systems.

The scenario begins on **1 January 1934**. Under the default game calendar, every **two real-world days represent one in-game year**. The project is designed around long-term decisions, shared world progression, and interaction between player-controlled countries.

> **Development note:** This repository documents the current implementation. Military equipment, production, and army organization systems are present, but a complete real-time or turn-based battle engine is not currently implemented.

## ✦ Core Systems

<table>
<tr>
<td width="50%" valign="top">

### 🏛️ Country & Politics
- Country selection and seasonal progression
- Government and political ideology
- Party popularity and political influence
- Government, cabinet, elections, and parliament
- National focus paths

</td>
<td width="50%" valign="top">

### 💰 Economy & Development
- Treasury, daily income, and political power
- Taxation, food, and public satisfaction
- Banks, deposits, and loans
- Resource extraction and production
- Economic and public-service buildings

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🌐 Diplomacy & Intelligence
- International factions and relations
- Embassies, agreements, and money transfers
- Intelligence agencies and espionage missions
- Political influence operations
- Counter-intelligence and detention records

</td>
<td width="50%" valign="top">

### ⚙️ Research & Industry
- Time-based research and technology unlocks
- National focus rewards
- Military equipment catalogue
- Country-specific production facilities
- Equipment stockpiles and army training

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🌍 World Simulation
- Historical crises and disasters
- International assistance
- Scheduled global competitions
- Country rankings and performance indicators

</td>
<td width="50%" valign="top">

### 📣 Community Features
- Official country statements
- Announcements through Telegram
- Player feedback and issue reporting
- Membership verification for official channels

</td>
</tr>
</table>

## 🧭 Game Flow

| Phase | Description |
|---|---|
| **Waiting** | Players can enter while country selection is not yet open. |
| **Country Selection** | Players select an available country. |
| **Season Live** | The main country-management systems become available. |

The server validates country availability and assigns the selected country to the player's Telegram profile.

## 🧱 Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python |
| Telegram integration | aiogram 3 |
| HTTP server & API | aiohttp |
| Frontend | HTML, CSS, JavaScript |
| Database | PostgreSQL, SQLite for local development |
| PostgreSQL driver | psycopg 3 |
| Configuration | python-dotenv |
| Container / hosting | Docker-compatible hosts (current public deployment: Render) |
| Mini App platform | Telegram Web Apps |

## 🗂️ Repository Structure

| Path | Responsibility |
|---|---|
| `bot.py` | Application entry point, Telegram bot, web server, API, authentication, and season coordination |
| `database.py` | Database access and persistence |
| `game_data.py` | Country catalogue, leaders, flags, governments, resources, and buildings |
| `country_profiles.py` | Initial country profiles and growth parameters |
| `government.py` | Government, cabinet, elections, parliament, and laws |
| `crises.py` | Historical crises and response mechanics |
| `national_focus.py` | National focus trees and rewards |
| `research.py` | Research system and game-time progression |
| `military_forces.py` | Military equipment catalogue and production data |
| `military_extra.py` | Additional shared military equipment data |
| `world_events.py` | Global events, competitions, registration, and results |
| `trade.py` | Trade-related game logic |
| `regimes.py` | Government and regime-related mechanics |
| `index.html` | Telegram Mini App interface |
| `static/` | Frontend assets and static resources |
| `world_geo.json` | Geographic data used by the world map |
| `trade_geo.json` | Geographic data used by trade features |
| `requirements.txt` | Python dependencies |
| `VERSION` | Canonical Semantic Versioning project version |
| `docs/ARCHITECTURE.md` | Bilingual architecture and system-flow documentation |
| `tests/` | Automated regression tests for core game logic |
| `.github/workflows/ci.yml` | GitHub Actions continuous integration workflow |
| `.env.example` | Environment-variable template |
| `LICENSE` | Proprietary rights notice |

## 🚀 Run Locally

### Requirements

- Python **3.10 or newer**
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- An HTTPS URL for Telegram Mini App testing
- PostgreSQL for a production-like local setup (SQLite can be used for lightweight development)

### 1. Clone the repository

```bash
git clone https://github.com/Mahdiyar206040/bk_ww2.git
cd bk_ww2
```

### 2. Create a virtual environment

**Windows PowerShell**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and set your own values:

```bash
cp .env.example .env
```

| Variable | Purpose |
|---|---|
| `BOT_TOKEN` | Telegram bot token |
| `WEBAPP_URL` | Public HTTPS URL of the Mini App |
| `ADMINS` | Comma-separated Telegram numeric user IDs |
| `PORT` | HTTP server port (default: `8080`) |
| `ANNOUNCE_CHANNEL` | Optional Telegram announcement destination |
| `BACKGROUND_MUSIC_URL` | Optional background music URL |
| `DATABASE_URL` | PostgreSQL connection string |
| `DB_PATH` | Optional explicit SQLite database path |
| `DATA_DIR` | Persistent writable directory for SQLite when using a mounted volume |
| `SQLITE_PATH` | Optional alias for an explicit SQLite database path |
| `GAME_DAYS_PER_YEAR` | Real days per in-game year (default: `2`) |

Only configure secrets in your local `.env` file or hosting-provider environment settings. **Never commit real bot tokens, database URLs, or administrator IDs.**

### 4. Start the application

```bash
python bot.py
```

The application starts its web service using the configured port. Telegram polling is enabled when a valid bot token is configured.

## 🧰 Development & Automated Checks

Architecture and system-flow documentation is available in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (English / فارسی). Operational monitoring, backup/restore drills, privacy-safe analytics guidance, local load probing, and staging deployment are documented in [docs/OPERATIONS.md](docs/OPERATIONS.md). Provider-neutral Docker deployment and PostgreSQL migration steps are documented in [docs/PORTABILITY_AND_MIGRATION.md](docs/PORTABILITY_AND_MIGRATION.md).

Run the automated checks locally:

```bash
python -m compileall -q .
python -m unittest discover -s tests -v

# Read-only post-deployment check (staging or local)
python scripts/smoke_check.py --base-url https://YOUR-STAGING-HOST.example
```

The current documented baseline is **v0.1.0** (`VERSION`). GitHub Actions runs seven independent checks on pushes to `main`, pull requests targeting `main`, and manual workflow dispatches: Python tests, Ruff, JavaScript syntax, dependency audit, PostgreSQL integration, Chromium-based Mini App browser smoke tests, and a Docker image build (without publishing). The browser tests use a mocked Telegram bridge and isolated API responses to exercise country selection and claim UI without contacting production or changing player data. They do not replace a real Telegram WebView test.

## 🔐 Authentication & Data

- The Mini App sends Telegram Web App `initData` to the backend.
- The backend validates Telegram's signed data before accepting authenticated game operations.
- Official community membership is checked by the application.
- Important game operations and resource changes are validated server-side.
- When `DATABASE_URL` is configured, PostgreSQL is used; SQLite is available as a local-development fallback.

Required community spaces:
- [Burnt Kingdoms — Telegram Channel](https://t.me/burnt_kingdoms)
- [Burnt Kingdoms — Community Chat](https://t.me/bk_chatt)

## 🌐 Deployment

The project can be deployed as a Python service or through the provider-neutral `Dockerfile` on any Docker/OCI-capable host. The current public deployment is hosted on **Render**, but the application is not tied to it:

- **Website / Mini App:** [bk-ww2.onrender.com](https://bk-ww2.onrender.com)
- **Access requirement:** The game must be opened from its Telegram bot as a Telegram Mini App. Opening the website URL directly in a regular browser will not start the game session.
- **Bot entry point:** [Burnt Kingdoms on Telegram](https://t.me/Burntkingdoms_bot)
- **Source code:** [GitHub repository](https://github.com/Mahdiyar206040/bk_ww2)

To move to another host, build the Docker image, configure the same environment variables, attach a persistent volume if using SQLite, and use the migration runbook before changing the production database provider. Do not point the new host at an empty database and assume player data will follow.\n\nA typical release workflow:

1. Commit and push changes to the deployment branch.
2. Allow the hosting platform to build and deploy the new revision.
3. Confirm that the deployment is healthy.
4. Check the `/health` endpoint.
5. Test Telegram authentication and key Mini App flows.

A successful Git push does not by itself prove that the deployed application is working correctly. Version tags matching `vX.Y.Z` are published through the guarded GitHub Release workflow only after the exact tagged commit has a successful CI run.

## 🧪 Current Implementation Notes

Burnt Kingdoms is an actively developed project. The repository includes the systems listed above, but not every system should be interpreted as feature-complete. In particular:

- Military equipment, factories, stockpiles, and training are not equivalent to a complete battle simulation.
- Telegram and browser policies may restrict automatic background audio playback.
- Some visual assets may rely on external sources.
- Database, authentication, economy, and political-system changes require end-to-end testing.

## 🐛 Issues & Feedback

For bug reports and feature discussions, use the repository's [Issues](https://github.com/Mahdiyar206040/bk_ww2/issues).

A useful report should include:
- The affected screen or system
- The selected country and season phase
- Steps to reproduce the issue
- Expected and actual behavior
- Relevant error messages (without secrets or personal data)

## 📜 License

**All Rights Reserved.** The source code, assets, designs, documentation, and related materials are proprietary. No permission is granted to use, copy, modify, or distribute the project without prior written permission, except where applicable law provides otherwise.

See the [LICENSE](LICENSE) file.

---

<a id="-فارسی"></a>
# 🇮🇷 فارسی

## معرفی پروژه

**Burnt Kingdoms: WW2** یک بازی راهبردی چندنفره و ماندگار است که از طریق ربات تلگرام و **Telegram Mini App** اجرا می‌شود. هر بازیکن مدیریت یک کشور را بر عهده می‌گیرد و با تصمیم‌گیری در حوزه‌های سیاست داخلی، اقتصاد، دیپلماسی، پژوهش و مدیریت نظامی برای توسعهٔ کشور خود تلاش می‌کند.

سناریوی بازی از **۱ ژانویهٔ ۱۹۳۴** آغاز می‌شود. در تقویم پیش‌فرض، هر **دو روز واقعی معادل یک سال درون‌بازی** است. تصمیم‌های بازیکنان در یک جهان مشترک بر روند توسعه و روابط کشورها اثر می‌گذارند.

> **وضعیت توسعه:** این مستندات بر اساس پیاده‌سازی فعلی مخزن نوشته شده‌اند. سامانه‌های تجهیزات، تولید و سازمان‌دهی ارتش وجود دارند؛ اما موتور کامل اجرای نبرد هنوز پیاده‌سازی نشده است.

## ✦ سامانه‌های اصلی

<table>
<tr>
<td width="50%" valign="top">

### 🏛️ کشور و سیاست
- انتخاب کشور و چرخهٔ سیزن
- حکومت و گرایش سیاسی
- محبوبیت احزاب و نفوذ سیاسی
- دولت، کابینه، انتخابات و پارلمان
- مسیرهای تمرکز ملی

</td>
<td width="50%" valign="top">

### 💰 اقتصاد و توسعه
- خزانه، درآمد روزانه و قدرت سیاسی
- مالیات، غذا و رضایت عمومی
- بانک، سپرده و وام
- استخراج و تولید منابع
- ساختمان‌های اقتصادی و خدماتی

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🌐 دیپلماسی و اطلاعات
- جناح‌ها و روابط بین‌المللی
- سفارت، پیمان و انتقال پول
- سازمان اطلاعات و مأموریت‌های جاسوسی
- عملیات نفوذ سیاسی
- ضد اطلاعات و پرونده‌های بازداشت

</td>
<td width="50%" valign="top">

### ⚙️ پژوهش و صنعت
- پژوهش زمان‌دار و آزادسازی فناوری
- پاداش‌های تمرکز ملی
- کاتالوگ تجهیزات نظامی
- کارخانه‌ها و تولید اختصاصی
- انبار تجهیزات و آموزش ارتش

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🌍 شبیه‌سازی جهان
- بحران‌ها و بلایای تاریخی
- کمک‌های بین‌المللی
- رقابت‌ها و رویدادهای زمان‌بندی‌شده
- رتبه‌بندی و شاخص‌های عملکرد کشورها

</td>
<td width="50%" valign="top">

### 📣 ارتباط با جامعه
- انتشار بیانیه‌های رسمی کشورها
- اعلان‌ها از طریق تلگرام
- دریافت بازخورد و گزارش مشکلات
- بررسی عضویت در کانال‌ها و گروه‌های رسمی

</td>
</tr>
</table>

## 🧭 روند اجرای سیزن

| مرحله | توضیح |
|---|---|
| **اتاق انتظار** | بازیکنان می‌توانند وارد شوند؛ انتخاب کشور هنوز فعال نیست. |
| **انتخاب کشور** | بازیکنان از میان کشورهای آزاد، کشور خود را انتخاب می‌کنند. |
| **شروع سیزن** | سامانه‌های اصلی مدیریت کشور فعال می‌شوند. |

سرور آزادبودن کشور و اعتبار حساب تلگرام را بررسی می‌کند و سپس کشور انتخاب‌شده را به پروفایل بازیکن اختصاص می‌دهد.

## 🧱 فناوری‌های استفاده‌شده

| لایه | فناوری |
|---|---|
| بک‌اند | Python |
| اتصال به تلگرام | aiogram 3 |
| وب‌سرور و API | aiohttp |
| فرانت‌اند | HTML، CSS و JavaScript |
| پایگاه داده | PostgreSQL و SQLite برای توسعهٔ محلی |
| درایور PostgreSQL | psycopg 3 |
| تنظیمات محیطی | python-dotenv |
| میزبانی | Render |
| بستر Mini App | Telegram Web Apps |

## 🗂️ ساختار مخزن

| مسیر | مسئولیت |
|---|---|
| `bot.py` | نقطهٔ ورود برنامه، ربات تلگرام، وب‌سرور، API، احراز هویت و هماهنگی سیزن |
| `database.py` | دسترسی به پایگاه داده و ذخیره‌سازی |
| `game_data.py` | کاتالوگ کشورها، رهبران، پرچم‌ها، حکومت‌ها، منابع و ساختمان‌ها |
| `country_profiles.py` | پروفایل اولیهٔ کشورها و پارامترهای رشد |
| `government.py` | دولت، کابینه، انتخابات، پارلمان و قوانین |
| `crises.py` | بحران‌های تاریخی و سازوکار پاسخ به آن‌ها |
| `national_focus.py` | درخت تمرکز ملی و پاداش‌ها |
| `research.py` | پژوهش و پیشرفت زمان بازی |
| `military_forces.py` | کاتالوگ تجهیزات و داده‌های تولید نظامی |
| `military_extra.py` | داده‌های تکمیلی تجهیزات نظامی |
| `world_events.py` | رویدادهای جهانی، رقابت‌ها، ثبت‌نام و نتایج |
| `trade.py` | منطق مرتبط با تجارت |
| `regimes.py` | سازوکارهای حکومت و رژیم سیاسی |
| `index.html` | رابط کاربری Telegram Mini App |
| `static/` | فایل‌های ثابت و منابع رابط کاربری |
| `world_geo.json` | داده‌های جغرافیایی نقشهٔ جهان |
| `trade_geo.json` | داده‌های جغرافیایی بخش تجارت |
| `requirements.txt` | وابستگی‌های Python |
| `.env.example` | الگوی متغیرهای محیطی |
| `LICENSE` | اعلامیهٔ حقوق اختصاصی پروژه |

## 🚀 اجرای محلی

### پیش‌نیازها

- Python نسخهٔ **۳.۱۰ یا بالاتر**
- توکن ربات تلگرام از [@BotFather](https://t.me/BotFather)
- نشانی HTTPS برای آزمایش Telegram Mini App
- PostgreSQL برای محیط محلی نزدیک به تولید (برای توسعهٔ سبک می‌توان از SQLite استفاده کرد)

### ۱. دریافت مخزن

```bash
git clone https://github.com/Mahdiyar206040/bk_ww2.git
cd bk_ww2
```

### ۲. ساخت محیط مجازی

**Windows PowerShell**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### ۳. تنظیم متغیرهای محیطی

از فایل `.env.example` یک کپی با نام `.env` بسازید و مقادیر خودتان را در آن قرار دهید:

```bash
cp .env.example .env
```

| متغیر | کاربرد |
|---|---|
| `BOT_TOKEN` | توکن ربات تلگرام |
| `WEBAPP_URL` | نشانی HTTPS برنامه |
| `ADMINS` | شناسه‌های عددی مدیران، جداشده با کاما |
| `PORT` | پورت وب‌سرور (پیش‌فرض: `8080`) |
| `ANNOUNCE_CHANNEL` | مقصد اختیاری اعلان‌های تلگرام |
| `BACKGROUND_MUSIC_URL` | نشانی اختیاری موسیقی پس‌زمینه |
| `DATABASE_URL` | رشتهٔ اتصال PostgreSQL |
| `DB_PATH` | مسیر اختیاری پایگاه دادهٔ SQLite |
| `GAME_DAYS_PER_YEAR` | تعداد روز واقعی برای هر سال بازی (پیش‌فرض: `2`) |

اطلاعات محرمانه را فقط در فایل محلی `.env` یا تنظیمات محیطی سرویس میزبانی قرار دهید. **توکن ربات، نشانی پایگاه داده و شناسه‌های مدیران را در Git ثبت نکنید.**

### ۴. اجرای برنامه

```bash
python bot.py
```

برنامه وب‌سرور را با پورتی که از محیط دریافت می‌کند اجرا می‌کند. در صورت تنظیم توکن معتبر، دریافت به‌روزرسانی‌های ربات تلگرام نیز فعال می‌شود.

## 🧰 مستندات توسعه و بررسی خودکار

مستندات معماری و جریان اجرای سامانه در [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (انگلیسی / فارسی) قرار دارد.

برای اجرای بررسی‌ها در محیط محلی:

```bash
python -m compileall -q .
python -m unittest discover -s tests -v
```

GitHub Actions همین بررسی‌های کامپایل و تست را هنگام Push به `main`، ایجاد Pull Request به مقصد `main` و اجرای دستی Workflow انجام می‌دهد. موفقیت این بررسی‌ها فقط صحت نحوی و تست‌های پوشش‌داده‌شده را تأیید می‌کند و جایگزین تست سرتاسری تلگرام، دیتابیس یا Mini App مستقرشده نیست.

## 🔐 احراز هویت و داده‌ها

- Mini App دادهٔ `initData` تلگرام را به بک‌اند ارسال می‌کند.
- بک‌اند امضای دادهٔ تلگرام را پیش از پذیرش عملیات احراز هویت‌شده بررسی می‌کند.
- عضویت در فضاهای رسمی جامعه توسط برنامه بررسی می‌شود.
- عملیات مهم بازی و تغییر منابع در سمت سرور اعتبارسنجی می‌شوند.
- در صورت تنظیم `DATABASE_URL` از PostgreSQL استفاده می‌شود؛ SQLite گزینهٔ جایگزین برای توسعهٔ محلی است.

فضاهای رسمی موردنیاز:
- [کانال تلگرام Burnt Kingdoms](https://t.me/burnt_kingdoms)
- [گروه گفت‌وگوی Burnt Kingdoms](https://t.me/bk_chatt)

## 🌐 استقرار و انتشار

پروژه به‌صورت یک سرویس Python قابل استقرار است. نسخهٔ فعلی مخزن روی **Render** میزبانی می‌شود:

- **وب‌سایت / مینی‌اپ:** [bk-ww2.onrender.com](https://bk-ww2.onrender.com)
- **شرط دسترسی:** بازی فقط زمانی اجرا می‌شود که از طریق ربات تلگرام و به‌صورت Telegram Mini App باز شود. بازکردن مستقیم لینک در مرورگر معمولی، نشست بازی را راه‌اندازی نمی‌کند.
- **ورود از طریق ربات:** [Burnt Kingdoms در تلگرام](https://t.me/Burntkingdoms_bot)
- **کد منبع:** [مخزن GitHub](https://github.com/Mahdiyar206040/bk_ww2)

روند معمول انتشار:

1. تغییرات را Commit کرده و به شاخهٔ متصل به سرویس Push کنید.
2. اجازه دهید پلتفرم میزبانی نسخهٔ جدید را Build و Deploy کند.
3. سلامت Deployment را بررسی کنید.
4. مسیر `/health` را آزمایش کنید.
5. ورود تلگرام و جریان‌های اصلی Mini App را بررسی کنید.

موفقیت Push در GitHub به‌تنهایی به معنی سالم‌بودن نسخهٔ مستقرشده نیست.

## 🧪 وضعیت فعلی پیاده‌سازی

Burnt Kingdoms پروژه‌ای در حال توسعه است. سامانه‌های معرفی‌شده در مخزن وجود دارند، اما وجود یک سامانه لزوماً به معنی تکمیل تمام جنبه‌های آن نیست. نکات مهم:

- تجهیزات نظامی، کارخانه‌ها، انبار و آموزش یگان به معنی وجود شبیه‌ساز کامل نبرد نیستند.
- سیاست‌های تلگرام و مرورگر ممکن است پخش خودکار موسیقی پس‌زمینه را محدود کنند.
- برخی تصاویر و منابع بصری ممکن است از سرویس‌های خارجی دریافت شوند.
- تغییرات پایگاه داده، احراز هویت، اقتصاد و سیاست داخلی به آزمایش سرتاسری نیاز دارند.

## 🐛 گزارش باگ و بازخورد

برای گزارش مشکل یا پیشنهاد قابلیت، از بخش [Issues](https://github.com/Mahdiyar206040/bk_ww2/issues) استفاده کنید.

یک گزارش مفید بهتر است شامل این موارد باشد:
- صفحه یا سامانهٔ درگیر
- کشور انتخاب‌شده و مرحلهٔ سیزن
- مراحل بازتولید مشکل
- نتیجهٔ مورد انتظار و نتیجهٔ واقعی
- پیام خطای مرتبط (بدون اطلاعات محرمانه یا دادهٔ شخصی)

## 📜 مجوز

**All Rights Reserved — تمام حقوق محفوظ است.** کد منبع، فایل‌های رسانه‌ای، طراحی‌ها، مستندات و سایر اجزای مرتبط با پروژه اختصاصی هستند. استفاده، کپی، تغییر یا بازنشر پروژه بدون اجازهٔ کتبی قبلی مجاز نیست؛ مگر در مواردی که قوانین لازم‌الاجرا صراحتاً اجازه دهند.

متن کامل در فایل [LICENSE](LICENSE) قرار دارد.

---

<div align="center">

**BURNT KINGDOMS: WW2**

*Build your nation. Shape the world.*

*کشورت را بساز؛ مسیر جهان را تغییر بده.*

[Repository](https://github.com/Mahdiyar206040/bk_ww2) · [Issues](https://github.com/Mahdiyar206040/bk_ww2/issues)

<sub>© 2026 Burnt Kingdoms. All Rights Reserved.</sub>

</div>
