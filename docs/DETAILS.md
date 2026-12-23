# Burnt Kingdoms: WW2 — Project Details
# جزئیات پروژهٔ برنت کینگدامز

<div align="center">

**Persistent Multiplayer Grand Strategy · Telegram Mini App**

*Build your nation. Shape the world.*

</div>

## 1. Project at a glance | معرفی سریع

**Burnt Kingdoms: WW2** is a persistent multiplayer grand-strategy game delivered through a Telegram Bot and Telegram Mini App. Players manage countries in a shared world, making interconnected political, economic, diplomatic, research, and military-management decisions.

**برنت کینگدامز** یک بازی راهبردی چندنفره و ماندگار در بستر ربات تلگرام و Telegram Mini App است. بازیکنان در جهانی مشترک کشورها را مدیریت می‌کنند و در حوزه‌های سیاست، اقتصاد، دیپلماسی، پژوهش و مدیریت نظامی تصمیم می‌گیرند.

| Attribute | Value |
|---|---|
| Project | Burnt Kingdoms: WW2 |
| Category | Multiplayer grand strategy |
| Platform | Telegram Bot + Telegram Mini App |
| Backend | Python |
| HTTP server | aiohttp |
| Telegram framework | aiogram 3 |
| Frontend | HTML, CSS, JavaScript |
| Database | PostgreSQL; SQLite local fallback |
| Hosting | Render |
| Scenario start | 1 January 1934 |
| Default game calendar | 2 real-world days per in-game year |
| License | All Rights Reserved |

## 2. Gameplay systems | سامانه‌های بازی

- **Country management:** country selection, national profiles, resources, buildings, and progression.
- **Politics and government:** ideologies, party popularity, political influence, government institutions, elections, and national focuses.
- **Economy:** treasury, income, taxation, food, satisfaction, banking, loans, production, and trade.
- **Diplomacy:** international factions, relations, embassies, agreements, and transfers.
- **Intelligence:** intelligence agencies, espionage missions, political influence operations, counter-intelligence, and detention records.
- **Research and industry:** time-based technology progression, equipment catalogues, factories, stockpiles, and army training.
- **World simulation:** historical crises, international events, competitions, rankings, and assistance systems.
- **Community integration:** Telegram announcements, membership checks, and player feedback.

**Implementation boundary:** military equipment, production, stockpiles, and training systems should not be mistaken for a complete battle simulation engine.

## 3. Technical architecture | معماری فنی

The current application is a single Python process hosting the Telegram bot and the aiohttp web server.

1. Telegram users launch the Mini App from the bot.
2. The browser sends Telegram Web App initialization data to the backend.
3. The backend validates Telegram-signed data and loads persistent player state.
4. Game actions are handled and validated server-side.
5. The database layer persists player, country-politics, season, and settings data.
6. Asynchronous application loops process recurring game and trade systems.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for component responsibilities, HTTP route groups, persistence notes, and development boundaries.

## 4. Main repository components | اجزای اصلی مخزن

| Component | Responsibility |
|---|---|
| `bot.py` | Application entry point, Telegram handlers, HTTP routes, API actions, authentication, recurring tasks |
| `database.py` | PostgreSQL/SQLite persistence and schema initialization |
| `game_data.py` | Country, faction, ideology, resource, and building catalogues |
| `country_profiles.py` | Starting country profiles |
| `government.py`, `regimes.py` | Government and political rules |
| `national_focus.py`, `research.py` | National focus and research progression |
| `military_forces.py`, `military_extra.py` | Military equipment data |
| `trade.py` | Trade routes, offers, and convoy state |
| `crises.py` | Historical crises |
| `world_events.py` | Recurring global events and competitions |
| `index.html` | Mini App entry document |
| `static/` | Browser-side JavaScript, CSS, and assets |
| `tests/` | Automated regression tests |
| `.github/workflows/ci.yml` | Continuous integration workflow |

## 5. Development and quality checks | توسعه و کنترل کیفیت

Run locally:

```bash
python -m pip install -r requirements.txt
python -m compileall -q .
python -m unittest discover -s tests -v
```

GitHub Actions runs syntax compilation and the automated test suite on pushes to `main`, pull requests targeting `main`, and manual workflow dispatches. These checks cover only the included tests; they are not a substitute for end-to-end testing against Telegram, the database, and the deployed Mini App.

## 6. Local setup | راه‌اندازی محلی

Requirements:
- Python 3.10+
- Telegram bot token
- HTTPS URL for Mini App testing
- PostgreSQL for production-like local testing (SQLite is available for lightweight local development)

```bash
git clone https://github.com/Mahdiyar206040/bk_ww2.git
cd bk_ww2
python -m venv .venv
```

Activate the virtual environment, install dependencies, copy `.env.example` to `.env`, configure your own environment values, and start:

```bash
pip install -r requirements.txt
python bot.py
```

Never commit bot tokens, database credentials, or other secrets.

## 7. Deployment | استقرار

The repository's application is hosted on Render:

- Mini App website: https://bk-ww2.onrender.com/ (the game is intended to be launched through the Telegram bot, not as a standalone browser game).
- Telegram bot: https://t.me/Burnt_Kingdoms_bot
- Source: https://github.com/Mahdiyar206040/bk_ww2

A release should be followed by deployment health checks, the `/health` endpoint, Telegram authentication checks, and key Mini App flow tests. A successful Git push alone does not establish that production is healthy.

## 8. Current scope and limitations | محدوده و محدودیت‌ها

- The project is actively developed; not every listed system should be assumed feature-complete.
- Military management features do not constitute a complete battle engine.
- Browser and Telegram policies may restrict automatic background audio.
- Some visual assets may depend on external sources.
- Database, authentication, economy, and political-system changes require end-to-end validation.
- The application currently uses a single-process architecture; background loops are not distributed workers.

## 9. Community, issues, and license | جامعه، مشکلات و مجوز

- Telegram channel: https://t.me/burnt_kingdoms
- Telegram community: https://t.me/bk_chatt
- Bug reports and feature requests: https://github.com/Mahdiyar206040/bk_ww2/issues

**License: All Rights Reserved.** The project source code, assets, designs, documentation, and related materials are proprietary. See [LICENSE](../LICENSE) for the full notice.

---

<div align="center">

**BURNT KINGDOMS: WW2**

*© 2026 · All Rights Reserved*

</div>
