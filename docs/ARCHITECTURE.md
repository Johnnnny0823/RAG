# 系統架構

PatentScope AI 由 React 前端、FastAPI、背景工作程序、PostgreSQL 及部署者自管的 Ollama 模型服務組成。Compose 管理應用程式及資料庫，Ollama 可在受控主機獨立執行。實作規格見 [AGENTS.md](../AGENTS.md)。

```mermaid
flowchart LR
    U[瀏覽器] --> W[Web：Vite 開發伺服器或 Nginx 靜態檔]
    W -->|/api/v1 同源代理| A[FastAPI]
    A --> D[(PostgreSQL + pgvector)]
    A -->|嵌入、拆解、比對、重排| O[Ollama 本機模型]
    J[背景工作程序] -->|認領已保存搜尋與 PDF 工作| D
    J -->|背景檢索與重排| O
    T[TIPO 官方 FTPS／HTTPS] -->|下載並核對雜湊| I[匯入指令]
    I --> S[原始物件目錄]
    I --> D
    X[索引指令] --> D
    X --> O
```

## 模組

| 路徑 | 職責 |
| --- | --- |
| `apps/web` | React、TypeScript、Tailwind。單頁研究工作台，所有資料來自 API。`e2e/` 是 Playwright TypeScript 測試。 |
| `services/api` | REST 路由、Pydantic 結構、帳號驗證與統一錯誤格式。 |
| `services/ingestion` | TIPO 下載、XML 解析、原始物件保存、批次匯入與回溯驗證。 |
| `services/retrieval` | 繁中斷詞、詞彙與向量索引、RRF 融合、重排、技術特徵與證據處理。 |
| `database/migrations` | Alembic 遷移。資料表見 [資料庫設計](DATABASE.md)。 |
| `scripts` | 冒煙測試、評估與測試語料種子。 |
| `evaluation` | 檢索評估的查詢與待人工複核的候選池。 |

## 離線匯入

1. `services.ingestion.download` 以驗證憑證的 FTPS 取得期別索引與個案 XML。
2. `import_issue` 把原始檔依 SHA-256 存入物件目錄，解析後在單一交易寫入申請案、文件版本、請求項、段落與來源關聯。相同輸入重跑會重用既有批次。解析失敗的檔案隔離並保留錯誤。
3. `verify_document` 從資料庫連回原始檔重新解析，逐項比對請求項與段落。
4. `index_lexical` 與 `index_semantic` 為尚未處理的文件版本建立索引，可重複執行。

匯入與索引可由操作員啟動，發明公開及公告最新卷期也可用 Compose 的 `patent-refresh` 選用服務定期更新。兩種來源各自核對卷期，都沿用 `run_pipeline` 記錄匯入與索引階段，研究工作台的管理員可以唯讀監控狀態。[匯入操作](SETUP.md#官方匯入與索引監控)

## 線上檢索

1. `POST /queries/analyze` 用本機模型草擬技術特徵，使用者可以編輯。
2. `POST /patents/search/hybrid` 以原始查詢和已確認的特徵詞分別跑詞彙與向量檢索，各取前 100 筆，以 RRF（k=60）融合，再依公開號與文件階段去重。可選擇用本機模型重排前幾筆，原始融合名次會保留。
3. `POST /patents/{id}/compare` 為每項特徵在同一文件版本找原文。字詞找不到片段時可用同版本向量索引候選；引文由伺服器依原文位置擷取並核對。
4. 登入後，「搜尋並保存」與私人 PDF 由 PostgreSQL 持久工作佇列處理，前端輪詢進度。預覽搜尋與技術比對仍透過同步 API。保存的搜尋包含候選排行、模型設定與索引涵蓋資訊。

使用者可另外下載自己的研究資料 JSON，內容涵蓋已保存的專案、候選、比對、收藏與 Session 訊息。[API 契約](API.md)

## App 產品研究

舊版 `research.tsx` 的 App 模式只改範例和提示文字，仍呼叫 `services/api/queries.py` 的專利特徵 schema 與 `services/api/patents.py` 的 TIPO Hybrid Search。保存後仍走專利歷史 `search_runs` 和專利報告 `report_jobs.py`。因此結果內容自然偏向請求項與技術位置。

現在由 `product-research.tsx` 與 `services/product_intelligence/` 處理產品需求、公開來源探索、描述重疊、議題標題、缺口假設與驗證。產品模型提示只用本機 Ollama，並校驗每個擷取描述及依據在原構想內。公開來源資料只進入可重現的比對規則，不放入模型提示。以 `/api/v1/product-research` 和獨立資料表保存。已保存的產品研究與報告都以帳號查核。

| 來源 | 取得方式及限制 |
| --- | --- |
| GitHub | 公開 REST Search 與 repository issues。匿名搜尋上限 10 次／分鐘，基本額度 60 次／小時，程式預留餘量。每查詢讀至多 4 個儲存庫，每輪最多檢查 2 個候選的公開議題。授權標記仍需回到儲存庫確認，最近推送日期只是維護線索。 |
| Apple App Store | 固定臺灣店面的 iTunes Search `entity=software`，每查詢最多 4 筆，不收集圖像、影音或 App Store 評論。上架價只是該店面回傳的價格，不代表訂閱或整體商業模式。 |
| 產品官網 | 顯示來源列出的首頁連結，供使用者人工核對。服務不會自動拜訪任意網址或抓取第三方官網內容。 |

2026-11-29 核對公開文件與實際回應。[GitHub Search](https://docs.github.com/en/rest/search/search) · [GitHub 額度](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) · [GitHub 議題](https://docs.github.com/en/rest/issues/issues#list-repository-issues) · [GitHub 使用條款](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) · [Apple software 查詢範例](https://developer.apple.com/library/archive/documentation/AudioVideo/Conceptual/iTuneSearchAPI/SearchExamples.html) · [Apple Search API 條款](https://performance-partners.apple.com/search-api)

## 資料邊界

- 公開專利資料：API 只回傳來源為正式資料集且解析成功的文件。匯入工作進度限管理員查閱。
- 私人研究資料：專案、搜尋、收藏、Session。每次查詢以帳號 UUID 限定，跨帳號存取回傳 404。
- 模型服務：查詢文字和被比對的專利原文會送到設定的 Ollama 位址。處理未公開構想前，部署者須把模型服務限制在受控的網路內。
- 操作日誌：主要 API 寫入、私人下載及背景工作完成會記錄已知結果和時間。API 記錄路由樣板，避免保存實際路徑參數或請求內容。
- 帳號操作歷程：註冊、研究資料匯出及背景搜尋送出可由登入者查閱。帳號刪除時一併清理。

## 部署

- 開發：`docker-compose.yml`，含 Vite 開發伺服器與本機連接埠。
- 靜態部署：加上 `docker-compose.deploy.yml`，由 Nginx 提供編譯後的前端、同源 API、內容安全政策與入口速率限制，只有 Web 綁定回環位址。
- HTTPS 部署：再加上 `docker-compose.tls.yml`，以部署者提供的憑證開啟 HTTPS。
- 測試：加上 `docker-compose.test.yml`，使用獨立資料庫 `patentscope_test`。

HTTPS、速率限制及備份還原已有隔離環境驗收。外部網域、代理拓樸、憑證續期與正式環境復原需在目標主機驗證。[環境設定](SETUP.md)

## 瀏覽器與未來桌面封裝

專利研究與 App 產品研究共用同一套 React／TypeScript 前端、FastAPI 及 PostgreSQL／pgvector。PWA 是瀏覽器提供的安裝方式。瀏覽器支援站內安裝事件才顯示按鈕。Service Worker 只快取固定靜態資產與有雜湊的前端檔案，離線時顯示說明。搜尋及私人紀錄透過同源 API 讀寫。

Electron 屬未來選項，可在既有前端之外封裝本機 Ollama 模型管理、離線專利語料、本機文件處理、私人構想保護及背景工作。需要作業系統權限時，由桌面容器集中處理並提供有限的介面，研究元件繼續使用可替換的服務介面。

## 目前沒有的部分

- 自動發現跨年或換卷的起點。指定起始卷期的同卷自動補匯見 [排程自動補期](SETUP.md#排程自動補期) 與 [歷史異動公報補匯](SETUP.md#歷史異動公報補匯)。
- 外部稽核儲存。
- 語料快照版本化：保存的搜尋保留當時的候選與分數，但無法以舊語料重跑。
- 經人工標註的檢索品質評估，見 [檢索評估](EVALUATION.md)。
