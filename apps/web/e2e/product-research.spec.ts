import { expect, test } from "@playwright/test";

test("the same idea stays in distinct product and patent pipelines", async ({ page }) => {
  const idea = "想給家庭做冰箱庫存 App。辨識食材、登記效期並在到期前提醒。";
  const patent = page.getByLabel(/^構想描述（最多 /);
  const product = page.getByLabel("App 產品構想", { exact: true });
  const requests: string[] = [];
  page.on("request", (request) => {
    const path = new URL(request.url()).pathname;
    if (request.method() === "POST") requests.push(path);
  });
  await page.route("**/api/v1/product-research/runs", async (route) => {
    const body = route.request().postDataJSON();
    expect(body.idea).toBe(idea);
    expect(body.queries).toEqual([{ term: "pantry expiration", lane: "competitor" }]);
    expect(body.consent).toBe(true);
    // Labeled deterministic browser fixture. Live adapters have separate acceptance.
    await route.fulfill({ json: {
      id: null, created_at: "2026-11-29T00:00:00Z", idea, needs: body.needs, queries: body.queries,
      source_checks: [
        { source: "github", term: "pantry expiration", status: "empty", count: 0, checked_at: "2026-11-29T00:00:00Z" },
        { source: "app_store", term: "pantry expiration", status: "unavailable", count: 0, checked_at: "2026-11-29T00:00:00Z" },
      ],
      candidates: [], matrix: [], issue_checks: [],
      recommendations: [{ need_index: 0, action: "prototype", evidence_ids: [], rationale: "待驗證的差異假設", experiment: "使用真實的家庭食材清單驗證" }],
    } });
  });
  await page.goto("/");
  await patent.fill(idea);
  await page.getByRole("button", { name: "App 產品研究" }).click();
  await expect(patent).not.toBeVisible();
  await expect(page.getByRole("heading", { name: "檢索結果", exact: true })).not.toBeVisible();
  await product.fill(idea);
  await page.getByRole("button", { name: "新增需求" }).click();
  await page.getByLabel("需求描述").fill("食材到期提醒");
  await page.getByLabel("公開關鍵詞 1").fill("pantry expiration");
  const discover = page.getByRole("button", { name: "搜尋產品與替代方案" });
  await expect(discover).toBeDisabled();
  await page.getByLabel("同意將以上公開關鍵詞送到所選來源").check();
  await discover.click();
  await expect(page.getByRole("heading", { name: "產品研究結果" })).toBeVisible();
  await expect(page.getByText(/Apple App Store.*來源無法使用/)).toBeVisible();
  await expect(page.getByText(/本次未取得候選/)).toBeVisible();
  await expect(page.getByText(/使用真實的家庭食材清單驗證/)).toBeVisible();
  expect(requests).toEqual(["/api/v1/product-research/runs"]);

  await page.getByRole("button", { name: "專利研究", exact: true }).click();
  await expect(patent).toHaveValue(idea);
  await expect(page.getByRole("heading", { name: "產品研究結果" })).not.toBeVisible();
  const patentResponse = page.waitForResponse((response) => response.url().endsWith("/api/v1/patents/search/hybrid"));
  await page.getByRole("button", { name: "搜尋臺灣專利", exact: true }).click();
  expect((await patentResponse).request().postDataJSON().query).toBe(idea);
  expect(requests).toEqual(["/api/v1/product-research/runs", "/api/v1/patents/search/hybrid"]);
});
