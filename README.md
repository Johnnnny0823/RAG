# PatentScope AI

PatentScope AI 是以臺灣專利為主的研究平台，使用 React、FastAPI、PostgreSQL 與 pgvector。全新環境從空語料啟動，可依[官方資料匯入步驟](docs/TESTING.md#自動建立固定官方樣本)重建驗收語料。研究頁可直接按申請號、公開號或公告號查看已匯入的文件與來源。自然語言檢索另需設定本機模型並建立向量索引。

## 預期效益

- **降低專利檢索門檻。** 發明人、學生與研發團隊可先用繁體中文描述構想，再從 AI 草擬的技術特徵、中英文檢索詞與篩選條件開始查找。
- **縮短初步調查時間。** 將詞彙與語意搜尋集中在同一頁，先縮小候選範圍，再閱讀摘要、請求項和說明書。後續可用「找到第一筆相關文件所需時間」衡量是否比手動檢索省時。
- **讓技術比對有據可查。** 保留文件號、公開或公告版本、引用位置及官方來源，讓研究者回到原文重核結論，並用研究紀錄與 PDF 交接。
- **支援研發初期的取捨。** 看見既有文件已揭露哪些特徵、哪些仍缺少證據，據此調整檢索條件或規劃下一輪調查。涵蓋範圍以已索引語料為限，結果僅供研究參考。

## 短、中、長期計畫

時間以後續開發啟動日起算，是規劃估計。對外試用和正式檢索評估各有前置條件。

| 階段 | 工作重點 | 驗收方式 |
| --- | --- | --- |
| **短期（1–2 週）** | 完善本機 MVP 展示。用廢水加藥案例補測細部特徵、原文定位、保存與 PDF，再重測本機 HTTPS 的搜尋延遲。 | 使用 README 從構想重現至報告，逐項核對引用與文件版本。以相同查詢與語料重測並記錄延遲。34 組人工相關性複核維持待辦。 |
| **中期（1–3 個月）** | 擴充已驗證的 TIPO 卷期，依試用回饋改善特徵拆解與排序。若取得人工複核標註，重跑詞彙、向量與混合加重排。有對外需求和主機時，再安排小規模試用。 | 核對增量匯入可重跑、文件版本與引文可追溯。以人工標註比較 Precision@10、Recall@10、nDCG@10，並記錄查詢延遲。對外開放前驗收 TLS、帳號隔離及備份還原。 |
| **長期（3 個月以上）** | 臺灣檢索流程穩定後，按資料授權與使用需求評估海外專利、跨語言檢索、圖式或掃描文件解析，以及技術趨勢分析。 | 各擴充項目先核對官方來源的使用條件，建立可重現的資料匯入、版本保留與原文引用驗收。 |

[目前開發與驗收進度](docs/PROGRESS.md) · [檢索評估與人工複核狀態](docs/EVALUATION.md)

## 本機操作教學

### 1. 開啟研究頁

已有部署時，開啟 [本機 PatentScope AI](https://localhost:18443)。頁面底部的 **服務狀態** 應顯示 API、資料庫與向量擴充功能就緒。**語料涵蓋與匯入監控** 會列出已匯入的文件版本與索引覆蓋率。首次安裝請依[本機長期部署](docs/SETUP.md#本機長期部署)完成設定。若瀏覽器提示憑證不受信任，請依[本機 HTTPS 憑證設定](docs/SETUP.md#使用自備憑證啟用-https)核對部署設定，再輸入私人資料。

### 2. 貼上虛構構想並搜尋

> 我想設計一套小型工廠的廢水自動加藥系統。以光學感測器定時量測調整槽的總氮濃度，依目標碳氮比計算碳源投加量，再控制計量泵分次投加。投加後重新量測，若超過單次上限或感測器讀值異常，就暫停投加並告警。

1. 將上面這段貼入 **發明構想** 的構想描述欄，按 **AI 拆解技術特徵**。
2. 檢查草擬特徵與中英文檢索詞。若只出現「廢水自動加藥系統」這種總稱，可按 **新增特徵**，分別補上「光學量測總氮」、「依碳氮比計算投加量」、「計量泵分次投加」和「異常時暫停並告警」。重現本次結果時保留 AI 原始輸出。
3. 將 IPC、LOC、日期與申請人留空。文件種類選 **所有文件**，文件內容選 **不限**，候選排序選 **相關性**。保持 **使用本機模型重排序** 未勾選，按 **搜尋臺灣專利**。這部分可匿名操作。
4. 在結果查看詞彙、語意與融合名次，點開標題看摘要、請求項和來源。若候選主題混雜，可補充技術詞，或填入首筆顯示的 IPC **C02F1/66** 再搜尋。零結果時，先清空日期和申請人，核對索引涵蓋範圍。

### 3. 查證與保存

- 先核對公開或公告階段及文件號。點開候選詳情的 **請求項**，從文字判斷哪些特徵有證據。結果列上的 **官方資料集** 指向整個資料集，個案 XML 在詳情的 **官方原始檔**。
- 可按 **比對本次搜尋特徵**，從比對結果的原文定位核對引用。若要保留紀錄，登入後使用 **搜尋並保存**，再依[保存證據與匯出 PDF 教學](docs/DEMO.md#從構想到報告)操作。本次 Chrome 實測做到開啟專利詳情。
- 搜尋範圍限於已索引的官方資料。零結果無法證明構想具新穎性。排序與比對僅供先前技術研究參考。

### 2026-11-28 Chrome 實測

在 Windows 本機 HTTPS 部署上，AI 回傳一項「廢水自動加藥系統」及中英文檢索詞。詞彙和向量索引各涵蓋 **117 個文件版本**。額外模型重排序未勾選時，首筆是公開 **202639448〈廢水自動監控及添加系統及其方法〉**，詞彙、語意、融合皆為第 1。詳情顯示 **15 項請求項**及第 **024019 期**的個案 XML 來源連結。第 2、3 筆為醫療影像題材，候選仍需逐筆查證。排名會隨語料、模型與條件變動。

本輪未重新驗證特徵比對、私人保存與 PDF。人工相關性複核仍待辦。既有部署驗收見[測試紀錄](docs/TESTING.md#本機長期部署驗收)。

## 啟動

需要 Docker Engine 或 Docker Desktop（Linux 容器模式）及 Docker Compose v2。在專案根目錄執行以下 PowerShell 指令。

```powershell
Copy-Item .env.example .env
docker compose up -d --build --wait --wait-timeout 180
python scripts/smoke.py
```

- [繁體中文研究頁](http://127.0.0.1:5173)
- [OpenAPI 文件](http://127.0.0.1:8000/docs)

啟動順序為 PostgreSQL、Alembic、API、Web。Web 透過 Vite 代理存取同源 API。設定檔內的範例密碼僅供本機開發，請將實際值放在未追蹤的 `.env`。Compose 僅將 Web、API 綁定至本機，資料庫使用內部網路與命名卷。若修改連接埠，請將對應網址傳給 `scripts/smoke.py --api ... --web ...`。

```powershell
docker compose ps -a
docker compose run --rm migrate python -m alembic current
docker compose stop
```

要執行遷移，使用 `docker compose run --rm migrate`。第一個修訂只啟用 pgvector，降版保留擴充功能以保護可能已存在的物件。

## 官方語料展示

可用固定的臺灣官方專利資料重現「文字構想 → AI 拆解 → 混合搜尋 → 原文證據 → 私人 PDF」。也可只驗證官方專利號及請求項，無須啟動模型。[完整展示步驟](docs/DEMO.md)

## 本機檢查

建議使用 Python 3.12 與 Node.js 22.12+。

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m ruff format --check .
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m pytest -q
npm ci --prefix apps/web
npm run build --prefix apps/web
```

`npm run typecheck --prefix apps/web` 可單獨執行型別檢查。`pytest` 使用測試替身驗證 API 契約，`scripts/smoke.py` 驗證 Compose 網路上的 API、pgvector 和 Web 代理。GitHub Actions 設定包含這兩種檢查。

- [API 契約](docs/API.md)
- [環境安裝與排查](docs/SETUP.md)
- [架構決策](docs/DECISIONS.md)
- [里程碑進度](docs/PROGRESS.md)
- [交接紀錄](docs/HANDOFF.md)
- [測試與驗收](docs/TESTING.md)

## 檢索評估

在已匯入官方樣本、完成詞彙與向量索引並啟用本機重排序的 API 上執行。依 [環境安裝與排查](docs/SETUP.md) 啟動隔離語料服務，並將 `--api` 指向該服務。

```powershell
python scripts/evaluate_search.py --api http://127.0.0.1:18017 --repeats 2
python scripts/smoke_comparison.py --api http://127.0.0.1:18017
python scripts/evaluate_citations.py --api http://127.0.0.1:18017
```

種子集與分數解讀見 [檢索評估紀錄](docs/EVALUATION.md)。

## 靜態前端部署

用 Compose 部署設定啟動 Nginx 與已建置的前端，API 和資料庫留在內部網路。連接埠、資料匯入、模型設定及驗收指令見 [部署步驟](docs/SETUP.md#靜態前端部署)。
