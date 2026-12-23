# Changelog | تاریخچهٔ تغییرات

All notable changes to Burnt Kingdoms are documented in this file.

تمام تغییرات مهم پروژهٔ Burnt Kingdoms در این فایل ثبت می‌شوند.

The format follows the principles of Keep a Changelog, and the project uses Semantic Versioning where applicable.

این فایل از ساختار Keep a Changelog پیروی می‌کند و نسخه‌ها تا حد امکان بر اساس Semantic Versioning شماره‌گذاری می‌شوند.

## Unreleased | در حال توسعه

### Added | افزوده‌شده
- Provider-neutral Docker deployment image and build-only container CI job.
- Provider-neutral SQLite volume configuration (`DATA_DIR` / `SQLITE_PATH`) with legacy Railway-volume compatibility and path-resolution tests.
- Generic staging deploy-webhook workflow with HTTPS hostname separation checks for staging versus production.
- Hosting/database portability guide covering PostgreSQL provider migration, SQLite migration limitations, staging isolation, and safe cutover.
- Canonical `VERSION` file and a guarded tag-triggered GitHub Release workflow that validates SemVer, changelog metadata, and exact-commit CI before publishing.
- Chromium-based Mini App browser smoke tests for the mocked Telegram launch, country-selection screen, country-claim UI flow, and waiting-phase lock; production APIs and player data are never contacted.
- A dedicated GitHub Actions browser-test job using a pinned Playwright runner.
- Read-only deployment smoke checks for the public health endpoint and country catalog.
- A manually triggered, staging-only Render deploy workflow gated on successful CI for the exact commit.
- Operational runbook for monitoring, PostgreSQL backup/restore drills, privacy-safe analytics, local load probing, and release safety.
- Bounded local-only read probe for the liveness endpoint and public catalog, with remote-host safeguards.
- Contribution guidelines and a documented release process.
- Bilingual release and versioning documentation.
- Gameplay balance and release audit covering economy, elections, diplomacy/trade, Mini App assets, and release validation.

### Changed | تغییرکرده
- The liveness endpoint now reports process uptime and whether a database URL is configured, without making database calls.
- Repository documentation now includes a changelog and contributor entry points.
- Project details now point to the current Mini App URL and explain that gameplay is launched through Telegram.

### Fixed | رفع‌شده
- Daily economy catch-up now preserves settlements beyond the 30-day per-pass safety limit instead of silently skipping the remaining backlog.
- Added regression tests for multi-pass economy catch-up and normalized, deterministic election poll shares.

## 0.1.0 - 2026-12-23

Initial documented project baseline. This entry records the state of the project at the first release-preparation milestone; it does not by itself mean that a GitHub Release has been published.

نخستین خط مبنای مستندشدهٔ پروژه. این بخش وضعیت پروژه را در نخستین مرحلهٔ آماده‌سازی انتشار ثبت می‌کند؛ ثبت این نسخه در فایل به‌تنهایی به معنای انتشار رسمی GitHub Release نیست.

### Added | افزوده‌شده
- Persistent multiplayer grand-strategy gameplay delivered through a Telegram Bot and Telegram Mini App.
- Country management, politics, government institutions, economy, banking, loans, diplomacy, intelligence, research, industry, and military-management systems.
- Historical crises, world events, competitions, rankings, and community integration.
- Bilingual README, project details, architecture documentation, and screenshot gallery.
- Proprietary bilingual All Rights Reserved notice.
- Automated regression tests covering selected core logic, economy actions, trade/crisis/regime behavior, and Telegram Web App authentication.
- GitHub Actions checks for Python compilation and tests, focused Ruff diagnostics, JavaScript syntax, and Python dependency auditing.

### Changed | تغییرکرده
- Improved economy building purchase controls with quantity selection, maximum-quantity actions, and live cost/treasury previews.
- Expanded government, parliament, diplomacy, trade, research, world-event, and intelligence interfaces and mechanics.
- Improved database connection resilience and application health/cache behavior.

### Fixed | رفع‌شده
- Corrected multiple economy purchase preview and JavaScript syntax issues.
- Fixed trade-expiry regression test persistence context.
- Added regression coverage for selected authentication and game-logic behaviors.

### Known limitations | محدودیت‌های شناخته‌شده
- The project includes military equipment, production, stockpile, and army-training management; it does not currently provide a complete battle simulation engine.
- Automated tests cover selected behaviors and do not replace end-to-end testing against Telegram, the production database, and the deployed Mini App.
- The application currently runs as a single Python process; background loops should not be assumed to be distributed workers.

---

## Versioning | نسخه‌بندی

- **MAJOR** (X.0.0): incompatible changes to documented interfaces, data formats, or major gameplay behavior.
- **MINOR** (0.X.0): backward-compatible features and substantial gameplay additions.
- **PATCH** (0.0.X): backward-compatible bug fixes, small corrections, and security fixes.

نسخهٔ اصلی برای تغییرات ناسازگار، نسخهٔ فرعی برای قابلیت‌های جدید سازگار و نسخهٔ اصلاحی برای رفع اشکال‌های سازگار افزایش می‌یابد.
