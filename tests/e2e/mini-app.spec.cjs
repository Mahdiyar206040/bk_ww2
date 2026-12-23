const { test, expect } = require("@playwright/test");

const BASE_URL = "http://127.0.0.1:8765";

async function installTelegramBridge(page) {
  await page.route("https://telegram.org/js/telegram-web-app.js", route =>
    route.fulfill({
      status: 200,
      contentType: "application/javascript",
      body: `
        window.Telegram = {
          WebApp: {
            initData: "query_id=e2e-test&user=%7B%22id%22%3A123456%7D&hash=e2e-mock",
            initDataUnsafe: { user: { id: 123456 } },
            ready() {},
            expand() {},
            enableClosingConfirmation() {},
            close() {},
            MainButton: { show() {}, hide() {}, setText() {}, onClick() {} },
            BackButton: { show() {}, hide() {}, onClick() {} },
            HapticFeedback: { impactOccurred() {}, notificationOccurred() {} }
          }
        };
      `,
    })
  );
  await page.route("**/api/catalog", route =>
    route.fulfill({ status: 503, contentType: "application/json", body: JSON.stringify({ error: "catalog fallback test" }) })
  );
  await page.route("**/health", route =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ status: "ok", app: "bk_ww2", season: "pick" }),
    })
  );
  await page.route("**/*.ogg", route => route.fulfill({ status: 204, body: "" }));
}

test("country selection and claim flow works with a mocked Telegram session", async ({ page }) => {
  let claimedCountry = null;

  await installTelegramBridge(page);

  await page.route("**/api/state", route =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        s: {
          season: "pick",
          p: null,
          taken: [],
          owners: {},
          active_countries: [],
          membership: { ok: true, missing: [], channels: [] },
        },
      }),
    })
  );

  await page.route("**/api/claim", async route => {
    const payload = route.request().postDataJSON();
    claimedCountry = payload.country;
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        ok: true,
        s: {
          season: "pick",
          p: { c: payload.country },
          taken: [payload.country],
          owners: {},
          active_countries: [],
        },
      }),
    });
  });

  await page.goto(BASE_URL, { waitUntil: "domcontentloaded" });
  await expect(page.locator("#section-selection")).toBeVisible();
  await expect(page.locator(".claim-btn").first()).toBeVisible();

  await page.locator(".claim-btn").first().click();
  await expect(page.locator("#claim-modal")).toBeVisible();
  await page.locator("#btn-confirm-claim").click();

  await expect.poll(() => claimedCountry).not.toBeNull();
  await expect(page.locator("#section-waiting-room")).toBeVisible();
  await expect(page.locator("#season-screen-title")).toHaveText("کشور شما ثبت شد");
});

test("country selection stays closed while the season is waiting", async ({ page }) => {
  await installTelegramBridge(page);
  await page.route("**/api/state", route =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        s: {
          season: "wait",
          p: null,
          taken: [],
          owners: {},
          active_countries: [],
          membership: { ok: true, missing: [], channels: [] },
        },
      }),
    })
  );

  await page.goto(BASE_URL, { waitUntil: "domcontentloaded" });
  await expect(page.locator("#section-waiting-room")).toBeVisible();
  await expect(page.locator("#season-screen-title")).toHaveText("سیزن هنوز شروع نشده است");
  await expect(page.locator("#section-selection")).toBeHidden();
  await expect(page.locator(".claim-btn")).toHaveCount(0);
});
