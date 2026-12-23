# Gameplay Balance and Release Audit | ممیزی تعادل بازی و آمادگی انتشار

Date: 2026-12-23  
Branch: `main`

این ممیزی پنج حوزهٔ کیفیت بازی را پوشش می‌دهد. هدف، پیدا کردن خطاهای قطعی و تثبیت رفتار موجود است؛ نه تغییر سلیقه‌ای ضرایب اقتصادی یا سیاسی در میانهٔ فصل.

## 1. Economy and resource balance | اقتصاد و منابع

- Daily settlement is keyed to the Tehran calendar day.
- Catch-up is deliberately bounded to 30 settlements per player per scheduler pass.
- A defect was found: after processing the 30-settlement safety batch, the code advanced `economy_day` directly to the current day. Any remaining backlog was silently discarded.
- The settlement cursor now advances only by the number of settlements actually processed. Remaining backlog is retained for the next scheduler pass.
- Regression coverage verifies a 31-day backlog is settled in batches of 30 and 1, and that a repeated same-day call does not pay twice.

No income, food-consumption, bank-interest, or building-cost values were changed. Those values require live-season telemetry and a defined target range before tuning.

## 2. Domestic politics and elections | سیاست داخلی و انتخابات

- Election polls use a deterministic seed for a given country, election state, and day.
- Poll shares are bounded and normalized within rounding tolerance.
- Election resolution advances the next election year and clears the previous campaign state.
- Congress seat allocation uses the largest-remainder method; existing regression coverage checks exact chamber totals.
- Existing government tests cover cabinet appointment costs, invalid roles, government transitions, elections, and legislature totals.

No party popularity or government starting values were reset or rewritten.

## 3. Diplomacy, factions, and trade | دیپلماسی، جناح‌ها و تجارت

- Existing trade regression tests cover route validation, freight rounding, expired offers, duplicate acceptance, delivery idempotency, missing recipients, and failed delivery preparation.
- Existing faction tests cover membership requests, leadership permissions, government eligibility, and faction actions.
- The audit retained the current rules and costs; no faction membership or player diplomacy state was modified.

## 4. Mini App experience | تجربهٔ Mini App

Automated checks verify:
- Local JavaScript references in `index.html` point to files that exist.
- Local script URLs include cache-busting versions.
- A script is not included more than once.
- Telegram Web App SDK is referenced.

These are static integration checks, not a substitute for testing on Telegram iOS, Android, and Desktop WebView. A user-confirmed successful launch is useful smoke-test evidence, but does not replace a device/browser matrix.

## 5. Release readiness | آمادگی انتشار

Before a production release:
- Confirm all CI jobs are green on the exact commit.
- Verify dependency audit findings.
- Test authentication, membership checks, country selection, and one reversible action using a dedicated test account.
- Verify persistence against a disposable staging database.
- Check Render deployment health and the Telegram Mini App launch after deployment.
- Keep production player data out of test runs; never reset the live season as a routine rollback.

## Scope and limitations | محدوده و محدودیت‌ها

- This audit does not claim that all countries are competitively balanced; that requires anonymized telemetry across multiple active seasons.
- No production database, player record, season state, or Render service was changed by this audit.
- No deployment was performed.
