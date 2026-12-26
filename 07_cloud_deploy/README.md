# Chapter 7：雲端環境建立（Render、Qdrant Cloud、Streamlit Community Cloud）

```
07_cloud_deploy/
├─ migrate_postgres.py         # 7.1.3：本機 PostgreSQL → Render PostgreSQL，並比對筆數
├─ upload_to_qdrant_cloud.py   # 7.3.2：本機 Qdrant 的使用者向量 → Qdrant Cloud（可中斷續傳）
├─ .env.example                # 複製成 .env，填入雲端連線資訊（.env 不進 Git）
└─ pyproject.toml
```

## 架構

| 服務 | 平台 | 方案 | 地區 |
|---|---|---|---|
| PostgreSQL 17 | Render | Free（1 GB 儲存空間） | Oregon |
| FastAPI 後端（`05_backend`） | Render Web Service | Free（512 MB RAM、0.1 CPU） | Oregon |
| Qdrant | Qdrant Cloud | Free cluster（1 GB RAM、0.5 vCPU、4 GB 磁碟） | AWS us-west-2（Oregon） |
| Streamlit 前端（`06_frontend_ui`） | Streamlit Community Cloud | Free | — |

## 執行步驟

前提：本機的 Docker（`04_data_collection` 的 docker compose）已啟動，資料已在 Ch4 匯入。

```bash
cp .env.example .env   # 填入 RENDER_DATABASE_URL、QDRANT_CLOUD_URL、QDRANT_CLOUD_API_KEY
uv sync
uv run python migrate_postgres.py         # 7.1.3（約 1.5 分鐘）
uv run python upload_to_qdrant_cloud.py   # 7.3.2（約 15 分鐘，中斷後重新執行會接著上傳）
```

### 7.2 Render Web Service 設定

| 欄位 | 值 |
|---|---|
| Branch | `main` |
| Root Directory | `05_backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

環境變數：

| Key | Value |
|---|---|
| `DATABASE_URL` | Render PostgreSQL 的 Internal Database URL |
| `VECTOR_DATABASE_URL` | Qdrant Cloud 的 Endpoint |
| `VECTOR_DATABASE_API_KEY` | Qdrant Cloud 的 API key |
| `PYTHON_VERSION` | `3.12.15`（與本機相同） |

### 7.4 Streamlit Community Cloud 設定

| 欄位 | 值 |
|---|---|
| Repository | `C113151136/music-recommendation-system` |
| Branch | `main` |
| Main file path | `06_frontend_ui/main.py` |
| Secrets（Advanced settings） | `FASTAPI_URL = "Render 後端網址"` |

## 測試結果

| 項目 | 結果 |
|---|---|
| Render PostgreSQL | artists 3,888、songs 10,000、audio_features 10,000、user_song_plays 772,661，與本機一致；140 MB |
| Qdrant Cloud | 418,252 個 256 維向量（與書中相同），`original_id` 索引 418,252 筆 |
| 本機後端連 Render PostgreSQL | 歌曲、使用者、推薦 API 都正常 |
| 模擬 Render 免費方案（512 MB、0.1 CPU 的 Linux 容器）連兩個雲端資料庫 | 啟動約 16 秒，記憶體 112 MB；所有 API 正常，從台灣呼叫一次推薦約 3～4 秒 |
| 模擬 Qdrant 免費方案（1 GB 記憶體）上傳全部向量 | 未超出記憶體，建完索引後約 540 MB |

**雲端的推薦結果可能和本機不同**：抽查 3,000 個向量和本機完全相同，但 11 位測試使用者中有 3 位的推薦歌曲不同。原因是 Qdrant 用 HNSW 近似搜尋，而且同分的使用者很多（例如 `0000d3c8…` 有 1,406 位使用者和第 11 名同分），兩邊選到的相似使用者不同；改成精確搜尋時兩邊結果一致。

## 免費方案的限制

- Render PostgreSQL：建立後一個月到期（2026-12-16 建立，到期日以 Render 的 Info 頁面為準）。
- Render Web Service：閒置一段時間後會自動休眠，下一次請求要等它重新啟動。
- Qdrant Cloud：一週沒有使用會暫停，約四週沒有使用會刪除；暫停後可在後台按 Reactivate 恢復。

## 與書中做法的差異
| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| Render PostgreSQL 版本 | 未指定 | 17 | 與本機相同，匯入時不會有版本差異 |
| 匯出、匯入資料 | 在主機執行 `pg_dump > 檔案`、`psql < 檔案` | `migrate_postgres.py` 在 `postgres_db` 容器內執行，再比對筆數 | PowerShell 5.1 不支援 `<`，用 `>` 輸出會改變編碼；主機也不用安裝 psql |
| 匯出指令的名稱 | `music-postgres`、`postgres`、`musicdb` | `postgres_db`、`username`、`music_database` | 書中這段與 Ch3 的設定不一致，改用本專案的名稱 |
| 匯入方式 | 直接執行 | `--single-transaction`、`ON_ERROR_STOP` | 中途失敗時全部取消，不會留下一半的資料；Render 上已有資料表時停止，避免重複匯入 |
| 上傳向量 | 重跑 4.3.4（重新計算 SVD） | 從本機 Qdrant 讀出向量上傳 | 本機已有算好的向量，內容相同；不需要原始資料，中斷後可續傳 |
| 上傳協定 | REST | gRPC | 以二進位傳送向量，傳輸量比 JSON 小 |
| Qdrant Cloud 的 `original_id` 索引 | 無 | 上傳前建立 | 見 Ch5 |
| `requirements.txt` | `uv pip compile pyproject.toml` | `uv export --frozen` | `uv pip compile` 會解析成最新版本（例如 fastapi 0.167），與本機測試的 `uv.lock`（0.162）不同 |
| PostgreSQL 驅動 | `psycopg2` | `psycopg2-binary` | `psycopg2` 在沒有 PostgreSQL 開發工具的 Linux 上無法編譯 |
| 後端設定 | 設定 `DATABASE_URL` 環境變數 | `config.py` 可讀取完整的 `DATABASE_URL`，沒有設定時照舊用帳密組出本機網址；並加入 `VECTOR_DATABASE_API_KEY` | Ch5 的設定只能用帳密組出網址，也沒有 API key |
| Qdrant 網址的環境變數 | `VECTOR_DATABASE_PATH`（圖 7-21） | `VECTOR_DATABASE_URL` | 沿用 Ch5 `config.py` 的名稱 |
| Branch | `dev` | `main` | 本專案只有 `main` |
| Root Directory | 跳過 | `05_backend` | 書中 repo 的根目錄就是後端 |
| Start Command | `--port=8000` | `--port $PORT` | Render 建議綁定它提供的 `PORT` |
| Python 版本 | 未指定 | `PYTHON_VERSION=3.12.15` | Render 的預設版本與本機不同 |
| Streamlit 部署 | 前端獨立一個 repo，`streamlit_app.py` | 同一個 repo，`06_frontend_ui/main.py` | 前後端放在同一個專案 |
