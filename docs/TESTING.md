# 測試與驗收

## 2026-11-30 V1.0 隔離結案驗收

main 1507686 通過 Ruff、169 項 Python、前端 lint／typecheck／build、15 項隔離 PostgreSQL、27 項一般 Playwright、6 項真實專利、3 項真實產品與 10 項 PWA。正式資料庫 0023 的備份還原後升級 0024，32 張原表內容指紋相符，23 份官源原件核對通過。隔離 HTTPS 及官源索引冒煙通過。其後使用者同意正式更新，18443 的專利 6 項、產品 3 項與 PWA 6 項亦通過，原 32 表內容指紋在測試清理後仍相符。瀏覽器以精確憑證 pin 驗收，未修改 Windows CA 信任。詳見 [Release Review](RELEASE-REVIEW.md)。

## 研究進度與產品比對

2026-11-29，`pytest -q --ignore=tests/integration` 共 169 項通過，含 NDJSON 階段、原文命中與無證據情況。Ruff、前端 lint 及建置通過。無模型隔離環境 18306 的一般 Playwright 27 項通過，另外 3 項真實產品案例在封裝預覽 18308 單獨執行且全數通過，含進度事件順序、私人快照及報告。

在 18308 以 AI 自律管理的四條需求查 GitHub 和臺灣 App Store，逐次收到來源進度 1/4 至 4/4，再收到整理和產出階段。16 個候選中有 3 個 App 的公開描述含「專注時間」，另以瀏覽器展開 Forest 引文及來源連結。專利混合檢索「光硬化性樹脂組成物」回應 HTTP 200，首筆公開號 `202639611`，詞彙與向量範圍各 117 個官方文件版本。這次測試核對功能及引文，人工相關性評估另列待辦。

## Web-first 與 PWA 驗收

2026-11-29，使用重建的 Nginx 封裝預覽 `http://127.0.0.1:18308` 執行下列指令。

```powershell
$env:PATENTSCOPE_E2E_URL = 'http://127.0.0.1:18308'
$env:PATENTSCOPE_E2E_DEPLOY = '1'
$env:PATENTSCOPE_E2E_CROSS_BROWSER = '1'
npm run test:e2e --prefix apps/web -- pwa.spec.ts
```

10 項通過，涵蓋桌面、平板與手機模擬的 Chromium，以及桌面 Firefox、WebKit。確認 Manifest 回應類型、安裝識別、兩款 PNG 尺寸、專利和 App 產品入口、Service Worker 接管、公開 API 與私人產品歷史 API 皆走網路、離線備援和重新連線。另以 Windows 上的 Chrome 和 Edge 各開一個暫用設定檔檢查，兩者均回報零個安裝資格錯誤。未操作作業系統的安裝確認及桌面啟動，也未測實體手機。

`npm run lint --prefix apps/web` 與 `npm run build --prefix apps/web` 通過。一般 Playwright 在 API 與資料庫相連的隔離預覽 18306 執行，27 項通過，3 項真實外部來源案例按配置略過。這 3 項另在 18308 以 `PATENTSCOPE_E2E_PRODUCT_LIVE=1` 對 `product-research.spec.ts --grep product-live` 單獨執行且全數通過，使用 GitHub／Apple 實際來源，驗證保存、重開、下載與匿名隔離。已載入真實 TIPO 樣本的隔離環境 18298 以 `PATENTSCOPE_E2E_TIPO=versions` 重跑 `patent-number.spec.ts`，公開及公告版本查詢 3 項通過。本輪未重算檢索品質，人工複核仍列待辦。

每次功能變更先跑相關單元及 API 測試，再用隔離 Compose 專案與測試帳號驗證瀏覽器流程。不得將測試資料匯入正式索引。官方樣本的來源和重建方式見 [資料來源](DATA_SOURCES.md) 與 [環境設定](SETUP.md)。

```powershell
.venv/Scripts/python -m ruff format --check .
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m pytest -q
npm run lint --prefix apps/web
npm run build --prefix apps/web
```

| 檢查 | 執行方式 | 目前驗證範圍 |
| --- | --- | --- |
| HTTP 冒煙 | `python scripts/smoke.py --api <API> --web <Web>` | API 存活、資料庫就緒、同源代理與首頁。 |
| 靜態部署 | `python scripts/smoke.py --api <Web> --web <Web> --deployment` | Nginx 編譯頁、同源 API、內容安全政策及瀏覽器安全標頭。官方遠端工作使用部署覆蓋檔後執行。 |
| 入口速率限制 | 在隔離部署的冒煙命令加上 `--deployment-rate-limit` | 使用空請求驗證兩個分組的 HTTP 429 和 JSON 錯誤契約，也驗證就緒與工作進度請求仍抵達 API。需從配額尚未用完的本機來源執行。 |
| HTTPS 部署 | `python scripts/smoke.py --api <HTTPS> --web <HTTPS> --deployment --ca-file <測試 CA 憑證>` | 驗證憑證與主機名稱、首頁、同源 API 及尾斜線重新導向。公開 CA 已在本機信任時可省略 `--ca-file`。 |
| 真實資料回歸 | [SETUP](SETUP.md) 的匯入及 `verify_document` | 核對 XML、文件版本、請求項與說明書。 |
| 私人研究流程 | [Playwright CLI 驗收](SETUP.md#m4-瀏覽器驗收) | 帳號隔離、檢索、比對、保存、刪除及 PDF 下載。 |
| 評估 | [檢索評估](EVALUATION.md) | 三種檢索基線與引文完整性，人工評分待完成。 |
| 部署 | [靜態前端部署](SETUP.md#靜態前端部署) | 2026-11-09 以新資料卷驗證 Nginx、遷移、官方 XML 匯入、索引及瀏覽器下載。 |

測試失敗時先保留錯誤訊息與相關 API 回應、畫面、Trace 或服務日誌。修正後重跑失敗案例及相關回歸。同一根因最多自主修復三輪，仍失敗則記錄原因與復現步驟。只使用公開測試輸入及測試帳號，避免保存真實憑證或私人構想到除錯產物。

功能驗收需具備可執行的實作、前後端及資料庫整合、相關單元與 API 測試、可重跑的關鍵瀏覽器流程，以及 PROGRESS 和 HANDOFF 的實測紀錄。無法驗證的項目應標明待驗證。

## 第二階段技術特徵回歸

在獨立的 patentscope-quality 專案使用既有固定官方語料，依 [官方樣本](#自動建立固定官方樣本)重建。以 README 的廢水為公開測試構想。新增單元測試核對模型遺漏時保留原句、拒絕虛構描述和未出現的中文檢索詞、保留複合條件，以及 1,200 字輸入尾端與搜尋／比對上限。瀏覽器案例檢查多步驟拆解，編輯其中一項、加入第 6–8 項，再核對搜尋請求和實際套用的特徵 ID。

測試輸入、資料庫及瀏覽器產物只在隔離環境。首次 Python 測試使用 Windows 的共用暫存路徑，因讀取權限失敗。改用隔離的 --basetemp 後，150 項通過、14 項 PostgreSQL 整合另跑。Ruff 格式與 lint、前端 lint 與正式建置均通過。 專用 patentscope_test 資料庫在埠 18287 通過 14 項 PostgreSQL 整合。隔離 Web 埠 18286 的桌面、平板與手機 Chromium 各通過官源流程及新增複合構想流程，共 6 項。

## 第二階段官方擴充重現

先用 [固定官方樣本](#自動建立固定官方樣本)建立專用 Compose 專案，並指定同一份下載快取。針對第 024019 期索引前 65 筆個案查閱官方清單。這批包括集成學習、半導體記憶體、馬達控制和機械加工文件，維持官方索引的原始順序。

```powershell
$cache = (Resolve-Path .patent-data/quality-fixture).Path
$source = 'ftps://ftp.tipo.gov.tw/InventionPubXML/115/InventionPubXML_024019'
$compose = @('--env-file', '.env.example', '-p', 'patentscope-quality')
$mount = $cache + ':/inputs'
python -m services.ingestion.import_issue --index "$cache/index.xml" --index-source-url "$source/index.xml" --batch 024019 --manifest "$cache/index_all.xml" --manifest-url "$source/index_all.xml" --objects "$cache/objects" --limit 65 --verified-tipo --fetch-only
python -m scripts.verify_tipo_snapshot evaluation/tipo_024019_expansion.json $cache
$import = @('run', '--rm', '--no-deps', '-v', $mount, 'migrate', 'python', '-m', 'services.ingestion.import_issue', '--index', '/inputs/index.xml', '--index-source-url', "$source/index.xml", '--batch', '024019', '--manifest', '/inputs/index_all.xml', '--manifest-url', "$source/index_all.xml", '--objects', '/inputs/objects', '--limit', '65', '--verified-tipo', '--cache-only')
docker compose @compose @import
docker compose @compose @import
docker compose @compose run --rm --no-deps migrate python -m services.retrieval.index_lexical
docker compose @compose run --rm --no-deps migrate python -m services.retrieval.index_semantic --batch-size 24 --request-timeout 180
```

只在測試專案執行。驗證器會比對索引、清單、官方路徑及每份 XML 的 SHA-256。下載期間兩次 FTPS 425 經既有退避後恢復，65 份均成功取得。匯入的 65 份中，60 份可保存全文、5 份個案解析隔離且保留書目摘要。第二次匯入回傳 reused: true。兩種索引都覆蓋 160 個版本，新增 43 個全文版本、2,602 個詞彙索引片段及 2,635 筆向量。

用 verify_document 從原件核對 202640439 的 16 項請求項及 98 段說明書、202640992 的 16 項及 54 段、202640842 的 24 項及 14 段。同源 Web API 以「弱分類器」搜尋全文，回傳 202640439。原有 I941082 仍只有請求項範圍。另以桌面 Chromium 驗證 202640439 的書目版及全文版各自可開啟，詳情顯示 16 項請求項、98 段說明書及個案官方查詢連結。

## 官源引文支持回歸

在已索引固定 TIPO 樣本並啟動本機分析模型的隔離站，執行以下兩套檢查。第一套用公開 202639448 的全文及書目兩版本跑六項支持案例，核對模型降低否定誤判與多條件過度支持。第二套沿用既有的原文完整性與版本檢查。

```powershell
python scripts/evaluate_citations.py --api http://127.0.0.1:18285 --support-cases
python scripts/evaluate_citations.py --api http://127.0.0.1:18285
```

本次六項支持案例與六段原文引文均通過。擴充語料上重跑既有桌面 Chromium 官源 PDF 案例，通過搜尋、引文、保存與下載。pytest 全套 160 通過，14 項為條件式跳過的 PostgreSQL 整合，另見第二階段獨立資料庫紀錄。對應單元測試涵蓋正向與反向否定、複合條件、無關引文和保留不確定判定。Official patent E2E 的 full 模式加入支持案例，失敗時保留 JSON；已在 [GitHub 官方完整工作流程](https://github.com/Johnnnny0823/RAG/actions/runs/46178604736)（712cbea）通過。工作流程涵蓋實際 TIPO 取件、索引、證據支持、工作台與私人 PDF。選用的公報原件 PDF 測試未在本次遠端執行。[一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46179870364)（8304dfa）也已通過。

## 完整已知文件分批與排隊量測

使用 [第 024019 期擴充後](#第二階段官方擴充重現)的獨立 PostgreSQL，依 SETUP 設定 PG 與本機分析及嵌入模型。先前的試點報告仍保留，以下使用獨立的凍結資料：

```powershell
$data = 'evaluation/tipo_known_items_024019.json'
$root = '.patent-data/quality-known-50'
foreach ($split in @('development','holdout')) {
  $count = if ($split -eq 'development') { 80 } else { 120 }
  $parts = @()
  for ($offset = 0; $offset -lt $count; $offset += 8) {
    $folder = Join-Path $root ('{0}-{1:000}' -f $split, $offset)
    if (!(Test-Path (Join-Path $folder 'known-items.md'))) {
      python -m scripts.evaluate_known_items $data --split $split --offset $offset --limit 8 --output $folder
      if ($LASTEXITCODE -ne 0) { throw 'Known-item shard failed' }
    }
    $parts += Join-Path $folder 'known-items.json'
  }
  python -m scripts.evaluate_known_items $data --split $split --output (Join-Path $root $split) --merge @parts
  if ($LASTEXITCODE -ne 0) { throw 'Known-item merge failed' }
}
python -m scripts.benchmark_search_queue --api http://127.0.0.1:18285 --repeats 3 --output .patent-data/quality-queue-diagnostics.json
```

25 批實際完成。重新合併開發集 10 批與保留集 15 批，分別核對 320 與 480 筆記錄，無失敗或略過。以程式從相同分批 JSON 重建報告，與發布的 [JSON、CSV、Markdown](EVALUATION.md#已知專利-50-份與背景工作時間) 逐位元組一致。每批先驗證快照，完成後輸出 JSON、CSV、Markdown。合併需要該集合完整的四種模式。用 --rerank-limit 4 測重排候選數時，另開輸出目錄且只使用開發集。背景基準用合成帳號測量，工作時間取自資料庫記錄，包含模型與保存，不含瀏覽器輪詢。輸出不含帳號、密碼、Token 或私人研究資料。另重跑官源版本切換，桌面、平板和手機 Chromium 共 3 項通過。

### 詞彙條件試驗

使用同一隔離 PostgreSQL 與既有環境變數，執行 python -m scripts.benchmark_lexical_exploration evaluation/tipo_known_items_024019.json --output .patent-data/quality-lexical-exploration.json。報告含 80 筆開發查詢的四種條件、實際候選數、SQL 往返時間與首例查詢計畫。預設使用開發集，比對固定快照後以唯讀交易執行。完成開發集選型後，以 --confirm-fallback 及新輸出檔驗收保留集。該模式只比較既有嚴格條件與凍結的回退方案。實測完成 120 筆對照。

### 既有人工複核表重建

在相同隔離 API 以 python -m scripts.export_review_packet --api http://127.0.0.1:18285 --pool evaluation/tipo_official_117_review.json --output .patent-data/quality-review-packet.html 重新匯出。離線 HTML 的嵌入資料與原始候選池相等。34 組固定文件版本、複核者空白及待複核狀態均通過檢查。這份工具供日後獨立判讀，AI 初評仍保留原分類。

第二階段之後以同一指令輸出到 .patent-data/quality-review-packet-v2.html。在 Chromium 打開新檔並匯入既有 AI 草稿，34 筆建議全部維持摺疊，34 個分數、理由欄和複核者欄均維持空白。離線 Playwright 回歸使用明示測試資料驗證填寫、匯出及重新匯入草稿；Pytest 確認只變更標籤狀態不足以把 AI 資料當作人工複核。

## App 產品研究驗收

- 一般 Playwright 27 項通過，包含同一構想依區域呼叫產品與專利路由、同意前阻擋搜尋，以及來源失效和無結果同時顯示。產品路由在瀏覽器測試使用明示 fixture。專利路由仍打隔離 API。
- 隔離 PostgreSQL 15 項通過，空卷遷移至 `0024_product_research`，驗證產品歷史、明細、報告及帳號匯出。第一次指定了錯的測試資料庫名，改用專用 `patentscope_test` 後完整重跑。Windows 預設 pytest 暫存目錄另遇到權限錯誤，改用專案內專用 `--basetemp` 後重跑。
- `python scripts/smoke_product_research.py --api http://127.0.0.1:18308 --allow-external --output .patent-data/product-intelligence/live-four-cases-final.json` 實測兩個來源。AI 自律、智慧冰箱、AI 履歷、IT 資產管理分別取得 8、8、7、7 筆候選，及 10、0、4、5 則議題標題。首次智慧冰箱泛用詞帶回食物銀行專案，改用較精準的 `fridge inventory` 重查。IT 資產回應仍含待核對項目。計數衡量來源回應及候選範圍。
- 以實際瀏覽器勾選對外查詢後找到 FridgeBuddy、NoWaste 等候選，核對頁面候選卡、矩陣及下一步。截圖 `.patent-data/product-intelligence/live-product-results.jpg`。本機模型首次未取得可核對草稿，已加入逐字擷取規則備援，結果有獨立標示。 實際自律管理構想在模型逾時後回傳 `rules`，取得目標客群、痛點與兩項功能，四段描述均可在輸入逐字核對。
- 目前的市場覆蓋限於 GitHub 儲存庫與議題、臺灣 App Store 上架資料。官網正文、商店評論、跨來源重複產品辨識及比較品質須繼續驗證。

### 產品研究最終驗收

`pytest -q --ignore=tests/integration --basetemp <專用目錄>` 為 168 passed；獨立 PostgreSQL 為 15 passed。一般 Playwright 27 passed。封裝 PWA 為 3 passed。前端 lint、型別檢查、建置與 Ruff 全部通過。既有 Starlette/httpx 測試介面有 1 則棄用警告。

設定 `PATENTSCOPE_E2E_PRODUCT_LIVE=1`，以 `PATENTSCOPE_E2E_URL=http://127.0.0.1:18308` 執行 `product-research.spec.ts --grep product-live`，桌面、平板與手機 3 passed。測試用合成帳號保存真實來源的研究，清除當前構想後從歷史重新開啟、下載並檢查 Markdown，核對匿名讀取被拒絕及專利歷史不混入。帳號在測試結尾清理。

| 要求 | 實際證據 |
| --- | --- |
| 產品領域分析 | 獨立 prompt 及需求 schema，產品來源只走固定 GitHub／Apple 來源。單元測試驗證虛構描述無法通過構想原文檢查。 |
| 真實來源、缺漏與失敗 | 四構想煙霧測試逐筆保留 URL、時間與來源狀態，fixture API 測試驗證空結果、限流、部分來源失敗。 |
| 對外隱私控制 | 同意前禁止搜尋，完整構想與公開詞相同則拒絕。傳輸測試核對只送使用者確認的公開詞。 |
| 產品對照與判讀 | 來源文字對應需求維度，判讀使用文字重疊及未知，議題原文連回來源。定位、取捨、驗證與量測方式隨需求產生。 |
| 歷史、報告與權限 | PostgreSQL 的雙帳號測試與實際來源瀏覽器保存／重開／下載流程。 |
| 專利回歸 | [ab4a938 的一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46236725850) 和 [官方完整 E2E](https://github.com/Johnnnny0823/RAG/actions/runs/46236735089) 成功。 |
| 資料庫 | 全新資料卷套用唯一 head `0024_product_research`，產品資料獨立於專利表，降版先檢查是否有研究資料。 |

這次工程驗收提供可追溯的有限產品樣本。產品競爭力、使用者痛點是否普遍及市場缺口仍須使用者研究。公開議題只採標題，未擷取商店評論或官網正文。

## App 構想與使用指南驗收

在隔離的 Compose 開發服務（18302）執行 Playwright 全套，共 24 項通過。新增斷言涵蓋 App 範例、進度提示在分析等待與失敗時的狀態、取消或確認清除、指南與歷史、匿名草稿帶入登入。測試延後送出真實分析請求，接收未設定模型的 503，確認畫面提供手動新增特徵的途徑。初跑發現工作台測試的頁首選擇器同時匹配站內指南，改為精確檢查 H1 後完整重跑通過。

在封裝預覽（18303）重跑 `PATENTSCOPE_E2E_DEPLOY=1` 的 PWA 測試，桌面、平板和手機 Chromium 共 3 項通過。用實際本機模型和固定官方語料操作課綱提醒 App，短範例拆出 3 項特徵，搜尋回傳公開 `202640450`、`202640462`、`202640887` 等官源候選。只驗證功能與來源，未對候選做人工相關性評分。較長的範例曾回傳 `ANALYSIS_UNAVAILABLE`，已改用成功的短範例；長描述若分析失敗，保留輸入並提示手動補特徵。

## 正式前端與 PWA 共用研究流程

在 CI 同型態的隔離 Compose 服務執行 `npm run test:e2e --prefix apps/web`。桌面、平板、手機 Chromium 共 18 項通過，涵蓋匿名首屏與工作台入口、工作台帳號與專案、範例查詢表單、進階篩選、逾時與重試。第一次平行工作共用 Playwright 輸出目錄，部分跡證被覆寫，另一次桌面註冊遇到 5 秒等待上限。以獨立輸出目錄完整重跑，未更改既有斷言。未啟動背景工作程序時，另執行 `PATENTSCOPE_E2E_PENDING_SEARCH=1` 的 `search-resume.spec.ts`，3 項均通過。

在 `docker-compose.deploy.yml` 的隔離封裝前端執行 `PATENTSCOPE_E2E_DEPLOY=1` 的 `pwa.spec.ts`，3 項通過。核對 manifest 從同一根路徑啟動、首頁入口存在、服務工作程序生效、離線提示與私人 API 無快取。實機安裝圖示未重跑。

將同一封裝前端接到已有 TIPO 資料的隔離測試 API，設 `PATENTSCOPE_E2E_TIPO=versions` 執行 `patent-number.spec.ts`，3 項通過。設 `PATENTSCOPE_E2E_TIPO=1` 的 `tipo-research.spec.ts` 在桌面、平板與手機合計 6 項通過（約 6 分半），含官方搜尋、引文查證、歷史與 PDF，以及多條件特徵分析。[GitHub 一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46232813472) 已通過。[官方完整 E2E](https://github.com/Johnnnny0823/RAG/actions/runs/46232857278) 已觸發，交付時仍在執行。

## Playwright TypeScript 冒煙測試

在獨立 Compose 專案執行，使用專用連接埠及新 PostgreSQL 資料卷。案例自行註冊合成帳號及新增測試專案，正常完成時透過 UI 刪除。若中途失敗，合成資料可能留在測試卷中。

```powershell
npm ci --prefix apps/web
npm exec --prefix apps/web -- playwright install chromium
$env:WEB_PORT = "18124"
$env:API_PORT = "18024"
docker compose --env-file .env.example -p patentscope-e2e up -d --build --wait
$env:PATENTSCOPE_E2E_URL = "http://127.0.0.1:18124"
npm run test:e2e --prefix apps/web
docker compose --env-file .env.example -p patentscope-e2e stop
```

2026-11-10 在獨立新卷通過兩項 Chromium 案例（桌面與 Pixel 7 模擬），涵蓋 readiness、未登入 API 拒絕、註冊、登入／登出、專案新增／修改／重新登入讀取／刪除及帳號刪除。首次桌面測試因登出按鈕名稱不符而逾時，修正定位後兩項通過。請勿同時從同一工作目錄啟動兩次測試，兩次執行會共用產物路徑。

同一套件另以未註冊的隨機地址連續登入失敗 5 次，確認第 6 次回傳 429、帶 `Retry-After`，且畫面顯示節流訊息。這個案例不建立帳號，失敗紀錄 15 分鐘後失效。PostgreSQL 整合測試另驗證節流期間正確密碼被拒、其他帳號不受影響，以及紀錄逾期後可登入並清除。2026-11-10 在全新資料卷（遷移至 `0010_login_failures`）跑 Chromium 三種裝置共 12 項通過。

CI 已加入 Chromium 測試步驟，失敗時保存 HTML 報告、截圖、Trace 與瀏覽器錯誤附件七天。Trace 可能包含合成測試憑證，僅允許對獨立測試環境執行。GitHub Actions 遠端執行尚待驗證。真實專利檢索、證據和 PDF 可另行執行下節的 TypeScript 測試。

## 真實 TIPO 資料的 TypeScript 回歸

Gemini 整合分支新增原文定位驗收。此套件會核對引文屬於指定文件版本，再按「定位並標記原文」，核對 `<mark>` 內的文字。若只驗收工作台、API 錯誤與安裝資訊，使用開發前端及隔離 API，於 `apps/web` 執行 `node node_modules/@playwright/test/cli.js test workspace.spec.ts search-errors.spec.ts`。將 `PATENTSCOPE_E2E_CROSS_BROWSER` 設為 `1` 可另跑 Firefox、WebKit。

離線驗收使用正式 Nginx 映像。測試步驟見 [Web-first 與 PWA 驗收](#web-first-與-pwa-驗收)。正式入口的 IP 限流冒煙與 API 登入限流案例使用不同階段，避免同一來源 IP 互相影響。

依 [SETUP](SETUP.md#靜態前端部署) 啟動專用 Compose 專案，匯入 24 卷 19 期索引與 `202639611` 全文，再建立詞彙與向量索引。確認模型設定含 embedding 和比對模型。官方下載指令與固定 SHA-256 見 [DATA_SOURCES](DATA_SOURCES.md) 及 [M1 樣本重現](SETUP.md#m1-官方樣本重現)。用 `verify_document 202639611` 核對原始物件和資料庫後，再執行：

```powershell
$env:PATENTSCOPE_E2E_URL = "http://127.0.0.1:18123"
$env:PATENTSCOPE_E2E_TIPO = "1"
.venv/Scripts/python -m pip install -r requirements-dev.txt
$env:PATENTSCOPE_TEST_PYTHON = (Resolve-Path .venv/Scripts/python.exe).Path
npm run test:e2e --prefix apps/web
Remove-Item Env:PATENTSCOPE_E2E_TIPO
```

2026-11-10 在已有官方樣本與本機 Qwen 的獨立部署驗證桌面及手機 Chromium，各通過一次。案例用公開的樹脂技術描述，確認混合檢索可保存、IPC／公開文件／申請人條件可用、詳情顯示官方資料集連結，且引文與同一文件版本的請求項、XPath、固定來源雜湊及 Unicode 字元區間吻合。PDF 驗證下載、檔名、媒體類型與私人快取標頭，並使用 pypdf 讀取下載檔，核對繁中標題、技術特徵、專利公開號、逐字引文、XPath、來源雜湊和官方連結註解。案例完成時刪除合成帳號及其資料。

GitHub Actions 可手動啟動 `Official patent E2E`。預設 `coverage=full` 先驗收官方資料，再啟動獨立網路內的 CPU Ollama，執行向量、混合搜尋、比較證據與 PDF 瀏覽器測試。選擇 `coverage=source` 可單獨驗收靜態部署、來源雜湊、精確號碼、詞彙檢索及三種裝置的 Chromium 號碼查詢。這個模式不啟動 Ollama，也不驗證模型功能。以 Poppler 渲染桌面案例的兩頁並目視核對，繁中可讀，長雜湊有換行，證據延續到第二頁。Windows 若無法寫入 HTML 報告目錄，可先將 `PLAYWRIGHT_HTML_OUTPUT_DIR` 設為本次專用的可寫目錄。

### 自動建立固定官方樣本

依 SETUP 設定兩個本機模型與其摘要，使用專用 Compose 專案和連接埠。種子腳本預設使用 `patentscope-tipo-e2e`，可用 `COMPOSE_PROJECT_NAME` 指定其他專案。它從官方 FTPS 取得 24 個檔案：第 24 卷第 19 期的 `index.xml`、`index_all.xml`、索引前 20 筆的個案說明書，以及第 53 卷第 28 期的公告封存索引。每個檔案的雜湊相符後才匯入。

匯入分三批：前 100 筆公開書目加 `202639611` 全文、前 20 筆的全文、公告 `I941082`。預期結果為 117 個文件版本，其中 17 份全文，3 份官方 XML 缺請求項編號而隔離。筆數不符時腳本會失敗，重跑時也會核對。接著從封存 XML 驗證 `202639611`、`202640162` 和 `I941082`，最後建立詞彙和向量索引。這份語料可執行 `PATENTSCOPE_E2E_TIPO=1` 與 `versions` 兩套案例。

建立索引後可獨立執行下列 API 驗收，並依實際連接埠調整 `--api`。官方 CI 在 Playwright 之前執行同一組命令。

```bash
python scripts/smoke_patents.py --official-e2e --api http://127.0.0.1:8000
python scripts/smoke_lexical.py --official-e2e --api http://127.0.0.1:8000
python scripts/smoke_semantic.py --official-e2e --api http://127.0.0.1:8000
```

此模式使用第 024019 期的光硬化樹脂及動態導通電阻案件，以及第 053028 期的公告。省略旗標則沿用舊雙期樣本，仍須匯入第 024018 期含 `202637274` 的書目。

### 新型與設計公告回歸

先依固定官方樣本驗證取得 `grant-053028.xml`。對獨立 Compose 專案掛載含該原檔的目錄至 `/inputs`，使用 `migrate` 容器執行 `python -m services.ingestion.import_issue --index /inputs/grant-053028.xml --index-source-url ftps://ftp.tipo.gov.tw/PatentIsuRegSpecXMLA/115/PatentIsuRegSpecXMLA_053028/index.xml --batch 053028 --grant-number M687984 --grant-number D246917 --verified-tipo`。重跑應回報 `reused: true`。再於同一專案執行 `python -m services.ingestion.verify_document <公告號> --grant-issue 053028`，分別驗證新型 16 項與設計 0 項請求項。要驗證詞彙檢索，匯入後重跑 `services.retrieval.index_lexical`。

將 `PATENTSCOPE_E2E_TIPO` 設為 `grant-types`，並設定隔離站的 `PATENTSCOPE_E2E_URL`，執行 `npm run test:e2e --prefix apps/web -- patent-number.spec.ts`。官方 GitHub Actions 在固定語料測試後加入這組案件，以保留各既有檢索測試的語料範圍。[來源與限制](DATA_SOURCES.md#同期新型與設計公告)

要驗證個案說明書，另準備[第 053030 期索引與全文清單](DATA_SOURCES.md#新型與設計個案說明書)，選取 `M688679`、`D247328`。依 [公告個案全文流程](SETUP.md#追蹤匯入及建立索引) 先匯入 S01 書目，再用同樣選案加上 `--manifest` 及 `--manifest-url` 匯入個案；使用先前下載快取時加 `--cache-only`。用 `verify_document <公告號> --grant-issue 053030 --grant-fulltext` 核對個案原件，並重跑詞彙索引。另設 `PATENTSCOPE_E2E_GRANT_FULLTEXT=1` 後，前述 Playwright 測試會核對新型 208 段、10 項請求項及設計 7 段、0 項請求項。

新型 `M688679` 個案的中英文摘要使用解析版 `tipo-issue-2`，重新匯入會建立獨立版本。`verify_document M688679 --grant-issue 053030 --grant-fulltext` 預設核對新版；舊版使用 `--parser-version tipo-issue-1`。前述個案 Playwright 也會核對新版顯示兩種語言的摘要。

語意與比對驗收使用一個全新的隔離資料庫，只匯入第 053030 期的 `M688679`、`D247328`，各保留一份 S01 及一份個案版，共四個版本。依 [模型設定](SETUP.md#m3-本機技術特徵驗收)設定本機 Qwen 嵌入及分析模型，依序執行詞彙、語意索引，再從主機執行下列命令。腳本核對改寫查詢在限定個案全文範圍的語意與混合順位、程式回查原檔雜湊，以及比對引文的 XPath 和 Unicode 字元區間。

```powershell
python scripts/smoke_grant_types_semantic.py --api http://127.0.0.1:18180
```

### 官方公告圖式回歸

以名稱獨立的 Compose 專案匯入第 053030 期 `M688679`、`D247328` 的 S01 與個案版本。匯入時使用 Compose 的 `PATENT_OBJECTS_DIR`，若重用已核對的下載快取，先將 `download-cache` 放入同一物件資料卷。圖式指令需指定個案版本 UUID、個案說明書 SHA-256、圖式 XML 序號及預期 JPEG SHA-256。固定樣本的值見 [圖式來源](DATA_SOURCES.md#新型與設計個案圖式)。

```powershell
python -m scripts.smoke_grant_drawings --api http://127.0.0.1:18181 --compose-project patentscope-official-drawings
$env:PATENTSCOPE_E2E_URL = 'http://127.0.0.1:18181'
$env:PATENTSCOPE_E2E_TIPO = 'grant-types'
$env:PATENTSCOPE_E2E_GRANT_DRAWINGS = '1'
$env:PATENTSCOPE_E2E_CROSS_BROWSER = '1'
npm run test:e2e --prefix apps/web -- patent-number.spec.ts
```

API 冒煙覆蓋錯版附加拒絕、官方取件、重跑去重、JPEG 原始位元校驗及跨版 404。瀏覽器驗證圖像實際解碼及同版 XPath 顯示。

### 設計 LOC 篩選回歸

在隔離庫匯入 `D246917`、`M687984` 的第 053028 期 S01 書目，依 [SETUP](SETUP.md#從官方公報書目補齊日期) 用同一期完整書目補入日期和 LOC。建立詞彙及向量索引，再以 `PATENTSCOPE_E2E_TIPO=loc` 執行 `npm run test:e2e --prefix apps/web -- gazette-dates.spec.ts`。案例輸入全形 `１３－９９`，確認候選、日期與詳情 LOC 顯示，改用 `00-00` 則呈現空結果。

隔離 API 驗收另以 `{"query":"載具","loc":"13-99"}` 跑詞彙、語意及混合檢索，三種模式皆回傳同一設計。保存搜尋後，回查 `request.loc` 並下載 PDF，驗證報告保留代碼 `13-99`。

### 衍生設計申請號回歸

依 [第 053028 期原件](DATA_SOURCES.md#原設計及衍生設計的編號與來源) 準備獨立庫，匯入 `--grant-number D246928 --grant-number D246929` 各一個 S01 與個案版本，再以 `gazette_dates --stage grant --year 115 --issue 053028 --include-other-grants` 核對日期和 LOC。使用 `grant_drawing` 對 `D246929` 的個案版本附加 `--figure 1`，個案 XML 和 JPEG 的 SHA-256 見資料來源。設定 `PATENTSCOPE_E2E_TIPO=derived-design`，執行 `npm run test:e2e --prefix apps/web -- patent-number.spec.ts`。案例比較原號與全形衍生號，確認各回傳兩個自身文件版本，並可開啟衍生設計說明書及圖式。

#### 2026-11-28 完整官源遠端驗收

`a303f44` 的[完整官源工作](https://github.com/Johnnnny0823/RAG/actions/runs/46077504467)結論為成功。固定官方語料核對雜湊後匯入，以 CPU Ollama 建立 117 個專利文件版本的 1,624 筆向量。索引步驟耗時 36 分 24 秒。語意 API 查回 `202640162` 與 `202639611`，兩個固定案例的目標文件均排第 1，另通過 IPC、模型識別、分頁與涵蓋率檢查。

Playwright 通過 PWA 離線隔離 1 項、發明公開與公告號查詢 3 項、全文引證與研究歷史及私人 PDF 5 項、版本分頁與重排序 12 項、新型與設計號查詢 3 項、法律異動 10 項。全文研究流程涵蓋桌面、平板及手機模擬的 Chromium，以及桌面 Firefox、WebKit。部署限流也通過。此次未啟用選用的 TIPO 公報 PDF 下載，該下載的獨立結果見下一節。私人研究報告是由 PatentScope 產出的檔案，另於研究流程驗收。

### 官方公報 PDF 回歸

以獨立 Compose 專案匯入上述固定官方語料後，可驗證同案的公開及公告 PDF。此測試先驗證錯版的附件請求在連線前遭拒。兩份 PDF 各實取一次，後續透過 `--replay-stored` 重跑，再用 API 核對去重及 XML 請求項來源。若智財局拒絕下載，首次取件關卡會依實際 HTTP 狀態回報失敗。

```powershell
python -m scripts.smoke_gazette_pdfs --api http://127.0.0.1:5173 --compose-project patentscope-tipo-e2e
$env:PATENTSCOPE_E2E_URL = "http://127.0.0.1:5173"
$env:PATENTSCOPE_E2E_TIPO = "versions"
$env:PATENTSCOPE_E2E_GAZETTE_PDFS = "1"
npm run test:e2e --prefix apps/web -- patent-number.spec.ts
```

遠端可在 `Official patent E2E` 選擇 `gazette_pdf=true`。搭配 `coverage=source` 可在未啟動 Ollama 的情況下驗收兩筆固定 PDF。核對時在資料寫入前要求 SHA-256 相符。API 測試查驗版本、頁碼、首頁文字與跨版 404，瀏覽器測試以證書號定位公告首頁。個案若已下架或內容變更，選用的 PDF 測試會失敗並須重查官方來源。核心 XML 與瀏覽器檢查會先跑，選用的 PDF 步驟仍會以原本的錯誤狀態回報。若必要官源檢查已成功，即使 PDF 步驟失敗，也會執行部署限流檢查。

2026-11-27 以 Windows Docker Desktop 的新 Compose 專案從空白資料庫遷移到 `0021_gazette_pdf_search`。`seed_tipo_e2e --offline --skip-semantic` 核對 24 件先前保存的官方 XML，再重建 117 個官方版本及 1,560 個詞彙索引片段。`smoke_gazette_pdfs` 隨後從智財局首次下載兩份 PDF、核對錯版與原始 XML，並實跑離線回填及 PDF 詞彙檢索。Chromium 桌面／平板／手機、Firefox 及 WebKit 共五項號碼查詢測試通過。要加跑 Firefox 與 WebKit，請設定 `PATENTSCOPE_E2E_CROSS_BROWSER=1`。

2026-11-28，同一組公報的[遠端執行](https://github.com/Johnnnny0823/RAG/actions/runs/46079497499)完成固定 XML 雜湊檢查、匯入及詞彙 API，但在取得 `202640162` 的個案 JSON 時收到 HTTP 403（`text/html`）。該次走不到 PDF 下載及瀏覽器。同期在本機直接使用相同來源檢查，公開 `202640162` 的 22,539 bytes 與公告 `I941082` 的 1,349,889 bytes 均符合固定 SHA-256。調整順序後以 `850523a` [重跑](https://github.com/Johnnnny0823/RAG/actions/runs/46079899351)，公開與公告號查詢、新型與設計查詢、法律異動及部署限流均通過。選用 PDF 再次在相同端點收到 HTTP 403，對應的 PDF 瀏覽器步驟跳過，整次工作保留失敗。遠端回應的原因未確認。`6d76efc` 在 `coverage=source`、`gazette_pdf=false` 另跑[基礎官源工作](https://github.com/Johnnnny0823/RAG/actions/runs/46080515046)，整體通過。

若 Docker Desktop 無法掛載 `D:` 的樣本目錄，可把固定 XML 快取複製到 `$env:TEMP` 內另一個資料夾，再以 `--offline --skip-semantic` 驗證及匯入。上述本機驗收與 GitHub runner 的 [HTTP 403](https://github.com/Johnnnny0823/RAG/actions/runs/45972249350)是不同環境的取件結果。

### 公報日期與增量索引

需要驗收日期時，另外執行 [公報書目日期補齊](SETUP.md#從官方公報書目補齊日期)。使用 `GET /api/v1/patents?number_type=publication&number=202639611` 與 `number_type=grant&number=I941082` 核對日期。混合檢索以 `ipc=C08F2/48`、查詢 `photocurable resin composition` 及起迄皆 `2026-10-01` 應可查到公開案。把起迄一起設為 `2026-10-02` 時，固定語料應回傳空清單。

第 024020 期的增量驗收先匯入 [最新卷期書目及兩份全文](SETUP.md#更新最新發明公開書目)，再用已設定的模型補建向量。以下指令使用該期的固定已知案件，與 S10 當下回傳的卷期無關。語意測試使用改寫查詢與 IPC 條件，並檢查混合檢索合併同公開號。引文評估核對版本、字元位置、原文及來源雜湊。

```powershell
python scripts/smoke_semantic.py --issue-024020 --api http://127.0.0.1:18152
python scripts/evaluate_citations.py --issue-024020 --api http://127.0.0.1:18152
```

第 053030 期的公告內容篩選驗收需同時匯入 `I942741`、`I942850` 的 S01 請求項版及官方個案全文版，並建立兩種索引。執行 `python scripts/smoke_grant_versions.py --api http://127.0.0.1:18152`，檢查兩種文件內容各自的詞彙、語意、混合檢索，以及全文版引文是否回到該版本原文。

```powershell
$env:PATENTSCOPE_E2E_URL = "http://127.0.0.1:18125"
$env:PATENTSCOPE_E2E_TIPO = "dates"
npm run test:e2e --prefix apps/web
```

日期套件會驗證搜尋結果摘要、申請人、公開日、IPC、官方資料集連結、相關原因、詳情申請日及日期原始檔。若同時要跑原先的全官方瀏覽器案例，使用尚未補齊日期的隔離語料執行該套件，以保留空日期欄位驗收。手動升級已存的測試庫後，須依 Compose 的 migrate 指令配置 API 角色權限。

異動公報套件使用擴充至前 500 筆書目的隔離語料。先依 [匯入官方異動公報](SETUP.md#匯入官方異動公報) 準備 `I874215` 公告及第 53 卷第 33 期的 `sud24`、`sud08`，將 `PATENTSCOPE_E2E_TIPO` 設為 `events` 再執行 Playwright。案例在公開案 `202639186` 核對更正公報，在公告案 `I874215` 核對消滅日期、原因、原檔定位及雜湊。

也可先匯入兩個案件，再用[異動公報排程](SETUP.md#最新異動公報定期更新)建立事件。模型未設定時，可從 `apps/web` 執行 `node node_modules/@playwright/test/cli.js test legal-events.spec.ts --grep 'identifier lookup'`，用專利號碼直接驗證兩件的日期或異動欄位、卷期、原檔連結及雜湊。其餘兩項測試透過自然語言搜尋，需要已設定嵌入模型與向量索引。

```powershell
$env:API_PORT = "18025"
$env:WEB_PORT = "18125"
docker compose --env-file .env.example -p patentscope-tipo-e2e up -d --build --wait
.venv/Scripts/python -m scripts.seed_tipo_e2e .patent-data/tipo-e2e
$env:PATENTSCOPE_E2E_URL = "http://127.0.0.1:18125"
```

已有已驗證快取時可加 `--offline` 重跑，不會重新連到 TIPO。檔案雜湊錯誤會在匯入前失敗，保留原檔供排查。Docker Desktop 若無法掛載快取所在的磁碟（曾在 D: 槽遇到 `mkdir /run/desktop/mnt/host/d: file exists`），把快取目錄放到 C: 槽再加 `--offline` 重跑。

官方遠端工作分開顯示固定資料準備、匯入和原文校驗、向量索引的結果。第一段 `--prepare-only` 逐檔列出進度並核對 24 項 SHA-256，完成後才保存快取。快取限公開 XML 與公開下載檔，不包含資料庫、帳號、構想、模型或測試產物。後續執行會再次核對每個檔案，接著用 `--offline --skip-semantic` 匯入、驗證原文及建立詞彙索引，最後由獨立步驟建立向量索引。

遠端官方工作 [45669425487](https://github.com/Johnnnny0823/RAG/actions/runs/45669425487) 在準備語料時收到 TIPO FTPS 暫時錯誤 425，未開始 API 和 Playwright 驗收。下載器現在遇到 425 時，分別等待 15、45 秒再開立新連線，合計最多三次。其他 FTP 錯誤及資料驗證錯誤維持原本的回報，成功下載的固定樣本仍須通過 SHA-256 核對。

2026-11-10 在全新資料卷實測：下載與匯入約 4 分鐘，本機 GPU 建立 1,677 個詞彙片段與 1,624 個向量約 100 秒。離線重跑三批皆 `reused`，各表筆數不變。Chromium 桌面、平板與手機的 `versions` 套件 12 項、`@tipo` 套件 3 項通過。

### 研究歷史與平板

真實資料案例保存比對後會登出、重新載入頁面並登入，從歷史開啟相同搜尋。測試比對 API 重新讀取的文件 ID、判定、引文及搜尋涵蓋範圍，展開原文定位，並驗證從重開的研究紀錄匯出的 PDF 含兩種索引的版本數。無符合篩選的官方案例同時核對兩種索引的計數為零。兩套 E2E 均使用桌面、Pixel 7 與 iPad 第七代的 Chromium 模擬。Firefox 與 WebKit 見下節。

### Firefox 與 WebKit 相容性

先完成前述隔離環境設定，再安裝相應的 Playwright 瀏覽器。開啟下列旗標後，可用 `--project` 選擇瀏覽器。設定 `PATENTSCOPE_E2E_TIPO=1` 時執行官方資料流程，否則執行帳號與專案冒煙測試。

```powershell
npm exec --prefix apps/web -- playwright install firefox webkit
$env:PATENTSCOPE_E2E_CROSS_BROWSER = "1"
npm run test:e2e --prefix apps/web -- --project=desktop-firefox --project=desktop-webkit
Remove-Item Env:PATENTSCOPE_E2E_CROSS_BROWSER
```

一般 push／PR CI 保持 Chromium。手動 `Official patent E2E` 工作包含 Chromium、Firefox 與 WebKit。Windows 的 Playwright WebKit 結果只代表該引擎組態，macOS／iOS Safari 與實體裝置仍需另驗。

2026-11-10 在 Windows 隔離部署上，Firefox 與 WebKit 的帳號／專案冒煙測試及官方全文、引文、歷史與 PDF 驗收各通過一項，共 4 項。

### 同案公開與公告版本

用上節的 `seed_tipo_e2e` 建立語料並啟用本機模型。語料含公開 `202640162` 全文和公告 `I941082` 請求項。公告來源是官方 FTPS 的第 53 卷第 28 期封存索引，案例核對的雜湊是這份封存檔，見 [資料來源](DATA_SOURCES.md#公告期別的固定封存檔)。2026-11-09 以 S01 端點副本手動匯入的舊驗收庫雜湊不同，不適用此案例。

```powershell
$env:PATENTSCOPE_E2E_TIPO = "versions"
npm run test:e2e --prefix apps/web
Remove-Item Env:PATENTSCOPE_E2E_TIPO
```

測試在同一搜尋比對兩個版本，驗證申請號相同、文件 ID 相異、各版本請求項的引文範圍及來源雜湊正確，並檢查矩陣分欄呈現。

`versions` 套件也包含 `patent-number.spec.ts`，可用 Playwright 的 `--grep=official.identifier.lookup` 單獨執行。以申請號 `114106690` 開啟同案公開全文、公開書目及公告請求項，並驗證全形公開號、小寫公告號、查無資料及無效格式。此案例只呼叫專利資料 API，可在沒有設定模型服務的隔離環境驗證。

2026-11-10 桌面、平板及手機 Chromium 重跑共 3 項通過。首次手機案例等待比對回應逾時，已記錄於交接。

### 前端靜態檢查

`npm run lint --prefix apps/web` 檢查前端、Vite 設定及 Playwright TypeScript。使用 Oxlint 的正確性規則，並驗證 React Hooks 的呼叫位置及依賴清單。警告也會造成失敗。一般 push／PR CI 先執行 lint，再執行包含 TypeScript 型別檢查的正式建置。

### PostgreSQL 與 API 整合

下列指令從測試專案啟動 PostgreSQL 並套用 Alembic。測試要求回環位址和資料庫名稱 `patentscope_test`，使用合成帳號並透過帳號 API 清理。

```powershell
$env:POSTGRES_DB = "patentscope_test"
$env:PGPORT = "15433"
$compose = @("--env-file", ".env.example", "-f", "docker-compose.yml", "-f", "docker-compose.test.yml", "-p", "patentscope-pg-integration")
docker compose @compose up -d --wait db
docker compose @compose run --rm --build migrate
$env:PATENTSCOPE_PG_INTEGRATION = "1"
$env:PGHOST = "127.0.0.1"
$env:PGDATABASE = "patentscope_test"
$env:PGUSER = "patentscope_api"
$env:PGPASSWORD = "dev_api_only_change_me"
$env:PATENTSCOPE_PG_ADMIN_USER = "patentscope"
$env:PATENTSCOPE_PG_ADMIN_PASSWORD = "dev_only_change_me"
.venv/Scripts/python -m pytest -q tests/integration
docker compose @compose stop
```

CI 在空白測試資料卷套用遷移後執行此套件。測試驗證 Alembic head、pgvector 距離運算、真實 DB readiness、研究專案讀寫、另一帳號讀取遭拒，以及 PostgreSQL 拒絕跨帳號的搜尋紀錄外鍵。單獨執行整合套件時須設定上方旗標。

跑 PostgreSQL pytest 整合測試時，保持 Compose 的 `search-worker` 停止。測試會用真實資料庫、TestClient 和固定的檢索回應，驗證背景工作認領、跨帳號隔離、結果保存及執行中取消。執行官方 Playwright 前則要啟動工作程序，該套件使用真實檢索與模型。

整合測試用 API 角色連線，另用管理帳號查遷移版本並調整合成登入失敗時間。權限測試以交易及 savepoint 確認 PostgreSQL 拒絕 API 修改語料、建立持久資料表、讀取遷移版本。

### 搜尋失敗、空結果與逾時

在一般無模型的測試環境，`search-errors.spec.ts` 驗證空白搜尋按鈕停用、日期倒序回傳 422、模型未設定回傳 503，以及瀏覽器搜尋逾時後可保留輸入並重試。逾時案例只暫停一次網路請求並縮短該次用戶端計時，重試恢復實際等待時間且呼叫真實 API。

官方資料案例使用單筆固定語料，先用不相符的 IPC 條件驗證 200 與空結果訊息，再改回相符的條件進行保存、引文與 PDF 驗收。

2026-11-10 修正 WebKit 的逾時分類後，工作台與錯誤流程 15 項、官方資料流程 5 項通過。

### 檢索排序與分頁

`PATENTSCOPE_E2E_TIPO=versions` 也執行 `search-pagination.spec.ts`。此案例需要能以「動態導通電阻」取得超過 20 個真實候選的隔離語料。它以未啟用模型重排的混合檢索驗證 API 融合名次、畫面順序、跨頁文件 ID 去重，以及返回第一頁後的結果一致性。`seed_tipo_e2e` 建立的 117 個文件版本符合此條件。

同一配置也會以合成帳號保存一次搜尋、登出並重新登入，再從歷史開啟該紀錄。測試先比對保存當下及歷史重開取得的 API 候選與條件，再依保存的候選順序逐頁比對，確認末頁無下一頁、返回上一頁順序一致，且翻頁不再呼叫混合檢索。案例會清理合成帳號與其研究紀錄。

### 本機模型重排序

在含兩種官方文件版本且啟用本機分析模型的環境，以 `PATENTSCOPE_E2E_TIPO=versions` 執行 `search-rerank.spec.ts`。案例比較關閉與開啟重排時的文件 ID 集合，驗證模型版本、候選數及雜湊，並逐筆核對 API 重排名次和畫面順序。小語料中兩種排序可以一致，這項測試驗證重排流程與候選完整性。

### CPU 離線向量索引

CPU 環境可以縮小嵌入批量，避免單一推論超過等待上限：

```bash
python -m services.retrieval.index_semantic --batch-size 2 --request-timeout 180
python -m scripts.seed_tipo_e2e <cache> --embedding-batch-size 2 --embedding-timeout 180
```

批量範圍 1–24，等待範圍 1–1800 秒；預設仍是 24／90。不合法的 CLI 參數會在連線或下載前拒絕。這些旗標只影響離線索引，不改模型識別、向量內容、線上查詢預設或 SQL schema。已有完整文件索引會略過；一組文件的全部推論成功才進入寫入交易，推論中途失敗不會將該組部分向量公開。

`tests/test_semantic_index.py` 驗證分批、等待傳遞、參數範圍與第二批失敗時零寫入；`tests/test_embeddings.py` 驗證傳輸等待傳遞。2026-11-25 全套 57 passed、3 skipped；獨立 PostgreSQL 套件另 3 passed。第一次全套測試因 Windows 共用 pytest 暫存目錄存取遭拒，48 passed、3 skipped、4 errors；指定新的唯一 `--basetemp` 後重跑通過。保留一則既有 Starlette 棄用警告。

本機隔離模型使用固定 Ollama 映像、既有唯讀模型卷、2 CPU 與 4 GiB，未配置 GPU。兩段長 DEMO 文本（1000／960 字）產生 2 個 1024 維向量耗時 21.45 秒。官方 `202639611` XML 雜湊 `0537aedd633f9c63e7fe06790732cb0bf06e240e0bebf360c725abf9bc98d70a` 核對後解析為 19 請求項／122 段；取前兩段請求項（163／78 字）耗時 2.01 秒。此處未執行全量 CPU 索引、遠端 GitHub 官方 E2E 或新增瀏覽器回歸，不能外推為完整驗收。

### 部署版 PWA 離線驗收

啟動隔離的正式 Nginx 前端與 API 後，在 `apps/web` 執行下列命令。連接埠依隔離環境調整，Firefox 與 WebKit 需先安裝對應 Playwright 瀏覽器。

```powershell
$env:PATENTSCOPE_E2E_URL = "http://127.0.0.1:18166"
$env:PATENTSCOPE_E2E_DEPLOY = "1"
$env:PATENTSCOPE_E2E_CROSS_BROWSER = "1"
npx playwright test --reporter=list
```

2026-11-27 通過 5 項，涵蓋桌面、平板與手機 Chromium，以及桌面 Firefox 與 WebKit。測試連線時核對語料狀態 API 由網路回應，斷線時核對提示與 API 無法讀取，恢復後再次取得 200。官方來源工作流程在啟動正式映像後先跑桌面 Chromium，再匯入官方語料。

部署冒煙的 `--deployment` 也會驗證 manifest 的媒體類型與作用範圍、Service Worker 的腳本媒體類型與快取政策，以及離線頁。完整官方工作流程在向量索引及語意 API 驗收後，再以 `--require-official-index` 檢查公開語料狀態。測試站若同時驗收限流，會在觸發限流前查詢語料狀態。

## 新型及設計異動回歸

用隔離 Compose 專案以已驗證的第 053033 期 `sud08.xml` 和 `sud24.xml` 建立舊版發明事件，再升至 `0022_legal_event_grant_types`。執行 `python -m services.ingestion.legal_events --replay-stored` 回填新型與設計。重跑應回報零筆，總數應維持 869 筆發明、478 筆新型及 168 筆設計。

使用 `services.ingestion.import_issue --verified-tipo` 匯入第 053010 期 `M681479` 及第 053028 期 `D246955`。先查 `GET /api/v1/patents?number_type=grant&number=...`，再查文件 UUID 對應的詳情，核對兩筆更正的卷期、SHA-256、來源 XPath 及空白生效日。在具備資料的隔離庫嘗試降版應被阻擋，遷移版本應維持 `0022_legal_event_grant_types`。

設定 `PATENTSCOPE_E2E_URL` 指向隔離前端，設 `PATENTSCOPE_E2E_TIPO=grant-events` 及 `PATENTSCOPE_E2E_CROSS_BROWSER=1`，在 `apps/web` 執行 `npx playwright test legal-events.spec.ts`。2026-11-27，Chromium 桌面／平板／手機、Firefox 和 WebKit 共五項通過。

官方 GitHub Actions 另以 `python -m scripts.seed_tipo_grant_events <fixture-directory>` 準備上述兩件更正與新型 `M688686`、衍生設計 `D236497` 的消滅公告。工具確認四份公告索引及 `sud08.xml`、`sud24.xml` 的 SHA-256，先匯入異動再匯入公告以驗證延後連結。兩筆消滅案例核對卷期、日期、完整申請號、與原始檔定位。已有原件可用 `--offline`，僅取件與校驗可用 `--prepare-only`。來源流程執行三個 Chromium 設定，完整流程另加 Firefox 與 WebKit。

## 按類型選取公告與跨期續跑

以新的隔離 Compose 專案啟動後，執行 `python -m services.ingestion.latest_publication --grants --grant-type model --archive-issue 053028 --issue-year 115 --gazette-year 115 --apply --limit 1`。用相同指令將 `model` 換成 `design`。以證書號查詢新型 `M687984`、設計 `D246917`，核對各自的文件範圍、官方書目日期、設計 LOC 及原始來源。

測試歷史補期時，從第 053028 期啟用公告及新型、設計類型。設定 `TIPO_REFRESH_CATCH_UP_MAX_ISSUES=1` 以驗證每輪每類最多補一期。測試可將官方索引的可見範圍限定為 053028–053029，第二輪應銜接 053029，第三輪應讀取既有檢查點。查詢 `archive_refresh_checkpoints` 確認兩組不同設定雜湊各有兩個卷期。

### 指定範圍補匯與全文回查

在隔離資料庫執行 `python -m services.ingestion.archive_backfill --stage grant --grant-type model --year 115 --from-issue 053028 --through-issue 053028 --limit 1 --fulltext --apply`，再將 `model` 換成 `design`。用 `verify_document --grant-issue 053028 --grant-fulltext` 逐字核對 `M687984` 及 `D246917`，重跑確認批次使用相同資料，詞彙索引新增版本數為零。若舊版曾隔離同一件新型資料，新版另開解析批次並保留原紀錄。

### 跨兩期全文與索引

2026-11-28 在全新部署資料庫，將 [官源原件](DATA_SOURCES.md#第-053029-期跨期全文驗收) 與第 053028 期的索引、書目、清單及個案掛成唯讀快照。先查真實 FTPS 目錄確認兩期，再將驗收範圍限制在 053028–053029。兩類皆以每輪一卷期執行 `refresh_archive`，轉送 `--grants --grant-type model|design --archive-year 115 --gazette-year 115 --apply --limit 1`。前兩輪各完成一個卷期，第三輪略過所有既有檢查點。四份全文經 `verify_document` 核對，索引累計 83 個詞彙片段。

對同一語料執行 `python -m services.retrieval.index_semantic --batch-size 4 --request-timeout 180`。本機 Ollama `qwen3-embedding:0.6b` 建立 4 個版本、83 條 1,024 維向量，重跑為零。以第 053029 期兩案測試，詞彙、語意、混合三種 API 皆在第一位回傳預期的同一全文版本。混合測試使用預設 RRF。此為已知案件的檢索驗收，不列入人工相關性評分。

## 隔離部署的備份還原驗收

在來源隔離庫匯入第 053028–053029 期驗收語料和向量，以兩個 DEMO 帳號驗證私人資料。建立第一個帳號的研究專案與一筆官方專利收藏及備註，保存來源 API 的版本、雜湊及向量查詢結果。關閉來源 Web 與 API，再依 [SETUP 的備份還原命令](SETUP.md#原始-xml-持久保存備份及還原) 備份，還原到第二個 Compose 專案的新資料庫。

核對 Alembic 版本、原件 SHA-256、四份全文、向量筆數及其 API 結果順序。啟動目的端後，確認原有效憑證與重新登入都可使用，專案及備註內容一致，第二個帳號讀取專案返回 404。查核 `patentscope_api` 能讀取官方資料、能寫入其工作台，並欠缺官方文件的 UPDATE 權限。封裝前端及就緒狀態可用 `scripts/smoke.py --deployment` 驗證。

### 分散原件的官方 PDF

使用既有[官源 PDF 驗收](TESTING.md#官方公報-pdf-回歸)的公開 `202640162` 及公告 `I941082`。舊版來源的原件可分散於 Compose 資料卷和其他目錄。若 XML 位在舊目錄，在備份複製的 `docker compose run` 加上 `-v <legacy>:/legacy:ro`，並傳入 `--fallback-objects /legacy`。使用兩個舊目錄時重複指定。把合併備份還原到空白隔離庫後，核對兩份附檔的 SHA-256、2 與 9 頁文字層、各 13 項 XML 請求項與頁面檢索。兩筆個案以 `gazette_pdf --replay-stored` 離線重跑後，頁數、索引結果及同案錯版拒絕應維持。

## 私人報告程序中斷回歸

在 PostgreSQL 整合測試環境執行 `python -m pytest -q tests/integration -k background_report`。使用兩個合成帳號，模擬工作程序在處理中停止。核對逾 6 分鐘但仍在重試時間內的報告可用原 ID 接手，原程序晚到不覆蓋結果，逾期工作標為失敗。報告成功時，同帳號可下載、另一帳號取得 404。

## 背景搜尋程序中斷回歸

在 PostgreSQL 整合環境執行 `python -m pytest -q tests/integration -k background_search`，驗證舊程序交回結果時無法寫入歷史、同一工作重新認領只保存一筆、取消後不建立歷史及逾期後刪除暫存請求。另在已有官源與本機向量的隔離 Compose 建立背景搜尋，以時間欄位模擬中斷，再啟動新工作程序查核原工作 ID、唯一的歷史、官方候選和跨帳號 404。

### 工作台查看及取消既有背景搜尋

在隔離 Compose 啟動 `db`、`api`、`web`，保持 `search-worker` 停止。設定 `PATENTSCOPE_E2E_URL` 和 `PATENTSCOPE_E2E_PENDING_SEARCH=1` 後執行 `npm run test:e2e --prefix apps/web -- search-resume.spec.ts`。測試用真實 API 建立合成帳號與待處理工作，再從新瀏覽器登入。構想欄空白時仍可查看並取消原工作，取消不會新增歷史。CI 在背景程序啟動前先執行此案例。

#### 重新登入後完成官源搜尋

2026-11-28 使用含第 053028–053029 期四件官源全文及 83 條向量的隔離部署。先停止背景程序，以合成帳號呼叫 `POST /api/v1/search-jobs`，送出「乾衣機壁掛式支撐結構」，等待取得原工作 ID。從新瀏覽器登入，保持構想欄空白，點「查看背景搜尋」後啟動背景程序，等候顯示 `M688333`。桌面 Chromium 與 Pixel 7 模擬均通過。瀏覽器在接續期間沒有再次呼叫 `POST /search-jobs`。原工作 ID 成功完成，帳號只有同一份搜尋歷史。

## 依賴公告查核

2026-11-28 執行 `npm audit --prefix apps/web --json`，前端鎖檔回報 0 項。執行 `uvx pip-audit --strict --requirement requirements-dev.txt` 時，pytest 9.0.2 的報告重複列出同一則 CVE-2025-71176。依 [pytest 官方修正說明](https://github.com/pytest-dev/pytest/releases/tag/9.0.3) 將開發依賴固定至 9.0.3。以相同指令重掃，當時解析到的 Python 執行與開發依賴均無已知公告。兩次掃描涵蓋套件依賴，容器 OS 與目標主機另需驗收。

## 本機長期部署驗收

2026-11-28 依使用者指定，以本機作為部署目標，從 `main`（`9a9b77a`）乾淨複製到 C 槽，Compose 專案 `patentscope-local`。資料庫與 API 帳號使用隨機產生的專用密碼，私有 CA 簽發含 `127.0.0.1` 與 `localhost` 的伺服器憑證，兩者都在版本庫之外。

- 新資料卷遷移至 `0023_patent_priorities`，匯入固定官方語料：117 個文件版本、256 項請求項、906 段說明書、1,677 個詞彙片段、1,624 筆向量。23 個資料庫引用的原件複製進部署資料卷後逐筆通過大小及 SHA-256 校驗。
- HTTP 回環與 HTTPS 兩階段都通過 `smoke.py --deployment --require-official-index`，含安全標頭、同源 API、pgvector 就緒及官方索引涵蓋。
- 切換前以封裝前端跑官方 `@tipo` 案例，桌面與手機 Chromium 2 項通過，涵蓋保存搜尋、引文與私人 PDF。
- 切換後經 HTTPS 以兩個合成帳號驗收：背景搜尋回傳 4 筆官方候選，`202640162` 名列第一。保存比對的第 1 項請求項引文共 52 字，與同版本原文逐字相符。私人 PDF 96,892 bytes，標頭 `private, no-store`。未登入回 401，另一帳號讀取搜尋與 PDF 回 404。完成後兩個帳號皆已刪除。
- 備份 PostgreSQL 與原件後，還原到獨立專案 `patentscope-local-restore` 的新資料庫，傾印檔 SHA-256 相符。還原後文件、請求項、段落、原始檔、詞彙與向量筆數與來源完全一致，原件逐筆校驗通過，`202639611`、`202640162` 及 `I941082` 與封存 XML 核對一致，還原站的部署冒煙與官方索引檢查通過。

首輪暴露兩個問題，修正後重跑通過。第一，種子未把原件放進部署資料卷，備份找不到原件，已在 [SETUP](SETUP.md#本機長期部署) 補上複製步驟。第二，臨時驗收腳本誤以為 `/me` 與註冊回應欄位相同，修正比對後通過。首輪中斷留下的一個無研究資料的合成帳號已以單一交易刪除。

未涵蓋：公開網域、公開 CA 憑證與自動續期、其他裝置經區域網路連線、防火牆。本機 Ollama 容器的 11434 埠目前綁定所有網路介面，處理未公開構想前建議改為只綁 `127.0.0.1`。

## 隔離 HTTPS 換證及回復

2026-11-28 以 `92b76ce` 的乾淨快照啟動隔離 Compose，新資料卷遷移到 `0022_legal_event_grant_types`。使用私有測試 CA 簽發兩張含 `127.0.0.1` IP SAN 的不同金鑰憑證。以 `--ca-file` 將測試根憑證提供給冒煙腳本，憑證信任設定限於測試程序。Windows Docker Desktop 掛載 D 槽的 Nginx 設定失敗後，以相同提交的 C 槽快照成功重跑。

先以初始憑證啟動並建立測試帳號和私人專案。修改 `TLS_CERTIFICATE_FILE` 與 `TLS_KEY_FILE` 後執行 `docker compose @tlsArgs up -d --no-deps --force-recreate --wait web`，再改回原憑證重跑。三階段都通過驗證憑證鏈、IP SAN、TLS 冒煙、API 代理、pgvector 就緒、封裝首頁及安全標頭。實際回傳的憑證序號依序為 `1001`、`1002`、`1001`，均協商 TLS 1.3。每次只更換 Web 容器，API 和 DB 容器 ID 相同，原登入憑證與私人專案仍可用。外部 DNS、公開 CA 自動續期及對外主機驗收待確認。

## 研究工作台鍵盤操作

以隔離 Compose 啟動 Web 與 API，設定 `PATENTSCOPE_E2E_URL`，在 `apps/web` 執行 `npx playwright test workspace.spec.ts -g "persists project changes"`。案例註冊合成帳號並核對焦點移至「私人搜尋歷史」標題。用 Tab 和 Enter 開啟「建立研究專案」，移至「專案名稱」並用 Enter 提交。登出後在密碼欄按 Enter 重新登入，核對焦點回到工作台及先前專案仍可讀取。案例結尾刪除合成帳號。

2026-11-28，修正前桌面 Chromium 重現登入後工作台標題未取得焦點。修正後封裝前端通過桌面、平板及手機 Chromium 三項，開發測試設定通過全部 12 項預設 Playwright。另設 `PATENTSCOPE_E2E_CROSS_BROWSER=1`，使用 `--project=desktop-firefox --project=desktop-webkit`，兩個瀏覽器均通過工作台案例。平板與手機屬模擬環境，尚未進行實體裝置或螢幕閱讀器測試。

## 隔離的資料庫執行帳號輪替

2026-11-28，以 `c97d351` 建置 Nginx、FastAPI、背景程序與 PostgreSQL。隔離資料卷從空狀態升至 `0022_legal_event_grant_types`。為本次驗收產生兩組執行帳號密碼，用合成帳號建立私人專案，並在該隔離庫建立標示 `DEMO` 的測試搜尋紀錄供 PDF 工作使用。

依[輪替步驟](SETUP.md#輪替-postgresql-執行帳號密碼)，切換初始密碼至第二組，再用初始測試密碼驗證回復。兩次切換後都從 API 與背景程序容器以新連線查核 `current_user = 'patentscope_api'`，並確認上一組密碼已被 PostgreSQL 拒絕。每次只重建 API 與背景程序，PostgreSQL 及 Nginx 的容器 ID 相同。

初始、輪替與回復三階段均通過同源就緒檢查，同一個登入憑證可讀取原私人專案，實際背景工作均產出可下載的 PDF，並帶有 `Cache-Control: private, no-store`。案例結束後刪除測試帳號並停止隔離服務。此驗收涵蓋 Compose 執行帳號輪替，正式主機與管理帳號的輪替另行驗收。

## 官方公告優先權驗收

2026-11-28，以全新隔離資料卷升至 `0023_patent_priorities`。使用第 053028 期[官方公告索引](DATA_SOURCES.md#公告優先權)，以 `--verified-tipo --batch 053028 --index <grant.xml> --index-source-url <官方 FTPS 索引>` 匯入 `I940474`、`M687994`、`D246917` 及 `M687984`。各公告透過 `GET /api/v1/patents?number_type=grant&number=...` 查得 UUID，再用專利詳情查 `priorities`。發明 `I940474` 有 13 筆，新型 `M687994` 與設計 `D246917` 各 1 筆，新型 `M687984` 未提供優先權。15 筆國別、號碼、日期、XPath 與雜湊均對上原始 XML。

另以舊版匯入 `I940474` 後升版，在同一個隔離庫用原參數重跑兩次。既有批次維持 1 筆、文件 UUID 相同、優先權維持 13 筆。資料存在時降版受到保護，遷移仍為 `0023_patent_priorities`。

設定 `PATENTSCOPE_E2E_TIPO=grant-types`、`PATENTSCOPE_E2E_CROSS_BROWSER=1` 及 `PATENTSCOPE_E2E_URL`，執行 `npm run test:e2e --prefix apps/web -- patent-number.spec.ts`。Chromium 桌面／平板／手機、Firefox、WebKit 五項通過，核對 `D246917` 的日本優先權、日期及官方資料集和 XML 定位。API 專用角色的 PostgreSQL 測試另外確認可讀優先權、無刪除權限。 `f85c79b` 的[一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46082787440)及[基礎官源 E2E](https://github.com/Johnnnny0823/RAG/actions/runs/46082788078)也通過。

## 私人搜尋歷史與條件重用

`tests/integration/test_postgresql.py` 的 `test_search_history_preview_is_bounded_and_private` 使用兩個合成帳號。核對歷史預覽只適用於本人的資料、無登入時為 401、長文以省略號截短、舊資料缺構想時為 `null`，並要求 `Cache-Control: no-store`。

2026-11-28，在隔離 Nginx、FastAPI、PostgreSQL 以 DEMO 搜尋紀錄執行 Chromium、Firefox 與 WebKit。開啟歷史時原表單草稿保持原樣。點「帶入搜尋表單」會填入原構想、特徵、篩選、排序與重排序設定，移動焦點，當下沒有送出檢索。編輯後主動送出，逐欄查核送出的條件，再確認原保存的請求未改。此次合成測試確認表單和請求，沒有對相關性評分。另將官源工作台回歸加上帶入與鍵盤焦點的斷言。

## 一般 CI 首頁載入回歸

`681d649` 的[一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46083175462)記錄一項桌面 Chromium 首頁失敗。下載 Playwright trace 後確認首頁 HTTP 200，`/src/research.tsx` 與 `/src/corpus-dashboard.tsx` 兩個模組因 `ERR_NETWORK_CHANGED` 未載入。該次測試在背景程序容器啟動後約一秒開始，其他 11 項通過。兩事件相鄰，無法單憑該次紀錄判定 runner 的網路變化來源。

一般 CI 將不需背景程序的瀏覽器測試放在程序啟動之前。待處理搜尋可重新開啟及取消的三項案例也在停止背景程序的設定執行。背景程序的啟動步驟、PostgreSQL 佇列回歸與完整官源 E2E 均保留。

本機 `playwright.cmd test search-errors.spec.ts --project=desktop-chromium --repeat-each=3` 共 6 項通過。`519fdd2` 的[一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46106443651)已通過待處理搜尋、一般 Playwright、背景程序啟動及 HTTPS 部署。這一輪跑完未再看到相同錯誤。

## 資料庫就緒檢查

執行 `python -m pytest -q tests/integration -k 'ready_rejects or migration_head'`，需接到已遷移的隔離 PostgreSQL，使用 `patentscope_api`。案例將就緒檢查所需的資料表設為一張不存在的表，以及一張存在但帳號無法讀取的管理表。舊版在兩種情況均誤回 200，修正後均回傳 HTTP 503 `DATABASE_UNAVAILABLE`，錯誤本文不含資料表名。`/api/v1/health` 依舊回傳 200。遷移及帳號授權完整的情況，就緒狀態回傳 200。

同一隔離庫於預熱後連續執行 25 次就緒查詢。每次以受限帳號建立連線並檢查 30 張資料表，本機中位數 28.34 毫秒。此數字僅適用於該環境，未量測公開入口或併發負載。

`0199ddd` 的[一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46107072790)通過 PostgreSQL 整合、HTTP 冒煙、核心 Playwright 及 HTTPS 部署。

## 官源公報 PDF 首次離線匯入

2026-11-28 從 TIPO 取得 `202640162`、`I941082` 的原始個案 JSON 與對應 PDF。兩份 PDF 的 SHA-256 分別與[來源記錄](DATA_SOURCES.md#發明公告公報個案-pdf)相符。沿用既有隔離 PostgreSQL，以固定雜湊的公開索引、公開全文及公告索引建立兩個官源版本。依[離線匯入指令](SETUP.md#從已取得的官方公報原件首次匯入)預覽、附加兩次、再執行 `--replay-stored`。驗收結果如下。

- 預覽沒有寫入附件。錯誤 SHA-256 在解析前被拒絕，錯版附加無法執行，透過公開版本讀取公告 PDF 頁面回傳 404。
- 兩份 PDF 都只建立一筆來源，頁碼分別為 2 及 9 頁。兩份首頁可用文件號從公報搜尋找回，兩版原有各 13 項 XML 請求項內容未改。
- 設定 `PATENTSCOPE_E2E_TIPO=versions`、`PATENTSCOPE_E2E_GAZETTE_PDFS=1` 及 `PATENTSCOPE_E2E_CROSS_BROWSER=1` 並對封裝測試站執行 `npm run test:e2e --prefix apps/web -- patent-number.spec.ts`，Chromium 桌面／平板／手機及桌面 Firefox、WebKit 共 5 項通過。

離線模式另有 pytest 斷言阻止呼叫下載函式。GitHub runner 直接從 TIPO 即時取件的 HTTP 403 結果沿用[先前紀錄](#官方公報-pdf-回歸)。

## 檢索模型用量

`python -m scripts.benchmark_model_usage --repeats 3 --output <新檔>` 以隔離的真實官源索引和本機 Ollama 執行四種檢索，資訊包含模型呼叫與用量。2026-11-28 實測 12 次並核對每次呼叫種類與數量。詳見[檢索評估](EVALUATION.md#2026-11-28-本機模型用量)。上一版公報 PDF 離線匯入的 [一般 CI](https://github.com/Johnnnny0823/RAG/actions/runs/46107767098) 已通過。

## 官源歷史重用與 PDF 回歸

2026-11-28，[完整官源 E2E](https://github.com/Johnnnny0823/RAG/actions/runs/46106199884)在 `89d991f` 成功。以官源快取重建 117 個文件版本和 1,624 筆向量，索引耗時 25 分 34 秒。語意搜尋 API、全文引證與私人研究流程、跨版分頁及重排序、法律異動與部署限流通過。瀏覽器測試六組共 34 項。歷史重用流程在桌面、平板及手機 Chromium，以及桌面 Firefox、WebKit 五個設定通過。此工作未啟用選用的即時公報 PDF 下載。研究流程的 PDF 為系統產出的私人報告。

同日另以 `68f97b8` 的本機程式驗收。用獨立 PostgreSQL、原件 SHA-256 相符的 `202639611` 全文、隔離 12 個官方文件版本及 263 筆向量。回環 Vite 透過 API 代理連至本機 FastAPI 及背景程序，使用本機 Ollama。桌面及 Pixel 7 模擬 Chromium 兩項完整工作台案例均通過，包含帶回搜尋表單、原文引用與繁中 PDF 內容和連結。兩組測試帳號皆在結尾刪除。

第一次本機執行兩項斷言通過，但 Windows 建立預設 HTML 報告目錄遇 `EPERM`。重跑時以 `PLAYWRIGHT_HTML_OUTPUT_DIR` 與 `--output` 指定 Git 忽略下的獨立路徑。測試命令退出碼 0，並確認 HTML 報告及兩份本機 PDF 產物存在。可從 `apps/web` 執行以下命令，先設定既有的隔離 API、Web、模型及 `PATENTSCOPE_TEST_PYTHON`。

```powershell
$env:PATENTSCOPE_E2E_URL = 'http://127.0.0.1:18514'
$env:PATENTSCOPE_E2E_TIPO = '1'
$env:PLAYWRIGHT_HTML_OUTPUT_DIR = '<可寫入的本機 HTML 報告目錄>'
.\node_modules\.bin\playwright.cmd test tipo-research.spec.ts --project=desktop-chromium --project=mobile-chromium --output '<可寫入的本機測試產物目錄>'
```

## V1.0 MVP 凍結驗收

2026-11-30，正式 HTTPS 18443 的 6 專利／3 產品／6 PWA 共 15 項通過，並核對原 32 表內容及 23 份原件。最終文件修訂未修改前後端或 Migration，因此沿用上述功能驗收，另檢查文件連結、main CI 與部署來源一致性。本機 CA 自簽及伺服器鏈／用途／名稱通過 OpenSSL 檢查，Windows CurrentUser 與 LocalMachine 均未信任此 CA；瀏覽器信任驗收明確維持未通過，詳見 [LOCAL-HTTPS](LOCAL-HTTPS.md)。發布及結案已獲使用者同意。
