import { useState } from "react";
import { ResearchProgress } from "./research-progress";

const dimensions = {
  audience: "目標客群", pain: "需求或痛點", use_case: "使用情境",
  value: "核心價值", feature: "產品功能", business_model: "商業模式", constraint: "技術或交付限制",
} as const;
const lanes = { competitor: "同類產品", alternative: "替代做法", integration: "整合元件" } as const;
const sources = { github: "GitHub 公開儲存庫", app_store: "Apple App Store（臺灣）" } as const;
const statusText = {
  ok: "已取得", empty: "未找到", partial: "部分取得", unavailable: "來源無法使用", rate_limited: "來源限流",
} as const;
const relations = { possible_direct: "可能同類，待實測", partial_overlap: "部分文字重疊", unknown: "關係待確認" } as const;
const actions = { verify_adoption: "先驗證採用或整合", prototype: "先做最小驗證", defer: "暫緩投入" } as const;
type Dimension = keyof typeof dimensions;
type Lane = keyof typeof lanes;
type Source = keyof typeof sources;
type SourceStatus = keyof typeof statusText;
type Need = { dimension: Dimension; description: string; terms: string[]; essential: boolean };
type DraftNeed = Need & { basis: string };
type Draft = { needs: DraftNeed[]; status: "ok" | "rules" | "manual" };
type PublicQuery = { term: string; lane: Lane };
type Evidence = { url: string; quote: string; retrieved_at: string };
type Candidate = {
  id: string; name: string; source: Source; lanes: Lane[]; listing: Evidence;
  official_site: string | null; license: string | null; pushed_at: string | null;
  archived: boolean | null; listed_price: string | null; relationship: keyof typeof relations;
};
type Match = {
  candidate_id: string; need_index: number; status: "text_match" | "unknown"; term: string | null; evidence: Evidence | null;
};
type Recommendation = {
  need_index: number; action: keyof typeof actions; evidence_ids: string[]; rationale: string; experiment: string; metric?: string;
};
const signalNames = { request: "功能請求線索", reported_problem: "問題回報線索", other: "其他議題" } as const;
const decisionNames = {
  gather_evidence: "先補齊市場證據",
  trial_existing_first: "先試用現成方案",
  prototype_gap: "先驗證可能的差異",
} as const;
type Signal = { candidate_id: string; evidence: Evidence; kind: keyof typeof signalNames; need_indexes: number[] };
type Positioning = {
  audience: number[]; target_needs: number[]; constraints: number[];
  unknown_dimensions: Dimension[]; decision: keyof typeof decisionNames;
};
type Result = {
  id: string | null; created_at: string; idea: string; needs: Need[]; queries: PublicQuery[];
  source_checks: { source: Source; term: string; status: SourceStatus; count: number; checked_at: string }[];
  candidates: Candidate[]; matrix: Match[]; issue_checks: { candidate_id: string; status: SourceStatus; items: Evidence[] }[];
  recommendations: Recommendation[]; discussion_signals?: Signal[]; positioning?: Positioning | null;
};
type Summary = { id: string; created_at: string; idea_preview: string };
type NeedRow = Need & { id: number; basis?: string };

const examples = [
  ["AI 自律管理", "想給容易分心的大學生做一款 AI 自律 App。設定每日目標、記錄專注時間，根據回顧提醒使用者調整作息。", "focus timer", "專注計時"],
  ["智慧冰箱", "想給家庭做冰箱庫存 App。辨識食材、登記效期並在到期前提醒，讓家人共用購物清單。", "fridge inventory", "食材管理"],
  ["AI 履歷分析", "想讓第一次求職的人比對履歷與職缺、找出缺少的技能，並記錄投遞進度。履歷原檔需留在本機。", "resume analyzer", "履歷"],
  ["AI 資安管理平台", "想讓小型 IT 團隊彙整公司資產、追蹤修補狀況和合規證據，並提醒負責人處理逾期項目。", "it asset management", "資產管理"],
] as const;

const progressMedia = "application/x-ndjson";
type ProductProgress = { stage: "sources" | "comparison" | "saving"; completed: number; total: number };
type ProgressEvent = ProductProgress | { result: Result } | { error: string };

async function productResponse(path: string, body?: object, token?: string, accept?: string) {
  const response = await fetch("/api/v1/product-research" + path, {
    method: body ? "POST" : "GET", cache: "no-store", signal: AbortSignal.timeout(120_000),
    headers: {
      ...(body ? { "Content-Type": "application/json" } : {}),
      ...(token ? { Authorization: "Bearer " + token } : {}),
      ...(accept ? { Accept: accept } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(data?.detail?.message || (response.status === 422
      ? "請檢查需求及公開關鍵詞。關鍵詞不可重複或等同完整構想。"
      : "目前無法完成產品研究。"));
  }
  return response;
}

async function readProductRun(response: Response, onProgress: (event: ProductProgress) => void): Promise<Result> {
  if (!response.headers.get("content-type")?.startsWith(progressMedia)) return response.json();
  if (!response.body) throw new Error("無法讀取產品研究進度。");
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let pending = "";
  let result: Result | undefined;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) {
        if (result) return result;
        throw new Error("產品研究連線中斷，請稍後重試。");
      }
      const lines = (pending + value).split("\n");
      pending = lines.pop() ?? "";
      for (const line of lines) {
        if (!line) continue;
        const event: ProgressEvent = JSON.parse(line);
        if ("error" in event) throw new Error(event.error);
        if ("result" in event) result = event.result;
        else onProgress(event);
      }
    }
  } finally {
    void reader.cancel().catch(() => undefined);
  }
}

function ResearchResults({ result, onPatent }: { result: Result; onPatent: (idea: string) => void }) {
  const productName = (id: string) => result.candidates.find((item) => item.id === id)?.name ?? "";
  return <section className="research-panel mt-5" aria-labelledby="product-result-heading">
    <h2 id="product-result-heading">產品研究結果</h2>
    <p className="my-2 break-words">{result.idea}</p>
    <p className="text-sm text-slate-700">結果反映所選來源的有限樣本。候選相近程度、需求與市場缺口都還需核對。</p>
    <h3 className="mt-4">搜尋覆蓋</h3>
    <ul className="my-2 list-disc space-y-1 pl-5 text-sm">
      {result.source_checks.map((check) => <li key={check.source + check.term}>
        {sources[check.source]} · {check.term} · {statusText[check.status]} · {check.count} 筆 · {new Date(check.checked_at).toLocaleString("zh-TW")}
      </li>)}
    </ul>
    <h3 className="mt-4">候選產品與替代方案</h3>
    {!result.candidates.length && <p className="my-2">本次未取得候選。請檢查來源狀態或換公開關鍵詞，市場仍可能有相關產品。</p>}
    <ul className="my-2 grid gap-3 sm:grid-cols-2">
      {result.candidates.map((item) => <li key={item.id} className="min-w-0 rounded-lg border border-slate-300 p-3">
        <p className="break-words font-semibold"><a href={item.listing.url} target="_blank" rel="noreferrer">{item.name}</a></p>
        <p className="my-1 text-sm text-slate-700">{sources[item.source]} · {relations[item.relationship]} · 探索方向 {item.lanes.map((lane) => lanes[lane]).join("、")}</p>
        <p className="my-2 break-words text-sm">{item.listing.quote.length > 420 ? item.listing.quote.slice(0, 420) + "…" : item.listing.quote || "來源未提供產品描述。"}</p>
        {item.official_site && <a href={item.official_site} target="_blank" rel="noreferrer">來源列出的官網</a>}
        <p className="mt-2 text-sm">上架價 {item.listed_price ?? "未知"} · 授權 {item.license ?? "未知"}</p>
        {item.source === "github" && <p className="text-sm">
          最近推送 {item.pushed_at ? new Date(item.pushed_at).toLocaleDateString("zh-TW") : "未知"} ·
          保存狀態 {item.archived === null ? "未知" : item.archived ? "已封存" : "未封存"}
        </p>}
      </li>)}
    </ul>
    <h3 className="mt-4">需求重疊矩陣</h3>
    <p className="text-sm text-slate-700">展開「找到線索」可查看來源原文。公開描述只提供查核線索，功能與定價仍需實測。</p>
    {result.candidates.length > 0 && <div className="my-2 overflow-x-auto" tabIndex={0} role="region" aria-label="需求重疊矩陣">
      <table className="w-full border-collapse text-left text-sm">
        <thead><tr><th className="border p-2" scope="col">需求</th>
          {result.candidates.map((item) => <th className="min-w-36 border p-2" key={item.id} scope="col">{item.name}</th>)}
        </tr></thead>
        <tbody>{result.needs.map((need, index) => <tr key={index}>
          <th className="min-w-44 border p-2" scope="row">{dimensions[need.dimension]} · {need.description}</th>
          {result.matrix.filter((cell) => cell.need_index === index).map((cell) => <td className="border p-2" key={cell.candidate_id}>
            {cell.evidence ? <details>
              <summary>找到線索 · {cell.term}</summary>
              <blockquote className="my-2">{cell.evidence.quote}</blockquote>
              <a href={cell.evidence.url} target="_blank" rel="noreferrer">開啟公開來源</a>
            </details> : (result.candidates.find((item) => item.id === cell.candidate_id)?.listing.quote ? "摘錄未找到線索" : "來源未提供描述")}
          </td>)}
        </tr>)}</tbody>
      </table>
    </div>}
    <h3 className="mt-4">公開議題與痛點線索</h3>
    <p className="text-sm text-slate-700">這些是抽樣 GitHub 議題。請核對內容及代表性。App Store 評論未納入。</p>
    {!result.issue_checks.length && <p className="my-2">目前沒有可引用的公開議題樣本。</p>}
    {result.issue_checks.map((check) => <p key={check.candidate_id} className="my-1 text-sm">
      {productName(check.candidate_id)} · {statusText[check.status]} · {check.items.length} 筆
    </p>)}
    <ul className="my-2 list-disc space-y-1 pl-5">
      {result.discussion_signals?.map((signal) => <li key={signal.evidence.url}>
        <a href={signal.evidence.url} className="break-words" target="_blank" rel="noreferrer">{signal.evidence.quote}</a>
        <span className="block text-sm text-slate-700">
          {signalNames[signal.kind]} · {signal.need_indexes.map((index) => result.needs[index].description).join("、") || "未對應已列需求"}
        </span>
      </li>)}
    </ul>
    {result.positioning && <div className="my-4 rounded-lg border border-teal-300 bg-teal-50 p-3">
      <h3>定位與市場缺口假設</h3>
      <p className="mt-1 font-semibold">{decisionNames[result.positioning.decision]}</p>
      <dl className="my-2 space-y-2 text-sm">
        <div><dt>目標客群</dt><dd>{result.positioning.audience.map((index) => result.needs[index].description).join("、") || "待確認"}</dd></div>
        <div><dt>優先驗證的差異</dt><dd>{result.positioning.target_needs.map((index) => result.needs[index].description).join("、") || "先核對現有方案與未填寫的需求"}</dd></div>
        <div><dt>必須守住的限制</dt><dd>{result.positioning.constraints.map((index) => result.needs[index].description).join("、") || "待確認"}</dd></div>
      </dl>
      {!!result.positioning.unknown_dimensions.length && <p className="text-sm">缺少資料 · {result.positioning.unknown_dimensions.map((dimension) => dimensions[dimension]).join("、")}</p>}
    </div>}
    <h3 className="mt-4">自行開發、採用或暫緩與 MVP 驗證</h3>
    <ul className="my-2 space-y-3">
      {result.recommendations.map((item) => <li key={item.need_index} className="border-l-2 border-teal-700 pl-3">
        <strong>{actions[item.action]} · {result.needs[item.need_index].description}</strong>
        <p>{item.rationale}</p><p>最小驗證 · {item.experiment}</p>
        {item.metric && <p>量測 · {item.metric}</p>}
        {!!item.evidence_ids.length && <p>核對候選 · {item.evidence_ids.map(productName).join("、")}</p>}
      </li>)}
    </ul>
    <button type="button" onClick={() => onPatent(result.idea)}>另做專利研究</button>
  </section>;
}

export function ProductResearch({ token, onPatent }: { token?: string; onPatent: (idea: string) => void }) {
  const [idea, setIdea] = useState("");
  const [needs, setNeeds] = useState<NeedRow[]>([]);
  const [nextRow, setNextRow] = useState(1);
  const [queries, setQueries] = useState<PublicQuery[]>([{ term: "", lane: "competitor" }]);
  const [selectedSources, setSelectedSources] = useState<Source[]>(["github", "app_store"]);
  const [consent, setConsent] = useState(false);
  const [save, setSave] = useState(false);
  const [result, setResult] = useState<Result | null>(null);
  const [history, setHistory] = useState<Summary[] | null>(null);
  const [busy, setBusy] = useState("");
  const [progress, setProgress] = useState<ProductProgress | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [confirmClear, setConfirmClear] = useState(false);

  async function run(label: string, task: () => Promise<void>) {
    setBusy(label);
    setError("");
    setMessage("");
    try {
      await task();
    } catch (failure) {
      setError(failure instanceof Error && failure.name !== "TimeoutError" ? failure.message : "連線逾時，請稍後重試。");
    } finally {
      setBusy("");
      setProgress(null);
    }
  }

  function clearDraft() {
    setIdea("");
    setNeeds([]);
    setQueries([{ term: "", lane: "competitor" }]);
    setSelectedSources(["github", "app_store"]);
    setConsent(false);
    setSave(false);
    setResult(null);
    setConfirmClear(false);
    setError("");
    setMessage("");
  }

  function updateNeed(id: number, change: Partial<Need>) {
    setNeeds((current) => current.map((need) => need.id === id ? { ...need, ...change } : need));
  }

  async function analyze() {
    const draft: Draft = await (await productResponse("/analyze", { idea })).json();
    if (draft.status === "manual") {
      setMessage("沒有取得可核對的草稿。可手動新增需求後繼續，構想仍保留。");
      return;
    }
    if (draft.status === "rules") setMessage("已從你輸入的文字依規則擷取需求，請確認或補上缺少的項目。");
    setNeeds(draft.needs.map((need, index) => ({ ...need, id: nextRow + index })));
    setNextRow(nextRow + draft.needs.length);
  }

  async function discoverProducts() {
    const request = {
      idea, needs: needs.map(({ dimension, description, terms, essential }) => ({
        dimension, description, essential, terms: terms.map((term) => term.trim()).filter(Boolean),
      })), queries, sources: selectedSources, consent, save: Boolean(token && save),
    };
    setProgress({ stage: "sources", completed: 0, total: queries.length * selectedSources.length });
    const completed = await readProductRun(await productResponse("/runs", request, token, progressMedia), setProgress);
    setResult(completed);
    setMessage(`產品研究已完成 · 已查 ${completed.source_checks.length} 次 · ${completed.candidates.length} 個候選`);
    setHistory(null);
  }

  async function download() {
    if (!result?.id || !token) return;
    const response = await productResponse("/runs/" + result.id + "/report.md", undefined, token);
    const url = URL.createObjectURL(await response.blob());
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "product-research-" + result.id + ".md";
    anchor.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return <div className="mt-4">
    <form className="research-panel" onSubmit={(event) => {
      event.preventDefault();
      if (!busy) void run("正在查詢公開產品來源…", discoverProducts);
    }}>
      <h2>App 構想驗證</h2>
      <p className="my-2 text-slate-700">先整理誰會使用、用來解決什麼，再用公開關鍵詞查產品與替代做法。</p>
      <fieldset disabled={!!busy}>
        <label className="research-field">App 產品構想
          <textarea value={idea} rows={4} maxLength={1200} required onChange={(event) => setIdea(event.target.value)} />
        </label>
        <div className="mb-3 flex flex-wrap gap-2">
          {examples.map(([title, description, first, second]) => <button key={title} type="button" disabled={!!idea.trim()} onClick={() => {
            setIdea(description);
            setQueries([{ term: first, lane: "competitor" }, { term: second, lane: "alternative" }]);
            setConsent(false);
          }}>{title}範例</button>)}
        </div>
        <div className="mb-3 flex flex-wrap gap-2">
          <button type="button" disabled={!idea.trim() || !!needs.length} onClick={() => void run("本機模型正在整理產品需求…", analyze)}>整理產品需求</button>
          <button type="button" disabled={needs.length >= 10} onClick={() => {
            setNeeds([...needs, { id: nextRow, dimension: "feature", description: "", terms: [], essential: true }]);
            setNextRow(nextRow + 1);
          }}>新增需求</button>
          {(idea || needs.length > 0 || result) && <button type="button" onClick={() => setConfirmClear(true)}>清除本次產品構想</button>}
        </div>
        {confirmClear && <div className="mb-3 rounded-lg border border-slate-300 p-3">
          <p className="mb-2 text-sm">會清除目前表單和畫面結果。已保存的產品研究仍可從歷史開啟。</p>
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={clearDraft}>確認清除產品構想</button>
            <button type="button" onClick={() => setConfirmClear(false)}>保留產品構想</button>
          </div>
        </div>}
        {!!needs.length && <p className="my-2 text-sm">尚待確認 · {(Object.keys(dimensions) as Dimension[]).filter((key) => !needs.some((need) => need.dimension === key)).map((key) => dimensions[key]).join("、") || "已列出所有維度"}</p>}
        {!!needs.length && <p className="my-2 text-sm">如果公開描述用詞不同，可填簡短比對詞，例如「專注紀錄, focus history」。</p>}
        {needs.map((need, index) => <div key={need.id} className="my-3 rounded-lg border border-slate-300 p-3">
          <label className="research-field">需求 {index + 1} 類別<select value={need.dimension} onChange={(event) => updateNeed(need.id, { dimension: event.target.value as Dimension })}>
            {Object.entries(dimensions).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select></label>
          <label className="research-field">需求描述<input value={need.description} required maxLength={180} onChange={(event) => updateNeed(need.id, { description: event.target.value })} /></label>
          <label className="research-field">比對詞（逗號分隔）<input value={need.terms.join(",")} maxLength={165} onChange={(event) => updateNeed(need.id, { terms: event.target.value.split(",").slice(0, 4) })} /></label>
          <label className="mb-2 block text-sm"><input type="checkbox" checked={need.essential} onChange={(event) => updateNeed(need.id, { essential: event.target.checked })} /> 這項需求優先驗證</label>
          {need.basis && <small className="mb-2 block">構想原文依據 · {need.basis}</small>}
          <button type="button" aria-label={"移除需求 " + (index + 1)} onClick={() => setNeeds(needs.filter((item) => item.id !== need.id))}>移除需求</button>
        </div>)}
        <h3 className="mt-4">對外查詢</h3>
        <p className="my-2 text-sm">只送出下面的公開關鍵詞。構想與比對詞留在本機服務。請先移除公司名、未公開細節或個資。</p>
        {queries.map((query, index) => <div className="my-2 grid gap-x-3 sm:grid-cols-2" key={index}>
          <label className="research-field">公開關鍵詞 {index + 1}<input required value={query.term} maxLength={64} onChange={(event) => {
            setQueries(queries.map((row, i) => i === index ? { ...row, term: event.target.value } : row));
            setConsent(false);
          }} /></label>
          <label className="research-field">查詢方向 {index + 1}<select value={query.lane} onChange={(event) => {
            setQueries(queries.map((row, i) => i === index ? { ...row, lane: event.target.value as Lane } : row));
          }}>
            {Object.entries(lanes).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
          </select></label>
        </div>)}
        <button type="button" disabled={queries.length >= 3} onClick={() => {
          setQueries([...queries, { term: "", lane: "integration" }]);
          setConsent(false);
        }}>新增公開關鍵詞</button>
        {queries.length > 1 && <button className="ml-2" type="button" onClick={() => {
          setQueries(queries.slice(0, -1));
          setConsent(false);
        }}>移除最後一筆</button>}
        <div className="my-3 flex flex-wrap gap-3" role="group" aria-label="公開來源">
          {(Object.entries(sources) as [Source, string][]).map(([key, label]) => <label key={key}>
            <input type="checkbox" checked={selectedSources.includes(key)} onChange={(event) => {
              setSelectedSources(event.target.checked ? [...selectedSources, key] : selectedSources.filter((source) => source !== key));
              setConsent(false);
            }} /> {label}
          </label>)}
        </div>
        <label className="my-2 block"><input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} /> 同意將以上公開關鍵詞送到所選來源</label>
        {token && <label className="my-2 block"><input type="checkbox" checked={save} onChange={(event) => setSave(event.target.checked)} /> 將本次分析保存到我的產品研究</label>}
        <button type="submit" className="research-primary mt-2" disabled={!idea.trim() || !needs.length || !consent || !selectedSources.length}>搜尋產品與替代方案</button>
      </fieldset>
      {busy && <ResearchProgress label={progress?.stage === "comparison" ? "來源已查完，正在整理議題與驗證建議…" :
        progress?.stage === "saving" ? "即將完成，正在產出結果…" : busy} seconds={40}
        progress={progress ? {
          value: progress.completed + (progress.stage === "sources" ? 0 : progress.stage === "comparison" ? 1 : 2),
          max: progress.total + 3,
          detail: `已完成 ${progress.completed} / ${progress.total} 次來源查詢`,
        } : undefined} />}
      {error && <p className="mt-3 rounded-lg bg-red-50 p-3 text-red-950" role="alert">{error}</p>}
      {message && <p className="mt-3" role="status">{message}</p>}
    </form>
    {result && <ResearchResults result={result} onPatent={onPatent} />}
    {token && <section className="research-panel mt-5">
      <h2>私人產品研究紀錄</h2>
      <div className="my-2 flex flex-wrap gap-2">
        <button type="button" disabled={!!busy} onClick={() => void run("正在載入產品研究…", async () => {
          setHistory(await (await productResponse("/runs", undefined, token)).json());
        })}>載入產品研究紀錄</button>
        {result?.id && <button type="button" disabled={!!busy} onClick={() => void run("正在下載產品研究報告…", download)}>下載產品研究報告</button>}
      </div>
      {history?.length === 0 && <p>目前沒有已保存的產品研究。</p>}
      <ul className="space-y-2">
        {history?.map((record) => <li key={record.id}>
          <button type="button" className="max-w-full break-words text-left" disabled={!!busy} onClick={() => void run("正在開啟產品研究…", async () => {
            setResult(await (await productResponse("/runs/" + record.id, undefined, token)).json());
          })}>{record.idea_preview} · {new Date(record.created_at).toLocaleString("zh-TW")}</button>
        </li>)}
      </ul>
    </section>}
  </div>;
}
