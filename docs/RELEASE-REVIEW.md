# V1.0 MVP Release Review

## 2026-11-30 正式本機驗收

初始隔離驗收版本為 main 1507686，驗收文件合併後的 main 4721d8987b91623bf8c1b975c20d20b84322b517 已部署至正式本機。使用者於 2026-11-30 明確同意更新。原正式版本為 9a9b77a，原容器開始時已停止。

| 項目 | 已取得證據 | 狀態 |
| --- | --- | --- |
| main CI | GitHub Actions 46266854076 success | 通過 |
| Python | Ruff format / check；169 passed | 通過 |
| 前端 | lint、typecheck、build | 通過 |
| 正式備份 | 獨立備份目錄含 db.dump、objects.tar、secrets 與 checksums.json | 已完成 |
| 備份還原 | 隔離資料庫與來源 32 張既有表的筆數及內容指紋相符 | 通過 |
| 遷移 | 正式來源 0023_patent_priorities，隔離升級完成，原 32 表指紋完全相符 | 通過 |
| 正式網站更新 | 使用者同意後部署 4721d89，HTTPS 18443 smoke 通過 | 已更新 |
| 發版標籤 | v1.0.0-mvp，使用者已核准，依最終 CI 與固定 SHA 發布 | 已核准 |

正式來源有 1 個帳號、117 個文件版本、256 項請求項、1,624 筆向量。私人搜尋紀錄與收藏目前各 0 筆。內容指紋以資料列雜湊排序彙整，沒有將私人內容輸出到 Git。

備份和隔離副本位於使用者目錄，確切路徑由本機 acceptance/current-release-backup-path.txt 與 current-release-scratch-path.txt 記錄，備份未納入 Git。

## 凍結邊界

34 組人工相關性複核、專家驗證、擴大語料、產品來源及深入市場研究、國際專利與 Electron 列為後續 Roadmap。既有 800 次回找評估保留原實驗邊界。本次驗收不以重跑全部評估作為必要條件。

## 授權

目前無專案 LICENSE，已請使用者決定程式碼授權。尚未自行授予權利。TIPO 與第三方依賴保留各自授權，見 DATA_SOURCES 與套件清單。

## 本輪紀錄與未完成項目

隔離與正式本機部署驗收均完成。功能與資料門檻通過；本機 MVP 結案 GO；版本發布已獲使用者同意，本機 CA 信任選擇留待獨立確認。

## 隔離驗收補充

- PostgreSQL integration 15 passed，使用獨立 patentscope_test、15446。
- 一般 Playwright 27 passed。3 個選用 real-product 案例在另一專用命令全部執行通過，沒有降低斷言。
- PWA 10 passed，Chromium 桌面／平板／手機與 Firefox、WebKit。
- 真實 GitHub 與臺灣 App Store 四案例各有回應，候選數 8、8、7、7。資產管理案例含題意偏遠產品，需逐筆查核。
- 備份還原後的 32 張原表與來源指紋完全相符，升級至 0024_product_research。
- 已驗證 23 個資料庫引用的原始物件，SHA-256 正確。
- 隔離 HTTPS 18334 的 smoke、官源索引、API、pgvector 與安全標頭通過。
- HTTPS Playwright 的兩個工作台與 Service Worker 通過，使用伺服器公開金鑰 pin。
- 乾淨瀏覽器設定檔尚未信任本機 CA，直接開啟會 ERR_CERT_AUTHORITY_INVALID。使用 CA 指定的 TLS 客戶端可驗證成功。
- npm audit 0；pip-audit 25 dependencies、0 已知公告。套件與映像並非因此獲得無漏洞保證。

## 安全檢查範圍

帳號以 scrypt 雜湊密碼、隨機 bearer token 與服務端 owner 查詢保護。整合測試涵蓋跨帳號拒絕、私人下載、刪除與撤銷。SQL 由參數化查詢及 allowlist 結構產生。React 文字輸出及 Markdown escaping 用於來源顯示；專利證據以同文件版本的原始位置重建，模型僅作候選建議。公開產品來源資料不放入模型提示。

固定來源 allowlist、禁止 HTTP redirect、回應大小、逾時與上游額度限制可在 sources.py / ollama.py 核對。Service Worker 只快取 allowlist 靜態檔與 hash assets，API 不進 cache。tracked files 的私鑰、GitHub token、AWS key 簽章檢查無命中，沒有追蹤 .patent-data、playwright-report 或 test-results。另對本機全部 Git refs 的歷史新增行檢查相同簽章，無命中。此檢查未識別所有種類的秘密與個人資料。

Ollama 目前由另一既有共用容器發布在 0.0.0.0:11434。跨主機可達性及防火牆未驗證。公開部署前需限制模型存取，本機版亦應由部署者核對可達範圍。本次未變動共用模型服務。

專案授權仍等維護者決定，第三方主要套件說明見 THIRD-PARTY.md。

## 最終隔離驗收與執行命令

| 指令或入口 | 結果 |
| --- | --- |
| uv run --no-project --with-requirements requirements-dev.txt ruff format --check . | 149 files already formatted |
| uv run --no-project --with-requirements requirements-dev.txt ruff check . | 通過 |
| pytest -q --ignore=tests/integration，專用 basetemp | 169 passed |
| npm run lint / typecheck / build --prefix apps/web | 全部通過 |
| pytest -q tests/integration，PATENTSCOPE_PG_INTEGRATION=1、PGDATABASE=patentscope_test、PGPORT=15446 | 15 passed |
| Playwright 一般套件，18332 | 27 passed，3 個 opt-in real-product 另跑 |
| Playwright tipo-research.spec.ts，PATENTSCOPE_E2E_TIPO=1、18330 | 6 passed，桌面／平板／手機，6.0 分鐘 |
| Playwright product-research.spec.ts --grep product-live，PATENTSCOPE_E2E_PRODUCT_LIVE=1、18330 | 3 passed |
| Playwright pwa.spec.ts，DEPLOY=1、CROSS_BROWSER=1、18330 | 10 passed |
| smoke.py，18330 與 HTTPS 18334、--deployment --require-official-index | 通過 |
| smoke_product_research.py --allow-external | 真實 GitHub 及 Apple 四案例均回應 |
| services.ingestion.sync_objects，還原原件 | Verified 23 database-referenced raw objects |
| npm audit / pip-audit -r requirements.txt | 0 / 0 已知公告 |

Playwright 產物位於本機 .patent-data/release-audit。原資料庫備份及表指紋在使用者資料夾的 backups/release-20261130-011417。原件、密碼及私人內容不提交 Git。

兩區 API、Prompt、Schema、來源、pipeline 與 report 均獨立。一般 product-research.spec.ts 確認切換不會自動呼叫另一領域。產品 API 在來源不可用時保留來源狀態。最新真實產品需求分析回傳 status=rules、4 項原文需求，使用規則回退，不記為模型草稿成功；專利分析與本機模型已由 6 項真實流程驗證。

同一根因沒有超過 3 次自主修復；本輪未修改產品功能或降低測試斷言。既有 800 次回找實驗沒有重跑。

## 結案判定

本機 V1.0 MVP 結案 GO。正式 18443 的功能、資料、模型、證據、報告與 PWA 通過，發布已獲維護者同意。Windows CA 信任驗收未通過，列為已揭露限制；程式碼維持未指定開源授權。

## 發布候選證據補充

2026-11-30 驗收文件提交 93528b0 的 [CI](https://github.com/Johnnnny0823/RAG/actions/runs/46289494277) 已全數通過，包含 PostgreSQL、一般瀏覽器、背景工作與 HTTPS。

重新讀取 db.dump、objects.tar 並計算 SHA-256，均符合備份建立時的 checksums.json。隔離 API 容器的 84 份後端及 Migration 程式與 main 1507686 核對一致；雜湊比較僅統一 Windows CRLF 與 LF，紀錄保存在本機 release-runtime-source-hashes.json。正式舊 API 與候選的 main.py 雜湊不同，確認需要更新。

現有憑證 SAN 包含 localhost 與 127.0.0.1，有效至 2029-03-02。瀏覽器信任仍需使用者選擇，不能以 TLS 客戶端指定 CA 的成功取代瀏覽器信任驗收。

正式部署已獲使用者確認並執行，發布亦已於本次收尾明確核准。CA 信任選擇與程式碼授權維持既有狀態。

## 2026-11-30 正式本機換版

正式原 Git 工作區乾淨，更新前確認原 32 表指紋仍與備份一致。以原 deploy.env 載入既有設定，沿用 patentscope-local_postgres-data 與 patentscope-local_patent-objects。執行 Compose 的 api、web、search-worker 建置啟動，Migration 升級至 0024_product_research。未刪除資料卷，沒有執行降版或重設帳號。

升級完成且正式驗收帳號操作前，再次核對 32 張原表的筆數及內容指紋完全一致。備份內的所有憑證和密碼檔與現行 secrets 雜湊相符。原帳號資料、密碼雜湊與專利索引保留，原有私人搜尋與收藏各為 0 筆。驗收使用獨立合成帳號並在結尾清理。

正式 API 的 84 份程式與 Migration 經 CRLF/LF 正規化後與 4721d89 完全相符。正式 HTTPS 回應的兩份雜湊 JS/CSS 與執行中 Web 映像逐位元相符。原件核對回報 Verified 23 database-referenced raw objects。

HTTPS smoke 指定 ca.pem 驗證鏈與 localhost 主機名稱。正式 Playwright 指向 https://localhost:18443，瀏覽器只信任該伺服器公開金鑰 pin，API request 以 NODE_EXTRA_CA_CERTS 指定本機 CA。未修改 Windows 信任根憑證，這些測試不能解讀為使用者瀏覽器已消除憑證警告。

產品保存與 Markdown 三種 Chromium 尺寸 3 passed；PWA 的安裝資源、離線與 API 快取隔離 6 passed。正式 GitHub 與 App Store 查詢各回傳 ok、4 筆。產品需求分析回傳 rules 與 4 項可核對需求；本機模型草稿未通過結構或原文檢查時規則回退仍可使用。

實際背景 Worker 日誌含 search_job_finished 與 report_job_finished succeeded。正式站畫面與測試產物留在 .patent-data/release-production，未提交含驗收憑證的 trace。

## 正式本機最終結果

| 測試 | 正式 HTTPS 18443 結果 |
| --- | --- |
| tipo-research.spec.ts，桌面／平板／手機 Chromium | 6 passed，6.3 分鐘 |
| product-research.spec.ts --grep product-live | 3 passed |
| pwa.spec.ts，三種 Chromium 尺寸 | 6 passed |
| HTTPS smoke、官方索引與安全標頭 | 通過 |
| GitHub 與臺灣 App Store 即時來源 | 各 ok、4 筆候選 |
| 後端與 Migration 原始碼 | 84 檔與已驗收 main 程式一致 |
| 前端 JS/CSS | HTTPS 回應與現行容器檔案完全一致 |
| 原件 | 23 份通過 |
| 驗收完畢後資料 | 原 32 表內容指紋完全相符，合成測試帳號已清理 |
| 密碼與憑證設定 | 與備份逐檔雜湊相符 |

執行時的程式版本是 main 4721d89。其後結案文件修訂只改 Markdown，前後端與 Migration 的原始碼不變；部署目錄會同步文件修訂，無須為 Markdown 再重建相同功能映像。最終修訂的 main CI 另核對成功後再進行發布。

保留舊映像 patentscope-local-api:pre-v1-mvp-9a9b77a 與 patentscope-local-web:pre-v1-mvp-9a9b77a，回復設定紀錄在本機 release-rollback-manifest.json。正式服務持續運行。

2026-11-30 使用者先核准正式部署，再明確核准本次 v1.0.0-mvp 發布。維持現有未指定程式碼授權狀態，不自行新增開源授權。34 組人工複核及其他擴充維持下一版本待辦。

## 正式發布決議

2026-11-30 使用者明確同意建立 v1.0.0-mvp Tag、發布 GitHub Release 及結案。最終提交僅修改文件，main CI 成功後，Tag 固定該完整 SHA，正式 checkout 同步相同 SHA。執行映像的功能來源與先前正式驗收版本相同，透過 Git diff 及 84 檔來源雜湊核對，無須為文件重建映像。發布網址為 https://github.com/Johnnnny0823/RAG/releases/tag/v1.0.0-mvp。

CA 來源、指紋、期限、安全性與匯入步驟見 [LOCAL-HTTPS](LOCAL-HTTPS.md)。本輪只讀取憑證、驗證簽章及查詢信任庫，未改變系統信任。正式功能與資料結案 GO，憑證警告及後續 Roadmap 不轉換成已通過的驗收。完整發布內容見 [Release Notes](RELEASE-NOTES-v1.0.0-mvp.md)。
