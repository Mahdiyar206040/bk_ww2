# Operations, Monitoring & Data Safety | عملیات، پایش و حفاظت از داده

This runbook describes safe operational checks for Burnt Kingdoms. It does not
authorize production database changes, season resets, or live load testing.

این راهنما بررسی‌های عملیاتی امن Burnt Kingdoms را توضیح می‌دهد. این سند مجوز
تغییر دیتابیس عملیاتی، بازنشانی سیزن یا تست فشار روی سرور زنده نیست.

## 1. Health and monitoring | سلامت و پایش

- `GET /health` is a **liveness** endpoint. It must remain independent of database
  calls so a database outage does not cause the host to restart a healthy process.
- The response includes process uptime and a boolean indicating whether
  `DATABASE_URL` is configured. `database_configured: true` does **not** mean
  that the database is reachable or writable.
- `GET /api/catalog` is a read-only application smoke check for public game
  metadata. It is not a player-authenticated gameplay test.
- Review hosting-provider service events, deploy history, and application logs after a
  deployment. Alert on repeated process restarts, uncaught exceptions, failed
  deployments, and sustained health-check failures.
- Never put bot tokens, database URLs, Telegram initData, user IDs, or player
  payloads in logs or monitoring labels.

- مسیر `/health` فقط زنده‌بودن فرایند را بررسی می‌کند و عمداً مستقل از دیتابیس است.
- فیلد `database_configured` فقط تنظیم‌شدن متغیر اتصال را نشان می‌دهد، نه دسترسی
  یا امکان نوشتن در دیتابیس.
- مسیر `/api/catalog` یک بررسی فقط‌خواندنی برای اطلاعات عمومی بازی است.
- پس از انتشار، رویدادها، تاریخچهٔ Deploy و گزارش‌های ارائه‌دهندهٔ هاست را بررسی کنید.
- رمزها، دادهٔ ورود تلگرام و اطلاعات بازیکنان نباید وارد گزارش‌ها شوند.

## 2. Read-only smoke check | بررسی سریع فقط‌خواندنی

Run after a staging deployment (or against a local server):

```bash
python scripts/smoke_check.py --base-url https://YOUR-STAGING-HOST.example --retries 30 --interval 10
```

The script checks only `/health` and `/api/catalog`. It does not authenticate as
a player or mutate game state. For local development, use
`http://127.0.0.1:8080`.

## 3. Backups and restore drills | پشتیبان‌گیری و تمرین بازیابی

Production PostgreSQL backups must be configured and verified in the database
provider's own backup/PITR controls. Do not assume a Render web-service backup
protects an external PostgreSQL database.

Minimum operational policy:
1. Confirm provider-managed automated backups or point-in-time recovery are
   enabled for the actual production database.
2. Keep a separate encrypted export before schema migrations or major releases.
3. Restrict backup access to authorized operators; never commit dumps to GitHub
   or attach them to issues, chat, or releases.
4. Verify each export with `pg_restore --list backup.dump` (custom format) and
   record its timestamp, size, and checksum in a private operations log.
5. Periodically restore a backup into a **separate disposable database** and run
   read-only integrity checks. Never test restore over the live database.
6. Define retention and deletion periods according to provider limits and the
   project's privacy obligations.

Example export on a secured operator machine, using the provider's approved
credential mechanism (for example a protected `.pgpass` file):

```bash
pg_dump --format=custom --no-owner --file=bk_ww2-YYYYMMDD.dump "$DATABASE_URL"
pg_restore --list bk_ww2-YYYYMMDD.dump
sha256sum bk_ww2-YYYYMMDD.dump
```

Restore drill target must be a newly created, isolated database:

```bash
createdb bk_ww2_restore_drill
pg_restore --no-owner --dbname=bk_ww2_restore_drill bk_ww2-YYYYMMDD.dump
```

The commands above are operator instructions only; no production backup or
restore was executed as part of this repository change.

## 4. Local performance probe | سنجش عملکرد محلی

```bash
python scripts/local_load_test.py --base-url http://127.0.0.1:8080 --concurrency 5 --duration 10
```

The probe sends GET requests only to `/health` and `/api/catalog`. It refuses
remote hosts, caps concurrency at 20, and caps runtime at 30 seconds. It is for
local development only; do not remove these safeguards to test production.

## 5. Privacy-safe gameplay analytics | تحلیل امن و تجمیعی بازی

Before adding persistent analytics, agree on retention and visibility. Prefer
aggregated daily counters rather than raw player histories. Useful candidates:
- active player count per day (aggregated, without usernames or Telegram IDs);
- country selection distribution and country vacancy rate;
- economy settlement success/failure counts and backlog age buckets;
- trade completion/expiry counts and aggregate volume bands;
- election participation and normalized party-share distributions;
- API latency/error-rate buckets by route template, not by player.

Do not collect message content, Telegram initData, usernames, exact player
balances linked to an account, or individual espionage/diplomacy histories for
analytics. Do not change gameplay formulas based on a small sample. Establish
a baseline over multiple seasons before balancing decisions.

این آمار باید تجمیعی باشد؛ نام کاربری، شناسهٔ تلگرام، محتوای پیام، دادهٔ ورود و
تاریخچهٔ خصوصی هر بازیکن برای تحلیل رفتاری ذخیره نشود. تغییر ضرایب بازی نیز باید
پس از مشاهدهٔ دادهٔ چند سیزن انجام شود.

## 6. Staging deployment | استقرار آزمایشی

The repository includes a manually triggered, provider-neutral GitHub Actions
workflow: `.github/workflows/staging-deploy.yml`. It triggers a protected HTTPS
deployment webhook and then runs read-only smoke checks.

To enable it:
1. Create a separate staging service/container on the hosting provider you
   choose, connected to this repository and the intended branch. A Docker-capable
   host can use the repository's `Dockerfile`.
2. Configure staging-only environment variables, a separate Telegram bot token,
   and a disposable staging database. Never point staging at production data or
   use the production bot token.
3. Add the staging-only HTTPS deploy webhook as the GitHub Environment secret
   `STAGING_DEPLOY_HOOK_URL` in the `staging` environment.
4. Configure the GitHub Environment named `staging`. Add required reviewers if
   manual approval is desired.
5. Run **Deploy staging (provider-neutral)** and provide both staging and
   current production HTTPS URLs. The workflow rejects identical hostnames,
   requires successful CI for the exact commit, triggers only the staging
   webhook, and polls the read-only smoke check.
6. Keep production deployment separate and manually controlled.

The workflow is intentionally manual. It does not run on pushes and does not
deploy to production. The hosting service, isolated staging database, staging
bot token, and webhook secret must be configured by an authorized account
operator. Provider-specific deployment integration can be changed without
rewriting the game application.

For provider and database migration instructions, see
[PORTABILITY_AND_MIGRATION.md](PORTABILITY_AND_MIGRATION.md).

## 7. Release and rollback | انتشار و بازگشت

- Require green CI and a successful staging smoke check before release.
- Create a version tag only from the exact validated commit.
- Deploy production separately after explicit release approval.
- If application code fails, roll back the application to the last known-good
  commit. Do not reset the season or restore a database backup as a routine
  code rollback.
- Database restore is a disaster-recovery action and must follow an incident
  review because it can discard newer player progress.
