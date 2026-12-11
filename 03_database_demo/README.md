# Chapter 3：在本地建立資料庫

```
03_database_demo/
├─ docker-compose.yml        # 3.6 合併版：PostgreSQL + Qdrant（之後章節使用這份）
├─ check_connections.py      # 確認兩個資料庫都能連線
├─ PostgreSQL_demo/          # 3.2～3.3
│  ├─ docker-compose.yml
│  ├─ init-scripts/01-init.sql
│  └─ notebooks/01_create_table.ipynb
└─ Qdrant_demo/              # 3.4～3.5
   ├─ docker-compose.yml
   └─ notebooks/qdrant_demo.ipynb
```

> 三份 docker-compose.yml 的容器名稱與 port 互相衝突，**同一時間只能啟動其中一份**。
> 切換前先在原本的資料夾執行 `docker compose down`（不會刪除資料）。

## 3.6 合併版（日常使用）

```bash
docker compose up -d                       # 啟動 postgres_db 與 qdrant_db
uv run python check_connections.py         # 兩行都顯示 [OK] 就代表成功
docker compose down                        # 關閉（資料保留）
```

合併版設定了 `restart: always`，只要 Docker Desktop 開著，容器就會自動啟動。

| 服務 | 連線位址 | 帳號 / 密碼 / 資料庫 |
|---|---|---|
| PostgreSQL | `localhost:5432` | username / password / music_database |
| Qdrant REST API | `http://localhost:16333` | — |
| Qdrant Web UI | <http://localhost:16333/dashboard> | — |

DBeaver 連 PostgreSQL 時，填入上表的 Host `localhost`、Port `5432` 與帳密即可。

## 3.2～3.3 PostgreSQL + SQLModel

```bash
cd PostgreSQL_demo
docker compose up -d
docker exec -it song_db psql -U username -d music_database
```

- `init-scripts/01-init.sql`：容器第一次啟動時自動建立 `songs` 表並塞入範例資料。
  要重新執行初始化，請先 `docker compose down` 並刪除 `postgres_data/` 資料夾。
- `notebooks/01_create_table.ipynb`：SQLModel 定義資料表、新增、WHERE / AND / OR、LIMIT / OFFSET、索引。

## 3.4～3.5 Qdrant

```bash
cd Qdrant_demo
docker compose up -d
```

- Web UI：<http://localhost:16333/dashboard>，可以按「Load Sample Data」載入官方範例資料。
- `notebooks/qdrant_demo.ipynb`：建立 collection、用 Faker 插入 100 筆資料、相似度查詢、payload 過濾查詢。

Notebook 在 VS Code 開啟後，右上角的核心選 `03_database_demo/.venv`。

## 與書中做法的差異
| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| PostgreSQL 映像 | `postgres:latest` | `postgres:17` | latest 已是 18 版，資料目錄位置改變，和 `/var/lib/postgresql/data` 掛載不相容 |
| Qdrant 映像 | `qdrant/qdrant:latest` | `qdrant/qdrant:v1.20.0` | 固定版本，和 qdrant-client 1.20 對齊 |
| Qdrant 主機 port | 6333 / 6334 | **16333 / 16334** | 這台電腦的 Windows 保留了 6258～6357 port，無法使用 6333 |
| Qdrant 資料存放 | `./qdrant_data`（bind mount） | 具名 volume `qdrant_data` | Windows 資料夾經 WSL 轉接後，Qdrant 警告無法保證資料安全 |
| 連線字串 | `postgresql://...` | `postgresql+psycopg2://...` | SQLAlchemy 2.1 的 `postgresql://` 預設改用 psycopg 3，但專案安裝的是 psycopg2 |
| uv 專案 | `uv init` | `uv init` 後移除 `src/` | uv 0.13 預設產生可打包的結構，這裡只需要一般專案 |
