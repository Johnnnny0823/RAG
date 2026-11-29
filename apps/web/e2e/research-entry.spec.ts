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
  await page.getByRole("button", { name: "開始搜尋" }).click();
  await expect(page.getByRole("heading", { name: "發明構想" })).toBeFocused();
  await expect(idea).toHaveValue(/光學感測器.*總氮濃度/);
  await expect(page.getByLabel("IPC 篩選（選填）")).toHaveValue("C02F1/66");
});
