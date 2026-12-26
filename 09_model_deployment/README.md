# Chapter 9：用 BentoML 部署音樂熱門度模型

把 Chapter 8 註冊在 MLflow 的 `MusicPopularityModel` 包成預測 API，並做成 Docker 映像。

```
09_model_deployment/
├─ import_model.py        # 9.1.1～9.1.2：依標籤找模型版本，從 MLflow（MinIO）下載後存進 BentoML 模型庫
├─ bentoml_service/
│  ├─ service.py          # 9.1.3：BentoML API 服務
│  └─ __init__.py
├─ bentofile.yaml         # BentoML 建置設定
├─ requirements.txt       # 服務執行時需要的套件
├─ docker-compose.yml     # 啟動打包好的服務容器
└─ pyproject.toml
```

## 執行步驟

前提：Chapter 8 的 MLflow 已啟動（`08_popularity_prediction` 的 `docker compose up -d`），且已執行過 `music_popularity_prediction.ipynb`。

```bash
uv sync
uv run python import_model.py      # 找出 stage=staging 的版本，存成 BentoML 模型 music_popularity_model
uv run bentoml models list         # 確認模型已存進 BentoML

# 本機測試（http://localhost:3000，Ctrl+C 結束）
uv run bentoml serve bentoml_service.service:PredictionService --port 3000

# 建置並包成 Docker 映像，再啟動
uv run bentoml build
uv run bentoml containerize music_popularity_service:latest -t music_popularity_service:latest
docker compose up -d
```

BentoML 的模型庫和 Bento 存在 `C:\Users\<使用者>\bentoml`，不在專案資料夾裡。

## 使用 API

`POST /predict`，`features` 依序為 `year`（不知道可填 `null`）、`artist_hotness`、`loudness`、`tempo`、`key`、`listener_count`、`total_plays`：

```bash
curl -X POST http://localhost:3000/predict -H "Content-Type: application/json" \
     -d '{"features": [2008, 0.60, -5.0, 128.0, 1.0, 3000.0, 9000.0]}'
```

回應：`{"prediction": 0.8038}`（預測的熱門度，0～1）。也可以開 <http://localhost:3000> 用 Swagger UI 測試。

## 測試結果

| 項目 | 結果 |
|---|---|
| 依標籤找版本 | `stage=staging` 找到 `MusicPopularityModel` v1，與 `champion` 別名指向的版本相同 |
| 存進 BentoML | `music_popularity_model`（bentoml.sklearn，194 KiB） |
| 本機 `bentoml serve` | 兩筆測試輸入預測 0.5383、0.8038，與 Chapter 8 直接用 MLflow 載入 `champion` 的結果相同 |
| Docker 容器 | `bentoml containerize` 約 1.5 分鐘，映像 1.38 GB；容器預測結果同上，記憶體約 244 MB |
| 錯誤輸入 | 只給 3 個值（書上的範例）時回傳 400，並說明需要 7 個值 |
| 不依賴 MLflow | 停止 MLflow、MinIO 並重啟服務容器後，仍可正常預測（模型已打包進映像） |

## 與書中做法的差異

| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| `service.py` | BentoML 0.13 的 `BentoService`、`@env`、`@artifacts`、`JsonInput` | BentoML 1.4 的 `@bentoml.service`、`@bentoml.api` | 舊寫法在 BentoML 1.0（2022 年）已移除；書上同時用了 1.x 的 `save_model` 和 `bentofile.yaml`，兩種版本混用無法執行 |
| API 的輸入與輸出 | `service.py` 讀 `data`、回傳 `result`，但 curl 範例送 `features`、回應 `prediction` | 照 curl 範例：送 `features`、回傳 `prediction`，並檢查要剛好 7 個值 | 書上前後不一致 |
| BentoML 容器 | compose 加入 `bentoml/bentoml:latest`（帳密 `minio_user`／`minio_pwd`），或 `bentoml/model-server:latest` 搭配 `sleep infinity` 進容器手動操作 | 在本機執行 `import_model.py`（連 `localhost:5000`、`localhost:9000`），再用 `bentoml containerize` 產生服務映像 | `bentoml/bentoml:latest` 已無法取得；帳密也和 Chapter 8 的 MinIO 不同。打包好的映像已含模型，執行時不需要連 MinIO |
| 搜尋的模型與標籤 | `LinearRegressionModel`、`stage=dev` | `MusicPopularityModel`、`stage=staging`；多個版本符合時取最新的 | 沿用 Chapter 8 註冊的名稱與標籤 |
| 下載模型與 Preprocessor | `download_artifacts(model_uri=...)` 下載後用 `joblib.load` 載入模型和另外註冊的 `MyPreprocessor` | 用書上 iii 的 `mlflow.sklearn.load_model(download_uri)` | MLflow 的 `download_artifacts` 沒有 `model_uri` 參數，下載結果也是資料夾，不能直接 `joblib.load`；Chapter 8 的模型是 Pipeline，前處理已包含在內 |
| BentoML 模型名稱 | `my_model_service`、`linear_regression_model` | `music_popularity_model`，metadata 記錄 MLflow 的模型名稱、版本與位置 | 對應本專案的模型 |
| `bentofile.yaml` 的 `service` | `service:PredictionService` | `bentoml_service.service:PredictionService`，並加上 `include` 和 Python 3.12 | 書上把 `service.py` 放在 `bentoml_service/` 裡，路徑要包含資料夾 |
| `requirements.txt` | 未列出內容 | 固定 scikit-learn、pandas、numpy 的版本 | 模型要用和訓練時相同版本的 scikit-learn 才能正確載入 |
| 自動化部署（GitHub Actions） | 本章開頭的流程第 6 步 | 未實作 | 書上 9-10 之後沒有這部分的內容；建置時也需要連本機的 MLflow，GitHub 的雲端環境連不到 |
| 適用的模型 | sklearn | sklearn | 目前的 `champion` 是 scikit-learn 的 GradientBoosting；若之後改成 XGBoost、LightGBM，要改用 `bentoml.mlflow.import_model` |
