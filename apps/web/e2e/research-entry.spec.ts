import { expect, test } from "@playwright/test";

test("search is first and sign-in leaves the local draft intact", async ({ page }) => {
  await page.goto("/");
  const idea = page.getByLabel(/^構想描述（最多 /);
  const workspace = page.getByRole("heading", { name: "私人搜尋歷史" });
  await expect(idea).toBeInViewport();
  await expect(workspace).not.toBeInViewport();
  await expect(page.getByLabel("IPC 篩選（選填）")).not.toBeVisible();

  await page.getByRole("button", { name: "帶入廢水加藥範例" }).click();
  await expect(idea).toHaveValue(/光學感測器.*總氮濃度/);
  await expect(page.getByRole("button", { name: "帶入廢水加藥範例" })).toBeDisabled();
  await page.getByText("進階篩選與排序", { exact: true }).click();
  await page.getByLabel("IPC 篩選（選填）").fill("C02F1/66");

  await page.getByRole("button", { name: "登入工作台" }).click();
  await expect(workspace).toBeFocused();
  await expect(page.getByRole("button", { name: "登入", exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "開始搜尋" })).toHaveCount(0);
  await expect(idea).toHaveValue(/光學感測器.*總氮濃度/);
  await expect(page.getByLabel("IPC 篩選（選填）")).toHaveValue("C02F1/66");
});


test("Patent draft can be cleared and the guide is available from the homepage", async ({ page }) => {
  await page.goto("/");
  const idea = page.getByLabel(/^構想描述（最多 /);
  await page.getByRole("button", { name: "帶入廢水加藥範例" }).click();
  await expect(idea).toHaveValue(/廢水自動加藥系統.*光學感測器/);
  await page.getByRole("button", { name: "新增特徵" }).click();
  const feature = page.getByLabel("特徵描述", { exact: true });
  await feature.fill("轉換課綱的相對週次");
  await page.getByText("進階篩選與排序", { exact: true }).click();
  const ipc = page.getByLabel("IPC 篩選（選填）");
  await ipc.fill("G06F");

  const clear = page.getByRole("button", { name: "清除本次構想" });
  await clear.click();
  await page.getByRole("button", { name: "保留本次構想" }).click();
  await expect(idea).toHaveValue(/廢水自動加藥系統/);
  await expect(ipc).toHaveValue("G06F");
  await clear.click();
  await page.getByRole("button", { name: "確認清除" }).click();
  await expect(idea).toHaveValue("");
  await expect(idea).toBeFocused();
  await expect(feature).toHaveCount(0);
  await expect(ipc).not.toBeVisible();
  await page.getByText("進階篩選與排序", { exact: true }).click();
  await expect(ipc).toHaveValue("");
  await expect(page.getByRole("button", { name: "專利研究", exact: true })).toHaveAttribute("aria-pressed", "true");

  await page.getByRole("link", { name: "使用指南" }).click();
  await expect(page).toHaveURL(/#research-guide$/);
  await expect(page.getByRole("heading", { name: "PatentScope AI 使用指南" })).toBeInViewport();
  await page.getByText("專案歷史", { exact: true }).click();
  await expect(page.getByText(/第二階段擴大官方測試語料/)).toBeVisible();
});

test("pending analysis shows an advancing waiting estimate and keeps the patent draft on failure", async ({ page }) => {
  const endpoint = "**/api/v1/queries/analyze";
  let resume: () => void = () => {};
  const pending = new Promise<void>((resolve) => { resume = resolve; });
  await page.route(endpoint, async (route) => {
    await pending;
    await route.continue();
  });
  await page.goto("/");
  const idea = page.getByLabel(/^構想描述（最多 /);
  await idea.fill("我想做課綱提醒 App，從 PDF 擷取作業期限，再匯出到行事曆。");
  const response = page.waitForResponse((entry) => entry.url().endsWith("/api/v1/queries/analyze"));
  await page.getByRole("button", { name: "AI 拆解技術特徵" }).click();
  try {
    const progress = page.getByRole("progressbar", { name: "AI 拆解進行中" });
    await expect(progress).toBeVisible();
    await expect(progress).toHaveAttribute("max", "100");
    const initial = Number(await progress.getAttribute("value"));
    await expect.poll(async () => Number(await progress.getAttribute("value"))).toBeGreaterThan(initial);
    await expect(page.getByText(/等待估計 .*已等候/)).toBeVisible();
    await expect(page.getByRole("button", { name: "清除本次構想" })).toBeDisabled();
  } finally {
    resume();
  }
  expect((await response).status()).toBe(503);
  await expect(page.getByRole("alert")).toBeVisible();
  await expect(page.getByText(/按「新增特徵」手動整理後搜尋/)).toBeVisible();
  await expect(page.getByRole("progressbar", { name: "AI 拆解進行中" })).toHaveCount(0);
  await expect(idea).toHaveValue(/課綱提醒 App/);
});
