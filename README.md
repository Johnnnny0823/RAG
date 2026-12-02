# PatentScope AI

**以臺灣專利與公開產品證據，協助開發者在投入實作前研究技術、需求與差異化。**

**Research Before You Build. 先研究，再開發；讓創新建立在證據之上。**

[![CI](https://github.com/Johnnnny0823/RAG/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Johnnnny0823/RAG/actions/workflows/ci.yml)
![Architecture](https://img.shields.io/badge/Architecture-Web--first-0f766e)
![Status](https://img.shields.io/badge/Status-v1.0.0--mvp-0f766e)

[系統展示](#系統展示與使用情境) · [快速啟動](#安裝與快速啟動) · [驗收成果](#研究方法與驗收成果) · [進度](#development-status-與-roadmap) · [完整操作指南](docs/LOCAL_GUIDE.md)

## V1.0 MVP 發布

2026-11-30，本機 MVP 正式結案。正式 HTTPS 的專利 6、產品研究 3、PWA 6 項共 15 項通過，原 32 張表內容完整。Windows 本機 CA 尚未加入信任，瀏覽器仍可能出現警告，信任驗收未通過。

[GitHub Release](https://github.com/Johnnnny0823/RAG/releases/tag/v1.0.0-mvp) · [發布說明](docs/RELEASE-NOTES-v1.0.0-mvp.md) · [驗收報告](docs/RELEASE-REVIEW.md) · [憑證核對及 Windows 教學](docs/LOCAL-HTTPS.md)

## 專案發想與開發緣由

生成式 AI 與 Codex、Claude Code 等工具，讓學生與個人開發者更容易把構想做成可運作的程式。開發速度提高後，我開始思考另一個問題。

**當每個人都能快速開發產品時，我們是否真的創造了新的價值，還是更有效率地重複造輪子？**

開始寫程式之前，我想先了解既有產品解決了什麼問題、相近技術是否已出現在專利裡、使用者有哪些需求，以及哪些功能能採用成熟方案。這些問題會影響一個構想是否值得投入，也會影響有限的時間應該花在哪裡。

PatentScope AI 最初從自然語言專利檢索出發，希望讓缺乏專利背景的人也能描述構想、拆解技術特徵，再回到既有文件核對。開發過程讓我發現，先前技術與市場需求需要各自研究，因此加入獨立的 App 產品研究流程。

我希望 AI 也能協助開發前的研究，讓使用者有依據地選擇下一步。

## 核心理念與問題意識

創新可以來自改善既有技術的限制、服務特定族群、降低使用成本，或重新組合成熟技術。系統希望幫助使用者理解已有成果，找到值得進一步驗證的方向。

| 問題 | 目前做法 | 預期效益與驗證方式 |
| --- | --- | --- |
| 不熟悉專利術語與分類 | 自然語言構想、可編輯特徵與檢索詞 | 降低研究門檻，後續量測找到首筆相關文件所需時間 |
| 迅速做出與現成產品重疊的功能 | 查公開產品及替代方案，逐項整理需求線索 | 支援試用、整合或做原型的取捨，仍需使用者訪談 |
| AI 分析缺乏依據 | 同一文件版本的原文、位置與來源 | 讓研究者能核對判斷與重現引文 |
| 未公開構想需要保護 | 自管 Ollama、帳號隔離及自主部署 | 控制模型處理位置與私人資料存取 |
| 開發資源有限 | 採用、原型或暫緩的驗證建議 | 先驗證高風險假設，記錄整合工時與完成率 |

節省時間與提升決策品質的實際效益仍需要使用者研究。AI 提供研究線索，使用者持續決定問題、核對證據與選擇方向。

## 雙引擎產品架構

### Patent Intelligence｜專利先前技術研究

研究技術特徵是否出現在**已索引的專利文件**，並提供可核對的位置。

已實作自然語言特徵草稿、中英文檢索詞編輯、TIPO 匯入、號碼查詢、詞彙與向量檢索、RRF、選用重排、請求項及依附關係、四種證據判定、原文定位、專案與收藏、背景搜尋、私人歷史及 PDF 報告。來源涵蓋與文件階段會隨結果顯示。

### Product Intelligence｜App 與產品構想驗證

研究現成產品與替代方法，整理可以採用的方案和需要驗證的差異。

已實作客群、痛點、情境、價值、功能、商業模式與限制的需求草稿及人工編輯。使用者確認公開詞後，查 GitHub 公開儲存庫與臺灣 App Store，顯示候選、描述線索、抽樣 GitHub 議題、驗證計畫與量測項目。登入可保存私人快照並匯出 Markdown。

目前競品關係與 Build vs. Adopt 建議由可檢查的規則產生。描述命中提供試用線索，完整功能、授權、費用與客群仍需核對。官網正文、App Store 評論、完整市場調查與經使用者驗證的差異化策略尚待擴充。

兩區共用帳號、資料庫與本機模型連線，各自使用需求結構、提示、來源、保存格式與報告。使用者可按「另做專利研究」帶入構想。[模組與資料邊界](docs/ARCHITECTURE.md)

## 系統展示與使用情境

以下是 2026-11-29 用 Playwright 操作本機 Nginx 預覽取得的真實畫面。畫面來自開發分支，既有部署版本可能不同。

![專利研究工作台](docs/screenshots/patent-workspace.png)

![App 產品構想工作台，使用公開示範構想](docs/screenshots/product-workspace.png)

**示意情境**：一位學生想做結合 AI 建議、任務管理、專注計時與遊戲化獎勵的自律 App。

1. 在 App 產品研究整理客群與需求，確認公開詞如「focus timer」後查候選。
2. 檢查描述提及的目標、專注紀錄或提醒，展開原文，再試用產品及訪談學生。
3. 將個人化建議等技術問題帶到專利研究，拆開檢索，閱讀請求項和引用位置。
4. 保存研究，列出可整合功能與待驗證差異，決定 MVP。

**已執行案例**。2026-11-29 以四條自律需求及兩組公開詞向 GitHub、臺灣 App Store 查得 16 個候選，其中 3 個 App 描述有「專注時間」線索，並展開 Forest 公開原文。此次未驗證 AI 個人化或遊戲化效果。[測試紀錄](docs/TESTING.md#研究進度與產品比對)

已知號碼可以查下列官方樣本。只有構想時，使用上方自然語言研究表單。

| 號碼類型 | 輸入值 | 已驗證文件 |
| --- | --- | --- |
| 公開號 | 202639611 | 光硬化性樹脂組成物相關文件 |
| 申請號 | 113133932 | 上述申請案 |
| 公告號 | I941082 | 動態導通電阻量測電路 |

公報 PDF 檢索需要另行匯入 PDF 文字層。只有 XML 語料時，該區查詢會是空的。[完整操作、廢水加藥示例及工作台教學](docs/LOCAL_GUIDE.md)

## 核心特色與競品比較

**Trustworthy Research｜可信研究**。保留官方原件雜湊、解析版次及文件階段。引用對應請求項或段落、XPath 與字元範圍，並從原件重新核對。[資料來源](docs/DATA_SOURCES.md)

**Private Research｜私人研發**。Ollama 可放在受控本機環境，私人紀錄以帳號限制存取，並提供匯出與刪除。產品探索在同意後送出公開查詢詞，服務仍會連接外部來源。[安全與資料邊界](docs/ARCHITECTURE.md#資料邊界)

**Innovation Decision｜創新決策**。已有獨立需求矩陣、採用與原型建議及驗證計畫。更完整市場缺口與技術、產品整合決策仍在發展。

下表於 **2026-11-29** 核對官方公開資訊。「未確認」表示本次資料不足。未進行各產品帳號內的同條件實測。

| 面向 | 專利小智 [A] | Perplexity Patents [B] | Patlytics [C] | PatentScope AI |
| --- | --- | --- | --- | --- |
| 定位與使用者 | TIPO 專利諮詢客服 | 官方專利研究入口，細節未核實 | 專利團隊、律師的研究與分析 | 學生、發明者及開發者的初期研究 |
| 自然語言 | 官方說明生成式 AI／RAG 問答 | 未確認 | 自然語言語意檢索 | 特徵草稿與檢索 |
| 臺灣專利研究 | 諮詢服務，文件檢索範圍未確認 | 未確認 | 官方列有 TW 涵蓋 | 已驗證部分 TIPO 批次 |
| 技術特徵比對 | 未確認 | 未確認 | 元件級 claim chart | 四種證據判定與矩陣 |
| 專利原文證據 | 客服引用細節未確認 | 未確認 | 請求項、引用與來源 | 原文位置、雜湊及版本核對 |
| 本機 AI 部署 | 未確認 | 未確認 | 本機方案未確認 | Ollama 自主配置 |
| 評估與可重現性 | 公開評估細節未確認 | 未確認 | 可重跑評估集未確認 | 公開腳本與固定官源回找資料 |
| App 產品構想驗證 | 未確認 | 未確認 | 獨立市場驗證流程未確認 | 限量公開來源探索 |
| 競品與使用者需求 | 未確認 | 未確認 | 產品與專利 claim chart；需求研究未確認 | 描述矩陣、抽樣議題及需求假設 |
| 開發前差異化決策 | 未確認 | 未確認 | 研發前產品決策流程未確認 | 規則建議及驗證計畫，待使用者研究 |
| Build vs. Adopt | 未確認 | 未確認 | 未確認 | 初步採用／原型／暫緩建議 |

[A] TIPO 公告說明專利小智採生成式 AI 及 RAG，定位為諮詢客服。直接讀取此次回傳 403，定位依搜尋可讀的官方摘要核對。[官方公告](https://www.tipo.gov.tw/tw/patents/515-99697.html)

[B] 可定位官方 Patents 入口，此次擷取無可讀正文，功能細節保留待確認。[官方入口](https://www.perplexity.ai/patents)

[C] 官方列出自然語言、TW 涵蓋、請求項取得及具來源的 claim chart，屬廠商公開描述。[官方 MCP 介紹](https://www.patlytics.ai/blog/patlytics-mcp-patent-intelligence-now-available-in-claude-and-chatgpt)、[Claim Charts](https://www.patlytics.ai/claim-charts)

## 沒有 PatentScope AI vs 有 PatentScope AI（Before vs After）

| 面向 | 沒有 PatentScope AI（傳統開發前做法） | 有 PatentScope AI（本系統設計） |
|---|---|---|
| **先前技術查核** | 憑直覺開發或依賴一般聊天 AI，缺乏對應專利請求項與原文出處 | 混合詞彙＋向量檢索（`han-bigram` + `pgvector` RRF），定位至原件 XPath 與字元區間 |
| **產品差異化評估** | 開發完成後才發現市場已有成熟開源或商業方案（重複造輪子） | 先經 Product Intelligence 整理需求矩陣，取得公開候選並產出 Build vs. Adopt 驗證計畫 |
| **未公開構想隱私** | 將未公開商業／技術構想直接送往第三方雲端模型 | 支援受控本機 Ollama（Digest 校驗）與帳號隔離；產品外查須經明確同意並僅送公開詞 |
| **證據可核對性** | AI 摘要無法回溯原始文件版本與雜湊 | 保留 TIPO 官方原件 SHA-256 雜湊、解析版次與文件階段，確保引文可重現 |

## 系統架構與技術實作

### 雙引擎與本機隱私架構

![PatentScope AI (RAG) 雙引擎與本機隱私架構](docs/diagrams/system-architecture.svg)

### 開發前雙引擎驗證流程

![PatentScope AI 開發前雙引擎驗證流程](docs/diagrams/core-workflow.svg)

圖中實線模組已有程式碼，未來桌面封裝列於 Roadmap。

| 技術 | 解決的問題 |
| --- | --- |
| React、TypeScript、Tailwind | 同一響應式介面編輯構想、閱讀結果與定位證據 |
| FastAPI、Pydantic | 以型別化結構與 OpenAPI 串接研究流程 |
| PostgreSQL、Alembic | 用關聯、約束及遷移保存文件版本與私人研究 |
| pgvector、Embedding | 比較查詢與文件的語意描述 |
| Hybrid Search、RRF、Reranking | 融合字詞與向量名次，按需求投入重排成本 |
| 專利 RAG、引文校驗 | 按請求項及段落檢索，從同版本原文擷取並驗證證據 |
| Ollama | 在指定環境執行拆解、嵌入及比對模型 |
| Docker Compose、Nginx | 重現服務、資料庫與同源部署入口 |
| pytest、Playwright、GitHub Actions | 驗證 API、資料庫、私人研究及瀏覽器流程 |

詞彙基準是 han-bigram-v1 繁中雙字切分及英文詞處理，使用 PostgreSQL 詞彙索引。RRF 的 k=60，保留分支名次與版本。產品探索採公開來源快照與字詞規則。實際介面與檢索實作見[架構](docs/ARCHITECTURE.md)、[API](docs/API.md)及[資料庫](docs/DATABASE.md)。

## 研究方法與驗收成果

| 日期與環境 | 驗收結果 | 證據 |
| --- | --- | --- |
| 2026-11-29，Windows、Docker、本機 Ollama，117 官源版本、1,624 向量 | 混合查詢回傳 202639611，從原件核對 19 請求項、122 段 | [實測](docs/TESTING.md#研究進度與產品比對) |
| 2026-11-29，同分支本機測試環境 | 169 項 Python 單元／API、27 項一般 Playwright，另 3 項真實產品保存及報告通過 | [測試](docs/TESTING.md#研究進度與產品比對) |
| 2026-11-29，隔離 Nginx | PWA 10 項通過，涵蓋三種 Chromium 尺寸與 Firefox、WebKit，Chrome／Edge 安裝資格通過 | [PWA 驗收](docs/TESTING.md#web-first-與-pwa-驗收) |
| 2026-11-29，GitHub Ubuntu，d7bf32e | PostgreSQL 整合、前端、E2E、背景搜尋與 HTTPS 檢查通過 | [CI](https://github.com/Johnnnny0823/RAG/actions/runs/46263493293) |
| 2026-11-29，ab4a938，固定官源與 CPU Ollama | 官源流程、向量、原文及私人報告驗收通過 | [完整官源 E2E](https://github.com/Johnnnny0823/RAG/actions/runs/46236735089) |

本機驗收使用 qwen3-embedding:0.6b（摘要開頭 ac6da0dfba84）與 qwen2.5:1.5b（65ec06548149）。完整摘要及模型設定見[驗收指令](docs/TESTING.md)，程式會檢查設定的權重摘要。測試列為既有執行紀錄，README 重構本輪另檢查文件與擷取畫面。

評估器支援 Keyword、Vector 與 Hybrid＋Reranking，記錄 Precision@10 保守下限、候選池 Recall@10、nDCG@10、MRR、P50／P95。引用另核對文件、XPath、字元區間與雜湊。模型用量記錄呼叫、token 與耗時，金額及耗電尚未量測。

34 組候選仍待人工相關性複核，AI 初評保留暫定標記，專利專業驗證亦待安排。已知文件回找集含 50 份官源、200 筆由 AI 依請求項改寫的工程查詢，開發與保留集按申請案分離。完整逐筆報告呈現重排成本與詞彙限制。這些小規模實驗的適用範圍限於固定語料及題庫。[評估方法、分數與模型用量](docs/EVALUATION.md)

## 資安與工程實踐

本專案將「**私人研發隔離**」與「**證據可追溯性**」列為核心設計：

- **同源認證與帳號隔離**：FastAPI 同源 API 搭配 Nginx 反向代理與可選 Local HTTPS/TLS，私人研究歷史與背景搜尋紀錄依帳號隔離，並支援匯出與刪除。
- **本機模型與 Digest 校驗**：Ollama 可部署於受控本機環境，啟動與測試時驗證設定的模型權重摘要（如 `qwen3-embedding:0.6b`、`qwen2.5:1.5b`），未公開構想不外流至第三方雲端。
- **公開探索同意邊界**：Product Intelligence 僅在使用者明確確認公開關鍵詞後，才向 GitHub 與臺灣 App Store 查詢公開候選。
- **工程驗證體系**：`AGENTS.md` 與 `HANDOFF.md` 維護工程契約與交接紀錄，資料庫透過 Alembic 遷移演進，來源雜湊與引文定位各自具備獨立回歸測試與 GitHub Actions CI 閘門。

## 安裝與快速啟動

需要 Docker Engine／Docker Desktop Linux 容器及 Compose v2，開發檢查使用 Python 3.12、Node.js 22.12+。從 Repository 根目錄執行。已有 .env 時請沿用既有設定。

~~~powershell
Copy-Item .env.example .env
docker compose up -d --build --wait --wait-timeout 180
python scripts/smoke.py
~~~

開啟[研究頁](http://127.0.0.1:5173)及 [OpenAPI](http://127.0.0.1:8000/docs)。啟動順序為 PostgreSQL、Alembic、API、Web。範例密碼供本機開發，部署前設定自己的密碼。

**新環境從空語料啟動。** 自然語言搜尋需要匯入 TIPO、建立詞彙及向量索引並配置 Ollama。依 SETUP 設定 EMBEDDING_URL、EMBEDDING_MODEL、EMBEDDING_DIGEST 與對應 ANALYSIS_*。模型 URL 須能從容器連線，主機 Ollama 可依環境使用 host.docker.internal。模型的下載、記憶體、運算與電力由部署環境負擔。

[官方語料展示](docs/DEMO.md) · [固定樣本重建](docs/TESTING.md#自動建立固定官方樣本) · [模型與部署設定](docs/SETUP.md)

~~~powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m ruff format --check .
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m pytest -q
npm ci --prefix apps/web
npm run lint --prefix apps/web
npm run build --prefix apps/web
~~~

整合測試及 Playwright 需要專用測試環境，指令見 TESTING。原本的遷移、停止服務、評估、工作台操作及歷史實測數據保留於[本機指南](docs/LOCAL_GUIDE.md)。

PWA 使用同一網站。在支援的瀏覽器及安全來源下，可按「安裝 PatentScope AI」或用瀏覽器安裝選單。離線顯示提示，研究 API 需要服務可用。桌面安裝啟動與實體手機需另外驗收。HTTPS 部署應使用受信任憑證。[PWA 教學](docs/LOCAL_GUIDE.md#從瀏覽器安裝至桌面)

## Development Status 與 Roadmap

| 狀態 | 範圍 |
| --- | --- |
| 已完成工程驗收 | M0–M4 基礎、官源、檢索、證據與研究 UI；私人報告、帳號隔離；獨立產品研究流程 |
| 下一版本 | 人工評估收尾、特徵與排序品質、產品來源覆蓋及需求線索 |
| 待驗證 | 34 組人工相關性複核、專利專業審查、使用者價值、對外主機與完整桌面安裝啟動 |
| 未來規劃 | 國際語料、跨語言研究、構想版本比較、完整 Build vs. Adopt 與 Coding 整合 |

| 階段 | 下一步 | 驗收方向 |
| --- | --- | --- |
| 短期 | 深化兩區分流、拆解品質、擴充官源與產品來源、加強引用測試 | 從構想到來源和報告可重現 |
| 中期 | 擴大人工評估集，邀請學生、開發者、工程師及專業人士試用，改善痛點、差異化及採用建議 | 比較固定標註指標，觀察任務完成率、整合成本與回饋 |
| 長期 | 國際與跨語言、跨領域工作台、構想版本、私人研發及 AI Coding 整合 | 各項先核對資料條件再建立驗收 |

維持 Web-first。Electron 是未來選項，可評估本機 Ollama 管理、離線語料、本機文件與背景任務。希望逐步成為開發者開始建立產品之前，可持續累積證據的研究工具。[完整進度](docs/PROGRESS.md)

## 相關文件

| 文件 | 內容 |
| --- | --- |
| [操作指南](docs/LOCAL_GUIDE.md) / [展示](docs/DEMO.md) | 原 README 操作、廢水示例、工作台及評估指令 |
| [SETUP](docs/SETUP.md) | 模型、匯入、TLS、部署與備份 |
| [ARCHITECTURE](docs/ARCHITECTURE.md) / [DATABASE](docs/DATABASE.md) | 模組、資料邊界與關聯設計 |
| [DATA_SOURCES](docs/DATA_SOURCES.md) / [API](docs/API.md) | 來源與契約 |
| [EVALUATION](docs/EVALUATION.md) / [TESTING](docs/TESTING.md) | 方法、數據、環境及重現 |
| [PROGRESS](docs/PROGRESS.md) / [HANDOFF](docs/HANDOFF.md) | 進度與接續工作 |
| [DECISIONS](docs/DECISIONS.md) | 架構決策 |
| [AGENTS](AGENTS.md) / [CLAUDE](CLAUDE.md) | AI 協作契約 |

## 授權與第三方資料

程式碼授權由維護者確認中，目前尚未提供專案 LICENSE。第三方套件與官方資料各自保留原授權及顯名要求，見 [第三方說明](docs/THIRD-PARTY.md)。

## 系統限制與研究責任

範圍限於已匯入且可解析的資料，部分 PDF 是掃描影像，法律事件的來源日期與涵蓋也需個別核對。查無結果無法證明新穎性。排序、描述線索或 AI 比對不能直接作成可專利性、侵權或法律狀態判定，正式法律問題應由相關專業人員審查。

產品來源為限量樣本，可能失效或限流。議題只是觀察線索，市場缺口、付費意願與規模需要訪談及實測。私人構想的保護取決於模型端點、主機權限、TLS 及部署設定，應確認實際資料路徑。

## 開發者的話

投入大量時間之前，我希望先理解既有技術、產品與使用者需求，再思考自己的構想能提供什麼價值。

AI 讓個人有能力完成更大的開發工作，也讓我更重視問題的選擇、證據的品質與差異化的理由。我希望透過這個專案，持續探索 AI 如何協助我們思考應該開發什麼，以及如何驗證它值得被做出來。

**Research Before You Build.**
