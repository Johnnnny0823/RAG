import { fileURLToPath } from "node:url";
import { expect, test } from "@playwright/test";

const reviewScript = fileURLToPath(new URL("../../../scripts/review_packet.js", import.meta.url));
const row = {
  stage: "publication", number: "FIXTURE", content_scope: "fulltext",
  document_sha256: "a".repeat(64), parser_version: "fixture", grade: null, basis: "",
};
const pool = {
  label_status: "pending_human_review", reviewer: "",
  cases: [{ id: "fixture", query: "Fixture only", judgments: [row] }],
};

test("AI review suggestions do not fill human ratings or qualify for human export", async ({ page }) => {
  await page.setContent([
    '<label>複核者<input id="reviewer"></label><input id="review-import" type="file">',
    '<button id="save-draft">下載草稿</button><button id="finish-review">下載完成複核檔</button>',
    '<p id="review-status" role="status"></p>',
    '<fieldset data-case="0" data-judgment="0">',
    '<label>分數<select data-grade><option value="">空白</option><option value="1">部分</option><option value="2">直接</option></select></label>',
    '<label>理由<textarea data-basis></textarea></label>',
    '<details data-advice hidden><summary>AI 初評建議</summary><p data-advice-text></p></details></fieldset>',
    '<script id="review-pool" type="application/json">' + JSON.stringify(pool) + "</script>",
  ].join(""));
  await page.addScriptTag({ path: reviewScript });
  const draft = {
    ...pool, reviewer: "AI",
    draft_origin: "AI preliminary suggestions; independent human review required",
    cases: [{ ...pool.cases[0], judgments: [{ ...row, grade: 2, basis: "AI fixture reason" }] }],
  };
  const input = page.locator("#review-import");
  const importDraft = (value: unknown) => input.setInputFiles({
    name: "fixture.json", mimeType: "application/json", buffer: Buffer.from(JSON.stringify(value)),
  });
  await importDraft(draft);
  await expect(page.getByLabel("分數")).toHaveValue("");
  await expect(page.getByLabel("理由")).toHaveValue("");
  await expect(page.getByLabel("複核者")).toHaveValue("");
  const advice = page.getByText("AI 初評建議", { exact: true });
  await expect(advice).toBeVisible();
  await advice.click();
  await expect(page.getByText(/AI fixture reason/)).toBeVisible();
  await page.getByLabel("複核者").fill("Fixture human");
  await page.getByRole("button", { name: "下載完成複核檔" }).click();
  await expect(page.getByRole("status")).toContainText("0 / 1");

  await page.getByLabel("分數").selectOption("1");
  await page.getByLabel("理由").fill("Fixture human review basis");
  const readExport = async (button: string) => {
    const event = page.waitForEvent("download");
    await page.getByRole("button", { name: button, exact: true }).click();
    const stream = await (await event).createReadStream();
    const chunks = [];
    for await (const chunk of stream) chunks.push(chunk);
    return JSON.parse(Buffer.concat(chunks).toString("utf8"));
  };
  const humanDraft = await readExport("下載草稿");
  expect(humanDraft.label_status).toBe("pending_human_review");
  expect(humanDraft).not.toHaveProperty("draft_origin");
  await importDraft(humanDraft);
  const completed = await readExport("下載完成複核檔");
  expect(completed.label_status).toBe("human_reviewed");
  expect(completed.review_context).toBe("ai_advisory_available");
  expect(completed.cases[0].judgments[0]).toMatchObject({ grade: 1, basis: "Fixture human review basis" });
});
