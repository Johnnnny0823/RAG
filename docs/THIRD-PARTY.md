# 第三方套件與資料

2026-11-30 依固定 requirements 與 package-lock 安裝的套件 metadata 核對。完整條文以各套件 LICENSE / license.txt 為準。本表列主要直接依賴，轉散布時需保留相依套件聲明。

| 元件 | 版本 | 宣告授權 |
| --- | --- | --- |
| React / react-dom | 19.2.4 | MIT |
| TypeScript | 5.9.3 | Apache-2.0 |
| Vite | 7.3.7 | MIT |
| Tailwind CSS | 4.2.1 | MIT |
| Playwright | 1.65.0 | Apache-2.0 |
| FastAPI | 0.135.3 | MIT |
| Pydantic | 2.12.5 | MIT |
| SQLAlchemy | 2.0.48 | MIT |
| Alembic | 1.17.2 | MIT |
| psycopg | 3.3.3 | LGPL-3.0-only |
| Uvicorn | 0.42.0 | BSD-3-Clause |
| pypdf | 7.0.1 | BSD-3-Clause |
| ReportLab | 5.1.0 | BSD，詳見 license.txt |
| pytest | 9.0.3 | MIT |

TIPO 的使用條件、日期、雜湊及顯名方式記於 [DATA_SOURCES](DATA_SOURCES.md)。GitHub、Apple 搜尋條件及限制見 [ARCHITECTURE](ARCHITECTURE.md#app-產品研究)。

專案自身程式碼授權仍由維護者決定，本次未自行加入 LICENSE。Docker 映像中的 PostgreSQL、pgvector、Nginx、Python、Node.js 與字型另保留映像附帶授權。模型權重不隨本 Repository 散布，使用或散布時依對應權重模型卡核對條件。

2026-11-30 npm audit 回報 0 項；pip-audit 對 requirements.txt 解析的 25 個依賴回報 0 項已知漏洞。結果限查核當下套件公告，不涵蓋映像作業系統與未知問題。
