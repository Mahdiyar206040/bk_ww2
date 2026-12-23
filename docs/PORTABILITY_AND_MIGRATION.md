# Hosting & Database Portability | جابه‌جایی هاست و دیتابیس

This project is kept independent of a single hosting or PostgreSQL vendor. The
application contract is environment variables plus a persistent PostgreSQL
database; the Docker image is provider-neutral.

این پروژه به یک شرکت هاست یا ارائه‌دهندهٔ PostgreSQL وابسته نیست. قرارداد اجرا
متغیرهای محیطی و یک دیتابیس PostgreSQL ماندگار است و تصویر Docker به ارائه‌دهنده
خاصی وابستگی ندارد.

## 1. Hosting portability | جابه‌جایی هاست

- `Dockerfile` is the standard deployment artifact. Any host that runs OCI/Docker
  containers can build or run it.
- The process listens on `PORT` (default `8080`).
- Set `BOT_TOKEN`, `WEBAPP_URL`, `DATABASE_URL`, and other required settings
  in the new host's secret/environment manager.
- The application is a **single process**. Keep one active production instance
  unless Telegram polling and recurring schedulers are separated into dedicated
  workers with distributed coordination. Multiple replicas now can duplicate
  bot polling and scheduled game ticks.
- If using SQLite, mount a durable writable volume and set `DATA_DIR` or
  `DB_PATH`. An ephemeral container filesystem is not safe for player data.
- The legacy `RAILWAY_VOLUME_MOUNT_PATH` remains supported; new deployments
  should use `DATA_DIR`.

The image contains neither production secrets nor a database. Inject
configuration at runtime.

## 2. Database portability | جابه‌جایی دیتابیس

PostgreSQL is selected solely by `DATABASE_URL`. The application uses psycopg
and does not depend on Aiven- or Render-specific database APIs. A compatible
managed PostgreSQL provider can replace the current provider without an
application-code rewrite, subject to version, SSL, connection-limit, and backup
compatibility.

Changing `DATABASE_URL` does **not** copy data. A new empty database would make
the game appear to have no saved players. Complete the migration below first.

## 3. PostgreSQL-to-PostgreSQL migration | مهاجرت بین دو PostgreSQL

Perform this only in a planned maintenance window with an authorized operator.
Never run a migration casually against the live database.

1. Create a new, empty PostgreSQL database with a compatible or newer supported
   major version. Keep its credentials private.
2. Test the destination with a disposable copy first.
3. Announce maintenance and stop writes: stop the production application/bot
   before the final export so player state cannot change during migration.
4. Export the old database from a secured operator machine:

```bash
pg_dump --format=custom --no-owner --no-acl --file=bk_ww2-migration.dump "$OLD_DATABASE_URL"
pg_restore --list bk_ww2-migration.dump
sha256sum bk_ww2-migration.dump
```

5. Restore into the **new empty destination**:

```bash
pg_restore --no-owner --no-acl --exit-on-error --dbname="$NEW_DATABASE_URL" bk_ww2-migration.dump
```

6. Compare row counts for `players`, `settings`, `country_catalog`,
   `country_politics`, `season_history`, and `audit_log` on both databases.
   Verify the season number and representative player records using an
   authorized, privacy-safe procedure.
7. Start a staging copy against the restored destination and verify persistence,
   country lookup, Telegram login with a **staging bot**, and read-only smoke
   checks. Never connect staging to production data or use the production bot
   token for staging.
8. For production cutover, keep the old database intact, update only the
   production `DATABASE_URL` secret on the new host, start one application
   instance, then verify health, Telegram Mini App login, and known test cases.
9. Keep the old database available and read-only until acceptance. Define a
   rollback decision before reopening writes; after new writes begin, simply
   switching back can lose newer changes and requires deliberate reconciliation.

Do not upload database dumps to GitHub, chat, or issue trackers. Encrypt and
restrict access to exports; securely delete temporary copies according to the
project's retention policy.

## 4. SQLite-to-PostgreSQL | مهاجرت از SQLite

`pg_dump` and `pg_restore` do not convert SQLite files into PostgreSQL. The
repository supports SQLite for local/lightweight use, but does not currently
provide an automated SQLite-to-PostgreSQL converter. If production data is in
SQLite, do not set `DATABASE_URL` and restart expecting records to appear.
First build and test a dedicated transactional import/export migration, validate
every table and player record, and retain the original SQLite file untouched
until acceptance.

## 5. Staging isolation checklist | جداسازی محیط آزمایشی

- Separate staging hostname and hosting service/container.
- Separate staging PostgreSQL database (empty/disposable) or isolated SQLite volume.
- Separate staging Telegram bot token and staging `WEBAPP_URL`.
- Separate secrets and access permissions; never reuse production credentials.
- Do not copy production player data into staging by default.
- Keep staging to one app instance while the bot and schedulers share one process.
- Confirm staging deploy hooks and smoke checks target only the staging hostname.

## 6. Provider-neutral staging workflow | گردش استقرار مستقل از ارائه‌دهنده

The manual GitHub Actions workflow `.github/workflows/staging-deploy.yml` uses a
generic HTTPS deployment webhook rather than a Render-specific hook.

Configure the GitHub Environment named `staging` with secret
`STAGING_DEPLOY_HOOK_URL`. The host must expose a protected HTTPS webhook that
triggers **only the staging service**. At dispatch time, supply both staging and
current production HTTPS URLs; the workflow rejects matching hostnames, requires
successful CI for the exact commit, triggers the staging webhook, then runs
read-only smoke checks.

If a future host has no deploy webhook, adapt only this workflow integration to
its deployment API/CLI; the application image, environment-variable contract,
and database migration procedure remain the same.
