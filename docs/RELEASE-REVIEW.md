# V1.0 MVP Release Review

## 2026-11-30 驗收中

目標版本為 main 1507686bc739db29e69f3b7ed2e1d2b9cb15fefb，工作分支 codex/release-audit。正式本機檔案為 9a9b77affe5fc1f7ae56c46f9f6256870a98a0fb，與最新版有差異。開始時正式容器已停止，18443 網站尚待恢復與更新確認。

| 項目 | 已取得證據 | 狀態 |
| --- | --- | --- |
| main CI | GitHub Actions 46266854076 success | 通過 |
| Python | Ruff format / check；169 passed | 通過 |
| 前端 | lint、typecheck、build | 通過 |
| 正式備份 | 獨立備份目錄含 db.dump、objects.tar、secrets 與 checksums.json | 已完成 |
| 備份還原 | 隔離資料庫與來源 32 張既有表的筆數及內容指紋相符 | 通過 |
| 遷移 | 正式來源 0023_patent_priorities，隔離升級完成，原 32 表指紋完全相符 | 通過 |
| 正式網站更新 | 須取得使用者確認 | 待確認 |
| 發版標籤 | v1.0.0-mvp 候選，須驗收及使用者確認後發布 | 待確認 |

正式來源有 1 個帳號、117 個文件版本、256 項請求項、1,624 筆向量。私人搜尋紀錄與收藏目前各 0 筆。內容指紋以資料列雜湊排序彙整，沒有將私人內容輸出到 Git。

備份和隔離副本位於使用者目錄，確切路徑由本機 acceptance/current-release-backup-path.txt 與 current-release-scratch-path.txt 記錄，備份未納入 Git。

## 凍結邊界

34 組人工相關性複核、專家驗證、擴大語料、產品來源及深入市場研究、國際專利與 Electron 列為後續 Roadmap。既有 800 次回找評估保留原實驗邊界。本次驗收不以重跑全部評估作為必要條件。

## 授權

目前無專案 LICENSE，已請使用者決定程式碼授權。尚未自行授予權利。TIPO 與第三方依賴保留各自授權，見 DATA_SOURCES 與套件清單。

## 本輪紀錄與未完成項目

隔離驗收完成。正式 18443 更新、同址操作及發布確認尚待，判定為 CONDITIONAL GO。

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

CONDITIONAL GO。隔離功能、資料升級、原件與工程測試通過。必要待辦為使用者確認正式更新後，在真正的 HTTPS 18443 驗證兩區與版本，並由使用者確認 v1.0.0-mvp 發布。CA 信任選擇及程式碼授權待使用者回覆，尚未替使用者簽發開源授權或發布 Tag。

## 發布候選證據補充

2026-11-30 驗收文件提交 93528b0 的 [CI](https://github.com/Johnnnny0823/RAG/actions/runs/46289494277) 已全數通過，包含 PostgreSQL、一般瀏覽器、背景工作與 HTTPS。

重新讀取 db.dump、objects.tar 並計算 SHA-256，均符合備份建立時的 checksums.json。隔離 API 容器的 84 份後端及 Migration 程式與 main 1507686 核對一致；雜湊比較僅統一 Windows CRLF 與 LF，紀錄保存在本機 release-runtime-source-hashes.json。正式舊 API 與候選的 main.py 雜湊不同，確認需要更新。

現有憑證 SAN 包含 localhost 與 127.0.0.1，有效至 2029-03-02。瀏覽器信任仍需使用者選擇，不能以 TLS 客戶端指定 CA 的成功取代瀏覽器信任驗收。

正式部署確認、CA 信任選擇、授權決定與發布確認尚未收到。目標維持 active，尚未宣告結案。
