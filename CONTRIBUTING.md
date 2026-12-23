# Contributing | راهنمای مشارکت

Thank you for your interest in improving Burnt Kingdoms.

از علاقه‌مندی شما به بهبود پروژهٔ Burnt Kingdoms سپاسگزاریم.

## Project status | وضعیت پروژه

Burnt Kingdoms is maintained as a proprietary project. The repository's LICENSE does not grant permission to copy, modify, redistribute, or create derivative works. Please obtain written permission from the rights holder before proposing or submitting code contributions intended for inclusion in the project.

پروژهٔ Burnt Kingdoms اختصاصی است. فایل LICENSE مجوزی برای کپی، تغییر، بازنشر یا ساخت آثار مشتق‌شده صادر نمی‌کند. پیش از ارسال تغییرات کدی برای ادغام در پروژه، اجازهٔ کتبی دارندهٔ حقوق را دریافت کنید.

Bug reports, reproducible issue descriptions, documentation feedback, and feature discussions are welcome, subject to project-maintainer review.

گزارش باگ، شرح قابل بازتولید مشکلات، بازخورد مستندات و پیشنهاد قابلیت‌ها با بررسی نگه‌دارندهٔ پروژه قابل طرح هستند.

## Before opening an issue | پیش از ثبت Issue

1. Search existing issues to avoid duplicates.
2. Use a clear, specific title.
3. Include steps to reproduce the issue.
4. Describe expected and actual behavior.
5. Include relevant logs, screenshots, environment details, and the affected commit when available.
6. Remove bot tokens, database URLs, passwords, Telegram identifiers, and other private information from reports.

۱. ابتدا Issueهای موجود را برای جلوگیری از ثبت مورد تکراری بررسی کنید.
۲. عنوانی روشن و مشخص انتخاب کنید.
۳. مراحل بازتولید مشکل را بنویسید.
۴. رفتار مورد انتظار و رفتار واقعی را توضیح دهید.
۵. در صورت امکان، گزارش‌ها، تصاویر، اطلاعات محیط و commit مرتبط را اضافه کنید.
۶. توکن ربات، نشانی دیتابیس، رمز عبور، شناسه‌های خصوصی تلگرام و سایر اطلاعات محرمانه را حذف کنید.

## Code contribution workflow | روند مشارکت کدی

Code contributions require prior written authorization.

مشارکت کدی به اجازهٔ کتبی قبلی نیاز دارد.

When authorized:

1. Start from the latest main branch.
2. Create a focused branch for one change.
3. Keep changes small and avoid unrelated refactoring.
4. Preserve existing game rules, database compatibility, and player data.
5. Add or update regression tests for changed behavior.
6. Run the checks listed below.
7. Describe the change, its motivation, test results, and any migration or deployment impact.

در صورت دریافت اجازه:

۱. کار را از آخرین وضعیت شاخهٔ main آغاز کنید.
۲. برای هر تغییر، شاخه‌ای مستقل و هدفمند بسازید.
۳. تغییرات را محدود نگه دارید و از بازآرایی نامرتبط خودداری کنید.
۴. قوانین فعلی بازی، سازگاری دیتابیس و اطلاعات بازیکنان را حفظ کنید.
۵. برای رفتار تغییرکرده، تست رگرسیون اضافه یا اصلاح کنید.
۶. بررسی‌های زیر را اجرا کنید.
۷. تغییر، دلیل آن، نتیجهٔ تست و اثر احتمالی بر مهاجرت یا استقرار را توضیح دهید.

## Local checks | بررسی‌های محلی

Use Python 3.11 to match the CI environment.

برای هماهنگی با CI از Python 3.11 استفاده کنید.

~~~bash
python -m pip install -r requirements.txt
python -m compileall -q .
python -m unittest discover -s tests -v
python -m pip install ruff
ruff check .
~~~

For frontend syntax checks, use Node.js 22:

برای بررسی نحوی JavaScript از Node.js 22 استفاده کنید:

~~~bash
find static -type f -name '*.js' -print0 | xargs -0 -r -n1 node --check
~~~

The CI workflow also runs pip-audit -r requirements.txt.

گردش‌کار CI همچنین دستور pip-audit -r requirements.txt را اجرا می‌کند.

## Security reports | گزارش‌های امنیتی

Do not publish exploitable vulnerabilities, credentials, or private player data in public issues. Avoid including live production secrets in logs or screenshots. Use a private disclosure route made available by the project maintainer.

آسیب‌پذیری قابل سوءاستفاده، اطلاعات ورود یا دادهٔ خصوصی بازیکنان را در Issue عمومی منتشر نکنید. اطلاعات محرمانهٔ محیط عملیاتی را در گزارش‌ها و تصاویر قرار ندهید. برای گزارش خصوصی از مسیر امنی که نگه‌دارندهٔ پروژه معرفی می‌کند استفاده کنید.

## Scope and review | دامنه و بررسی

A proposed change may be declined if it risks player data, breaks compatibility, expands scope without a clear design, or conflicts with the project's license and maintenance direction.

اگر تغییری اطلاعات بازیکنان را در معرض خطر قرار دهد، سازگاری را بشکند، بدون طراحی روشن دامنهٔ پروژه را گسترش دهد یا با مجوز و مسیر نگه‌داری پروژه ناسازگار باشد، ممکن است پذیرفته نشود.
