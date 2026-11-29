import { expect, test } from "@playwright/test";

test("packaged app exposes valid desktop install metadata @packaged", async ({ browserName, context, page }) => {
  await page.goto("/");
  await expect(page.locator('link[rel="manifest"]')).toHaveAttribute("href", "/manifest.webmanifest");
  const response = await context.request.get("/manifest.webmanifest");
  expect(response.ok()).toBe(true);
  expect(response.headers()["content-type"]).toContain("application/manifest+json");
  expect(await response.json()).toMatchObject({
    id: "/",
    start_url: "/",
    scope: "/",
    display: "standalone",
    icons: [192, 512].map((size) => ({ src: `/icons/icon-${size}.png`, sizes: `${size}x${size}`, type: "image/png" })),
  });
  const iconSizes = await page.evaluate(async () => Promise.all([192, 512].map(async (size) => {
    const icon = await createImageBitmap(await (await fetch(`/icons/icon-${size}.png`)).blob());
    const dimensions = [icon.width, icon.height];
    icon.close();
    return dimensions;
  })));
  expect(iconSizes).toEqual([[192, 192], [512, 512]]);
  if (browserName === "chromium" && test.info().project.name === "desktop-chromium") {
    const cdp = await context.newCDPSession(page);
    try {
      expect((await cdp.send("Page.getInstallabilityErrors")).installabilityErrors).toEqual([]);
    } finally {
      await cdp.detach();
    }
  }
});

test("packaged app shows an offline notice without serving cached API data @packaged", async ({ context, page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "發明構想" })).toBeVisible();
  await expect(page.getByRole("button", { name: "登入工作台" })).toBeVisible();
  await page.getByRole("button", { name: "App 產品研究", exact: true }).click();
  await expect(page.getByLabel("App 產品構想", { exact: true })).toBeVisible();
  await expect.poll(() => page.evaluate(() => navigator.serviceWorker.controller?.state)).toBe("activated");

  const apiPath = "/api/v1/corpus/status";
  const apiResponse = page.waitForResponse((response) => response.url() === new URL(apiPath, page.url()).href);
  const onlineStatus = await page.evaluate(async (path) => (await fetch(path)).status, apiPath);
  expect(onlineStatus).toBe(200);
  expect((await apiResponse).fromServiceWorker()).toBe(false);
  const privatePath = "/api/v1/product-research/runs";
  const privateResponse = page.waitForResponse((response) => response.url() === new URL(privatePath, page.url()).href);
  await expect(page.evaluate(async (path) => (await fetch(path)).status, privatePath)).resolves.toBe(401);
  expect((await privateResponse).fromServiceWorker()).toBe(false);
  const cachedPaths = await page.evaluate(async () => {
    const keys = await caches.keys();
    const requests = await Promise.all(keys.map(async (key) => (await caches.open(key)).keys()));
    return requests.flat().map((request) => new URL(request.url).pathname);
  });
  expect(cachedPaths).toContain("/offline.html");
  expect(cachedPaths.filter((path) => path.startsWith("/api/"))).toEqual([]);

  await context.setOffline(true);
  await page.reload();
  const offlinePage = page.getByRole("heading", { name: "目前離線", exact: true });
  const offlineBanner = page.getByRole("status").filter({ hasText: "目前離線。搜尋及存取研究紀錄需要連線。" });
  await expect(offlinePage.or(offlineBanner)).toBeVisible();
  await expect(page.evaluate((path) => fetch(path).then(() => true, () => false), apiPath)).resolves.toBe(false);
  await expect(page.evaluate((path) => fetch(path).then(() => true, () => false), privatePath)).resolves.toBe(false);

  await context.setOffline(false);
  await page.goto("/");
  await expect(offlinePage.or(offlineBanner)).toHaveCount(0);
  await expect(page.evaluate(async (path) => (await fetch(path)).status, apiPath)).resolves.toBe(200);
});
