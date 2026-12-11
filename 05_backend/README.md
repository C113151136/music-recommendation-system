# Chapter 5：音樂搜尋和推薦 API（FastAPI）

```
05_backend/
├─ fastapi_basics.py               # 5.1：第一隻 API、路徑參數
├─ create_payload_index.py         # 為 Qdrant 的 original_id 建索引（書中沒有，執行一次即可）
├─ app/
│  ├─ main.py                      # 建立 FastAPI、註冊路由
│  ├─ model.py                     # 資料表模型（同 Ch4）
│  ├─ api/routers/
│  │  ├─ songs.py                  # API 層：GET /songs/、/songs/{song_id}
│  │  └─ users.py                  # API 層：GET /users/、/users/{user_id}/recommendations
│  ├─ services/
│  │  ├─ song_service.py           # Service 層：組合歌曲與歌手名稱
│  │  └─ user_vector_service.py    # Service 層：協同過濾推薦
│  ├─ crud/
│  │  ├─ crud_song.py              # CRUD 層：songs（PostgreSQL）
│  │  ├─ crud_user.py              # CRUD 層：user_song_plays（PostgreSQL）
│  │  └─ crud_vector.py            # CRUD 層：使用者向量（Qdrant）
│  └─ core/
│     ├─ config.py                 # 設定（讀取 .env）
│     ├─ database.py               # PostgreSQL engine、get_session
│     └─ vector_store.py           # Qdrant 連線
├─ .env.example                    # 複製成 .env（.env 不進 Git）
└─ pyproject.toml
```

## 執行步驟

前提：已完成 Ch4（PostgreSQL 有歌曲與聆聽紀錄，Qdrant 有 `user_song_vectors`）。

```bash
# 1. 啟動資料庫（資料存在 04_data_collection 底下，所以要用那裡的 docker-compose）
cd ../04_data_collection && docker compose up -d && cd ../05_backend

# 2. 安裝套件、建立 .env
uv sync
cp .env.example .env

# 3. 為 Qdrant 建立索引（只需執行一次；重跑 4.3 notebook 後要再執行）
uv run python create_payload_index.py

# 4. 啟動 API（要在 05_backend 目錄執行，才讀得到 .env）
uv run uvicorn app.main:app --reload
```

打開 <http://127.0.0.1:8000/docs>（Swagger UI）或 <http://127.0.0.1:8000/redoc> 測試。

5.1 的基礎範例：`uv run uvicorn fastapi_basics:app --reload`

## API

| 方法 | 路徑 | 說明 | 錯誤 |
|---|---|---|---|
| GET | `/` | 歡迎訊息 | |
| GET | `/songs/?skip=0&limit=100` | 歌曲列表（含歌手名稱），可分頁 | |
| GET | `/songs/{song_id}` | 單首歌曲（含歌手名稱） | 找不到 → 404 |
| GET | `/users/?skip=0&limit=10` | 使用者 ID 列表 | limit ≤ 0 → 400 |
| GET | `/users/{user_id}/recommendations?limit=10` | 推薦歌曲 | 沒有向量 → 404 |

推薦流程（`user_vector_service.py`）：
1. 從 Qdrant 用 `original_id` 取出使用者向量
2. 用這個向量找出 `limit + 1` 位最相似的使用者（排除自己）
3. 從 PostgreSQL 取出這些使用者聽過、但本人沒聽過的歌，取前 `limit` 首並查詢歌曲資料

## 測試結果

| 請求 | 結果 |
|---|---|
| `/songs/?limit=2` | 2 筆，含 `artist_name` |
| `/songs/NOPE` | 404 `Song not found` |
| `/users/?limit=0` | 400 |
| `/users/b64cdd1a0bd907e5e00b39e345194768e330d652/recommendations?limit=5`（書中範例使用者，聽過 3 首） | 5 首，約 0.14 秒 |
| `/users/nobody/recommendations` | 404 `No vector found…` |
| `fastapi_basics`：`/songs/abc` | 422 `int_parsing`（同書中圖 5-9） |

推薦的歌和書中圖 5-20 不同：SVD 的結果和相似使用者的排序都會影響推薦內容，屬正常現象。

**已知問題**：58.7% 的使用者只聽過一首歌。這些使用者的相似使用者往往也只聽過同一首歌，所以推薦結果常常是空的（實測 3 位中有 2 位回傳 0 首）。

## 與書中做法的差異
| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| `DATABASE_URL` | `postgresql://` | `postgresql+psycopg2://` | SQLAlchemy 2.1 預設驅動改成 psycopg 3（見 Ch3） |
| `VECTOR_DATABASE_URL` | `localhost:6333` | `localhost:16333` | 見 Ch3 |
| 模型檔名 | 目錄圖寫 `models.py`，程式碼 import `app.model` | `app/model.py` | 依程式碼；並補上書中 crud_user 用到的 `UserSongPlay` |
| 搜尋相似向量 | `vector_client.search()` | `query_points()` | qdrant-client 1.20 已移除 `search()` |
| 關閉 Qdrant 連線 | `async def` + `await client.close()` | 一般函式 | `QdrantClient` 是同步客戶端，`close()` 不能 await |
| 推薦結果格式 | 對 `SongService.get_song()` 的結果再呼叫 `model_dump()` | 直接使用 `get_song()` 回傳的 dict | `get_song()` 回傳的是 dict，沒有 `model_dump()`。格式為 `{"song": …, "artist_name": …}`，與 Ch6 介面讀取的格式一致（書中圖 5-20 的平面格式與 Ch6 程式碼不符） |
| 推薦歌曲的順序 | 用 `set` 收集，順序不固定 | 依相似度、播放次數排序 | 取前 `limit` 首時留下最相關的歌，結果也固定 |
| 分頁查詢 | 沒有 `ORDER BY` | 依 ID 排序 | 沒有排序時分頁可能重複或漏資料 |
| `/users/?limit=0` | 500 | 400 | 這是輸入錯誤，不是伺服器錯誤 |
| Qdrant `original_id` 索引 | 無 | `create_payload_index.py` | 依使用者 ID 查向量從約 0.8 秒降到約 0.03 秒 |
