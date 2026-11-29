# PatentScope AI v1.0.0-mvp

## 專案理念

Research Before You Build。先研究，再開發，讓創新建立在證據之上。以臺灣官方專利研究與 App 產品構想探索，協助學生、發明者與開發者在投入實作前，理解既有技術、產品與待驗證需求。

## 核心功能

- Patent Intelligence 獨立的自然語言技術特徵、TIPO 匯入與版本管理、詞彙及向量 Hybrid Search、RRF、選用重排、請求項依附、原文證據、研究保存與 PDF。
- Product Intelligence 獨立的需求 Schema／Prompt／API／來源與報告。確認公開詞後搜尋 GitHub 及臺灣 App Store，提供需求線索矩陣、採用或原型建議、私人快照與 Markdown。
- 同一套 Web-first 前端與 PWA 安裝資源，私人 API 快取隔離、離線提示、研究階段回報。

## 系統架構

React + TypeScript + Tailwind 經同源代理呼叫 FastAPI。PostgreSQL 保存文件版本與私人研究，pgvector 提供向量索引，Ollama 執行本機模型。專利與產品模組共用基礎設施但保留領域分工。PostgreSQL Worker 處理保存搜尋與 PDF，Docker Compose 管理服務，Nginx 提供 HTTPS。

## 實際驗收

2026-11-30，Windows／Docker Desktop、本機 Ollama，正式 https://localhost:18443。

| 正式本機 Playwright | 結果 |
| --- | --- |
| 專利拆解、混合搜尋、請求項、原文、保存、私人 PDF，桌面／平板／手機 | 6 passed |
| 真實產品來源、私人保存、重開、Markdown、匿名隔離 | 3 passed |
| PWA 安裝資源、離線提示與 API 快取隔離 | 6 passed |
| 合計 | 15 passed |

另完成 169 項 Python、15 項 PostgreSQL Integration、27 項一般 E2E、隔離真實專利 6／產品 3／PWA 10，前端 lint／typecheck／build 與 Ruff 全部通過。完整命令及環境見 [TESTING](TESTING.md)、[RELEASE-REVIEW](RELEASE-REVIEW.md)。

正式資料庫從 0023 升級至 0024_product_research，沿用既有資料卷。升級前、升級後與正式驗收清理後，原 32 張表的筆數及內容指紋皆相符。既有 1 個帳號、117 個專利文件版本、256 項請求項、1,624 筆向量保留，原私人搜尋及收藏各為 0。23 份原件雜湊核對通過。密碼及憑證檔與備份相符，舊映像與資料備份保留。

實測程式以 4721d89 的功能為基準，1577bab 及本次最終提交只更新文件。發布 Tag 指向最終文件提交；正式 checkout 同步至該提交，84 份後端及遷移程式與執行中容器核對，前端 JS/CSS 與 HTTPS 回應一致。最終 main CI 通過後建立 Tag 與 Release。

## HTTPS 警告與安全操作

**本機 CA 尚未加入 Windows 信任，瀏覽器信任驗收未通過。** 開啟網站仍可能出現憑證警告。TLS 的鏈、用途及名稱檢查已通過；自動化驗收使用指定 CA 與精確伺服器公開金鑰 pin。

CA 由此機部署工具生成，SHA-256 憑證指紋為
1D:9A:0F:98:84:14:BB:65:7E:26:6E:E9:A0:F1:B6:93:0E:5A:5C:4C:A6:4B:32:12:35:A4:85:A2:BB:72:26:25。

在處理私人構想前先核對來源、指紋與網址。Windows 信任匯入必須由使用者決定，操作方式、有效期限、私鑰保護與信任影響見 [本機 HTTPS 教學](LOCAL-HTTPS.md)。本次發布沒有修改系統信任設定。

## 已知限制

- 僅涵蓋已索引的臺灣專利與限量公開產品樣本，查無結果無法證明新穎性或市場缺口。
- 34 組候選仍待人工相關性複核，專利專家驗證及完整市場研究列入後續。AI 初評、工程回找率與專家驗證分別記錄，未宣稱整體專利準確率。
- 產品描述線索及 Build vs. Adopt 規則建議需要試用和訪談，App Store 評論與官網正文尚未採集。模型輸出不可用時可退回原文規則。
- Ollama 共用服務目前發布 11434，跨主機可達性與防火牆未驗證；部署者應核對模型存取範圍。
- 實體手機及作業系統桌面安裝啟動未單獨驗收。
- 程式碼未指定開源 LICENSE，發布未新增使用授權。第三方資料、模型及依賴保留原使用條件，見 [THIRD-PARTY](THIRD-PARTY.md)。

## 未來方向與結案

後續 Roadmap 包含人工複核、擴充官源與產品資料、完整市場研究、國際與跨語言專利、產品構想版本比較及 Electron。本機 V1.0 MVP 的功能、資料與部署驗收結案 GO；憑證信任限制如實保留，後續工作不阻擋本機 MVP 結案。
