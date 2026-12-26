# Chapter 8：音樂熱門度預測模型（MLflow Tracking、Signature、Registry）

```
08_popularity_prediction/
├─ mlflow_tracking_demo.ipynb          # 8.2：線性迴歸範例，記錄參數、指標、模型（本機 SQLite）
├─ mlflow_signature_demo.ipynb         # 8.3：Signature 與 Input Example（自動、手動、格式驗證）
├─ Dockerfile                          # 8.4：MLflow Tracking Server 映像
├─ docker-compose.yml                  # 8.4：MLflow + PostgreSQL + MinIO
├─ mlflow_minio_demo.ipynb             # 8.4.3：建立 bucket，從 Python 記錄到 Docker 上的 MLflow
├─ music_popularity_prediction.ipynb   # 8.2～8.5：13 個熱門度模型的比較、註冊、標籤與別名
└─ pyproject.toml
```

## 架構（8.4）

| 服務 | 容器 | 用途 | 連接埠 |
|---|---|---|---|
| MLflow 3.19.0 | `mlflow_app` | Tracking Server 與 UI | 5000 |
| PostgreSQL 15 | `mlflow_postgres` | 實驗中繼資料（參數、指標、模型註冊） | 不對外 |
| MinIO | `minio_server` | artifacts（模型檔等），bucket `mlflow-artifacts` | 9000（S3 API）、9001（控制台） |

資料存在 Docker named volume `postgres_data`、`minio_data`，容器重啟後仍會保留。

## 執行步驟

```bash
uv sync

# 8.2、8.3：在 VS Code 開啟 notebook，kernel 選這個資料夾的 .venv，執行全部
#   mlflow_tracking_demo.ipynb → mlflow_signature_demo.ipynb
uv run mlflow ui        # http://127.0.0.1:5000，看完按 Ctrl+C 關掉（8.4 也要用 5000）

# 8.4、8.5：先確認專案的音樂資料庫（04_data_collection 的 docker compose）有在跑
docker compose up -d --build
#   mlflow_minio_demo.ipynb（會建立 bucket）→ music_popularity_prediction.ipynb
```

- MLflow UI：<http://localhost:5000>（實驗「Music Popularity Prediction」、Models 頁面）
- MinIO 控制台：<http://localhost:9001>，帳號 `mlflow_access_key`、密碼 `mlflow_secret_key`（書上的範例帳密，只在本機使用）

## 音樂熱門度模型

書上只附了「Music Popularity Prediction」實驗的截圖，沒有程式碼，所以用本專案的資料照截圖的模型組合重做。

- **目標**：`song_hotness`（0～1）
- **特徵**：`year`、`artist_hotness`、`loudness`、`tempo`、`key`，以及從 `user_song_plays` 算出的 `listener_count`、`total_plays`
- **資料**：10,000 首中，排除 `song_hotness` 空值（4,352 首）和等於 0 的（1,434 首），剩 4,214 首；8:2 分成訓練 3,371、測試 843
  - 0 和 0.188 之間完全沒有其他值，熱門度 0 的歌有 75.5% 沒有年份、平均只有 4.8 位聽眾，0 應該代表「沒有資料」
  - `danceability`、`energy` 在這份資料全部是 0，沒有使用

| 模型 | train MSE | train R² | test MSE | test R² |
|---|---|---|---|---|
| **GradientBoosting** | 0.0125 | 0.553 | **0.0166** | **0.434** |
| RandomForest_200（max_depth 10） | 0.0072 | 0.743 | 0.0172 | 0.416 |
| LightGBM | 0.0058 | 0.794 | 0.0173 | 0.412 |
| RandomForest_300（max_depth 20） | 0.0022 | 0.922 | 0.0175 | 0.406 |
| RandomForest_500（max_depth 30） | 0.0021 | 0.926 | 0.0175 | 0.405 |
| XGBoost | 0.0047 | 0.831 | 0.0176 | 0.401 |
| RandomForest／RandomForest_100 | 0.0021 | 0.924 | 0.0176 | 0.399 |
| SVR | 0.0147 | 0.474 | 0.0185 | 0.372 |
| Lasso | 0.0190 | 0.322 | 0.0207 | 0.296 |
| ElasticNet | 0.0190 | 0.322 | 0.0207 | 0.295 |
| Ridge | 0.0190 | 0.323 | 0.0210 | 0.284 |
| LinearRegression | 0.0190 | 0.323 | 0.0210 | 0.284 |

- 樹模型的訓練 R² 很高、測試只有 0.4 左右，有過擬合；限制深度的 RandomForest_200 反而比不限深度的好。
- 最佳模型（GradientBoosting）的特徵重要度：`listener_count` 0.55、`artist_hotness` 0.18、`total_plays` 0.12、年份是否缺值 0.07，音訊特徵（loudness、tempo、key）合計不到 0.07。
- 註冊：每個 run 的模型註冊成 `<模型>Model`（共 13 個）。最佳模型另外用 API 註冊成 `MusicPopularityModel` 版本 1，標籤 `stage=staging`、`algorithm=GradientBoosting`，別名 `champion`。部署時載入 `models:/MusicPopularityModel@champion`。

## 測試結果

| 項目 | 結果 |
|---|---|
| 8.2 線性迴歸 | test R² 約 0.99，係數接近資料設定的 3、2（資料是隨機產生的，每次略有不同）；`mlflow ui` 看得到 run |
| 8.3 Signature | 自動與手動都有記錄 Signature、Input Example；輸入錯誤欄位 `wrong_col` 時拋出 `Model is missing inputs ...`，和書上相同 |
| 8.4 Docker | PostgreSQL 自動建立 72 張資料表；run 的參數、指標存在 PostgreSQL，`output.txt` 存在 MinIO；透過 MLflow 伺服器列出、下載 artifact 正常 |
| 音樂模型 | 13 個 run 都完成；MinIO 有 13 個模型檔；註冊模型 14 個，`champion` 指向 `MusicPopularityModel` v1（READY） |
| 重啟與載入 | `docker compose down`、`up` 之後資料仍在；在新的 Python 程序用 `models:/MusicPopularityModel@champion` 載入並預測（含年份缺值的輸入）正常 |

## 與書中做法的差異

| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| MLflow 版本 | 截圖為 3.1.1、2.21.3，未固定 | 本機與 Docker 都固定 3.19.0 | client 和 server 版本一致 |
| 套件 | `ipykernel pandas mlflow` | 另加 `scikit-learn`、`boto3`、`xgboost`、`lightgbm`、`psycopg[binary]` | 書上的程式碼要用到；boto3 用來上傳到 MinIO，psycopg 用來讀專案的音樂資料庫 |
| 8.2、8.3 的 tracking URI | `file:./mlruns` | `sqlite:///mlflow.db` | MLflow 3.19 把檔案型後端列為維護模式，預設直接拋出例外；SQLite 也是新版 `mlflow ui` 的預設，所以 `mlflow ui` 不用加參數 |
| 8.3 手動 Signature 的 `log_model` | 無 | 加 `skops_trusted_types=["sklearn.tree._tree.Tree"]` | MLflow 3.19 預設用較安全的 skops 格式存 sklearn 模型，樹模型要列出信任的型別；音樂模型的 Pipeline 另需 `numpy.dtype` |
| 8.4.1 單一容器 | `python:3.7-slim`、`docker run -v $(pwd)/mlruns:/mlflow` | 沒有另外做，直接用 8.4.3 的最終版 compose | 8.4.2、8.4.3 會取代這個做法；書上的 3.7 也已無法安裝新版 MLflow |
| PostgreSQL 驅動（伺服器） | `psycopg2-binary` | `psycopg[binary]` | SQLAlchemy 2.1 起 `postgresql://` 預設用 psycopg（第 3 版），只裝 psycopg2 會出現 `No module named 'psycopg'`；連線字串維持書上的寫法 |
| 伺服器套件 | `mlflow psycopg2-binary` | 加 `boto3` | artifacts 存 MinIO 時，伺服器列出、下載檔案也要用 boto3 |
| MinIO 映像 | `minio/minio:latest` | `cgr.dev/chainguard/minio:latest`，加 `user: root` | MinIO 已停止提供社群版映像，Docker Hub 上已刪除、quay.io 也無法匿名下載；Chainguard 版指令和環境變數相同，但預設以非 root 執行，寫不進 named volume |
| PostgreSQL 帳密 | 8.4.2 是 `db`／`mlflow_user`／`mlflow`，8.4.3 的連線字串改成 `postgres`／`mlflow`／`mlflow_db` | 用 8.4.3 的設定 | 書上兩段不一致 |
| MLflow 啟動指令 | 8.4.3 的 compose 省略 `command` | 用環境變數組出 `mlflow server --backend-store-uri ... --default-artifact-root ...` | Dockerfile 已移除 CMD，沒有 command 容器無法啟動 |
| 啟動順序 | `depends_on` | 加 PostgreSQL 健康檢查（`pg_isready`），等它能連線才啟動 MLflow | `depends_on` 只保證容器已啟動，不保證資料庫已能連線 |
| 資料儲存 | 8.4.2 掛載 `./pg_data`、`./mlflow_data` | named volume `postgres_data`、`minio_data` | 照 8.4.3 的最終版；8.4.2 宣告了 named volume，實際卻掛載資料夾，前後不一致 |
| 建立 bucket | 在 MinIO 控制台手動建立 | `mlflow_minio_demo.ipynb` 用 boto3 建立 | 可以重複執行；建立後在控制台一樣看得到 |
| 音樂模型 | 只有截圖（Spotify 資料、熱門度 0～100、歌名等文字編碼成數值） | 本專案資料：`song_hotness`（0～1）、7 個特徵 | 書上沒有程式碼；本專案沒有 Spotify 的熱門度，也不把歌名編碼成特徵 |
| Lasso、ElasticNet | 未說明參數 | `alpha=0.001` | 目標值只有 0～1，預設 `alpha=1.0` 會把所有係數壓成 0 |
| 模型註冊 | 在 UI 按 Register Model；API 範例用 `MyModel` | 每個 run 記錄時直接註冊；最佳模型用 API 註冊成 `MusicPopularityModel` | 不需要手動操作，名稱固定方便 Ch9 部署 |
| 設定別名 | `set_registered_model_alias(..., alias_name="champion", ...)` | `alias="champion"` | MlflowClient 的參數名稱是 `alias`，照書上寫會出現 `unexpected keyword argument 'alias_name'` |
| `runs:/<run_id>/model` | 直接使用 | 照用 | MLflow 3 的模型存在 run 之外，會提示改用 `models:/m-...` 註冊，但結果相同 |
