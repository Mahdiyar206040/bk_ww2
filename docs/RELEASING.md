# Release Process | فرایند انتشار نسخه

This document defines the release checklist for Burnt Kingdoms.

این سند چک‌لیست انتشار نسخه‌های Burnt Kingdoms را مشخص می‌کند.

## 1. Prepare | آماده‌سازی

- Confirm the intended release scope and version.
- Review merged commits since the previous release.
- Update CHANGELOG.md: move completed items from Unreleased into a dated version section.
- Verify that README, architecture notes, environment-variable documentation, and known limitations remain accurate.
- Check that no secrets, local databases, player exports, or temporary files are included.

- دامنه و شمارهٔ نسخه را مشخص کنید.
- commitهای ادغام‌شده از انتشار قبلی را مرور کنید.
- موارد تکمیل‌شده را از بخش Unreleased به بخش نسخهٔ تاریخ‌دار در CHANGELOG.md منتقل کنید.
- صحت README، معماری، متغیرهای محیطی و محدودیت‌های شناخته‌شده را بررسی کنید.
- مطمئن شوید هیچ رمز، دیتابیس محلی، خروجی اطلاعات بازیکنان یا فایل موقت وارد انتشار نشده است.

## 2. Validate | اعتبارسنجی

- Confirm the latest GitHub Actions workflow on the target commit is successful.
- Confirm all seven CI jobs pass: Python compilation/unit tests, Ruff, JavaScript syntax, dependency audit, PostgreSQL persistence integration, Chromium-based Mini App browser smoke tests, and provider-neutral Docker image build.
- Confirm the Python test job includes the Mini App script-reference checks in tests/test_frontend_assets.py, and the browser job covers the mocked Telegram launch, country selection, claim flow, and waiting-phase lock.
- Review dependency-audit findings and resolve or explicitly document any accepted exception.
- Perform staging checks for Telegram authentication, channel membership, country selection, core country-management actions, and Mini App behavior inside Telegram.
- Verify that local JavaScript assets referenced by index.html load successfully; automated reference checks do not replace a real Telegram WebView smoke test.
- Verify database persistence with a disposable staging database. The /health endpoint is a process liveness check, not proof that the database is writable.
- Do not use production player data for local or staging tests.

- موفقیت آخرین اجرای GitHub Actions روی commit مقصد را بررسی کنید.
- موفقیت هر شش job شامل تست و کامپایل پایتون، Ruff، بررسی نحوی JavaScript، ممیزی وابستگی‌ها، یکپارچگی PostgreSQL و تست مرورگری Mini App را تأیید کنید.
- یافته‌های ممیزی وابستگی‌ها را بررسی و اصلاح یا استثناهای پذیرفته‌شده را مستند کنید.
- تست مرورگری از پل تلگرام شبیه‌سازی‌شده استفاده می‌کند و جایگزین بررسی واقعی احراز هویت تلگرام و رفتار WebView در محیط آزمایشی نیست.
- برای تست محلی یا آزمایشی از دادهٔ واقعی بازیکنان استفاده نکنید.

## 3. Version and tag | نسخه و Tag

Use Semantic Versioning:

- MAJOR.MINOR.PATCH
- Create the tag from the exact commit that passed validation.
- Use an annotated tag named vX.Y.Z.
- Do not move or reuse a published version tag.
- Keep the tag and release target commit identical.

از الگوی Semantic Versioning استفاده کنید:

- MAJOR.MINOR.PATCH
- Tag را دقیقاً روی commit تأییدشده ایجاد کنید.
- نام Tag را به شکل vX.Y.Z و از نوع annotated انتخاب کنید.
- Tag نسخهٔ منتشرشده را جابه‌جا یا دوباره استفاده نکنید.
- commit مقصد Tag و Release باید یکسان باشد.

## 4. Publish GitHub Release | انتشار در GitHub

- Push the annotated tag to GitHub. The guarded `.github/workflows/release.yml` workflow validates `VERSION`, checks for a matching `CHANGELOG.md` section, requires successful CI for the exact tagged commit, and then publishes the GitHub Release automatically.
- Review the generated release notes against the matching CHANGELOG.md section.
- Clearly label pre-release builds when they are not production-ready.
- Include migration, configuration, or deployment notes only when applicable.
- Do not attach database dumps, secrets, or private player data.

- Tag حاشیه‌نویسی‌شده را به GitHub ارسال کنید. Workflow محافظت‌شدهٔ `.github/workflows/release.yml` مقدار `VERSION` و بخش متناظر `CHANGELOG.md` را بررسی می‌کند، موفقیت CI روی همان commit را الزامی می‌کند و سپس GitHub Release را منتشر می‌کند.
- متن Release Notes تولیدشده را با بخش متناظر CHANGELOG.md تطبیق دهید.
- نسخه‌هایی را که برای محیط عملیاتی آماده نیستند، به‌وضوح Pre-release علامت بزنید.
- فقط در صورت نیاز، نکات مهاجرت، پیکربندی یا استقرار را اضافه کنید.
- فایل پشتیبان دیتابیس، رمزها یا اطلاعات خصوصی بازیکنان را ضمیمه نکنید.

## 5. After release | پس از انتشار

- Verify the release page and tag target.
- Confirm the repository's latest CI remains green.
- Update the README version badge or latest-release link if one is introduced.
- Add follow-up fixes to Unreleased for the next version.
- Deploy separately and only after the release has been validated for the intended environment.
- After deployment, verify the deployed commit, Telegram Mini App launch, one read-only state refresh, and one reversible test action in a controlled test account.
- If the application fails after deployment, roll back the application to the last known-good commit. Do not reset the season or restore a database backup as a routine application rollback.

- صفحهٔ Release و commit مقصد Tag را بررسی کنید.
- سبز بودن CI مخزن را تأیید کنید.
- در صورت اضافه‌شدن نشان نسخه یا لینک آخرین انتشار، README را به‌روزرسانی کنید.
- اصلاحات بعدی را در بخش Unreleased نسخهٔ آینده ثبت کنید.
- استقرار را جداگانه و فقط پس از اعتبارسنجی نسخه برای محیط موردنظر انجام دهید.

## Current release baseline | خط مبنای فعلی

The repository's first documented baseline is 0.1.0 (2026-12-23). A Git tag and published GitHub Release must be created only after the release checklist has been completed.

نخستین خط مبنای مستندشدهٔ مخزن 0.1.0 با تاریخ ۲۰۲۶-۱۲-۲۳ است. ایجاد Git Tag و انتشار رسمی GitHub Release باید پس از تکمیل چک‌لیست انتشار انجام شود.
