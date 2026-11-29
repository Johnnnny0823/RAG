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

test("saved product research reopens its private snapshot and report @product-live", async ({ page, request }) => {
  test.skip(process.env.PATENTSCOPE_E2E_PRODUCT_LIVE !== "1", "Requires explicit public-source acceptance");
  test.setTimeout(90_000);
  const { randomUUID } = await import("node:crypto");
  const email = "product-e2e-" + randomUUID() + "@example.invalid";
  const password = randomUUID();
  let token = "";
  const patents: string[] = [];
  page.on("request", (entry) => {
    if (new URL(entry.url()).pathname.startsWith("/api/v1/patents/") && entry.method() === "POST") patents.push(entry.url());
  });
  try {
    await page.goto("/");
    await page.getByRole("button", { name: "App 產品研究", exact: true }).click();
    await page.getByRole("button", { name: "建立帳號", exact: true }).click();
    await page.getByLabel("電子郵件", { exact: true }).fill(email);
    await page.getByLabel("密碼（至少 12 字元）", { exact: true }).fill(password);
    const login = page.waitForResponse((response) => response.url().endsWith("/api/v1/auth/login"));
    await page.getByRole("button", { name: "註冊並登入", exact: true }).click();
    token = (await (await login).json()).access_token;
    await expect(page.getByText("目前帳號 · " + email, { exact: true })).toBeVisible();
    await page.getByLabel("App 產品構想", { exact: true }).fill("測試研究快照，記錄專注時段。");
    await page.getByRole("button", { name: "新增需求", exact: true }).click();
    await page.getByLabel("需求描述", { exact: true }).fill("專注時段");
    await page.getByLabel("公開關鍵詞 1").fill("focus timer");
    await page.getByRole("checkbox", { name: "Apple App Store（臺灣）", exact: true }).uncheck();
    await page.getByLabel("同意將以上公開關鍵詞送到所選來源").check();
    await page.getByLabel("將本次分析保存到我的產品研究").check();
    const saved = page.waitForResponse((response) => response.url().endsWith("/api/v1/product-research/runs") && response.request().method() === "POST");
    await page.getByRole("button", { name: "搜尋產品與替代方案", exact: true }).click();
    const response = await saved;
    expect(response.status()).toBe(200);
    expect(response.headers()["content-type"]).toContain("application/x-ndjson");
    await expect(page.getByText(/產品研究已完成/)).toBeVisible();
    const events = (await response.text()).trim().split("\n").map((line) => JSON.parse(line));
    expect(events.slice(0, -1).map((event) => event.stage)).toEqual(["sources", "comparison", "saving"]);
    expect(events[0]).toMatchObject({ completed: 1, total: 1 });
    const snapshot = events.at(-1).result;
    expect(snapshot.id).toBeTruthy();
    await expect(page.getByRole("heading", { name: "產品研究結果", exact: true })).toBeVisible();
    await page.getByRole("button", { name: "載入產品研究紀錄", exact: true }).click();
    const record = page.getByRole("button", { name: /測試研究快照，記錄專注時段/ });
    await expect(record).toBeVisible();
    await page.getByRole("button", { name: "清除本次產品構想", exact: true }).click();
    await page.getByRole("button", { name: "確認清除產品構想", exact: true }).click();
    await expect(page.getByRole("heading", { name: "產品研究結果", exact: true })).toHaveCount(0);
    await record.click();
    await expect(page.getByRole("heading", { name: "產品研究結果", exact: true })).toBeVisible();
    const downloadEvent = page.waitForEvent("download");
    await page.getByRole("button", { name: "下載產品研究報告", exact: true }).click();
    const download = await downloadEvent;
    expect(download.suggestedFilename()).toBe("product-research-" + snapshot.id + ".md");
    const stream = await download.createReadStream();
    const chunks = [];
    for await (const chunk of stream) chunks.push(chunk);
    const report = Buffer.concat(chunks).toString("utf8");
    expect(report).toContain("產品構想研究報告");
    expect(report).toContain(snapshot.idea);
    expect(report).toContain("focus timer");
    expect(patents).toEqual([]);
    const headers = { Authorization: "Bearer " + token };
    expect((await request.get("/api/v1/search-runs/" + snapshot.id, { headers })).status()).toBe(404);
    expect((await request.get("/api/v1/product-research/runs/" + snapshot.id)).status()).toBe(401);
  } finally {
    if (token) {
      const response = await request.delete("/api/v1/me", {
        headers: { Authorization: "Bearer " + token }, data: { password },
      });
      expect(response.status()).toBe(204);
    }
  }
});
