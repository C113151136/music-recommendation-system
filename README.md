# 音樂搜尋與推薦系統

資料庫課程期中專題。參考《手把手帶你實作完整機器學習專案》（徐歆閔）。
規劃內容見 [docs/專題規劃書.md](docs/專題規劃書.md)，製作過程見 [工作日誌.md](工作日誌.md)。

## 技術
uv · PostgreSQL · Qdrant · SQLModel · DVC · FastAPI · Streamlit · Docker · Render · Qdrant Cloud · MLflow · MinIO · BentoML

## 環境需求
| 工具 | 安裝方式 |
|---|---|
| Python 3.12+ | <https://www.python.org/downloads/> |
| Git | <https://git-scm.com/downloads> |
| Docker Desktop | <https://www.docker.com/products/docker-desktop/>（教育用途免費），使用前要先開啟 |
| uv | PowerShell 執行：`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"`，裝完後重開終端機 |

## 專案結構
| 資料夾 | 內容 |
|---|---|
| `docs/` | Ch1 專題規劃書 |
| `03_database_demo/` | Ch3 PostgreSQL、Qdrant 示範 |
| `04_data_collection/` | Ch4 資料處理（MSD、Taste Profile、Spotify）、DVC |
| `05_backend/` | Ch5 FastAPI 搜尋與推薦 API |
| `06_frontend_ui/` | Ch6 Streamlit 網頁 |
| `07_cloud_deploy/` | Ch7 雲端部署（Render、Qdrant Cloud、Streamlit Community Cloud） |
| `08_popularity_prediction/` | Ch8 音樂熱門度預測模型（MLflow + PostgreSQL + MinIO） |
| `09_model_deployment/` | Ch9 用 BentoML 部署熱門度模型（預測 API、Docker 映像） |

## 快速啟動
資料下載與匯入步驟見 [04_data_collection/README.md](04_data_collection/README.md)，完成後依序開三個終端機：

```bash
# 1. 資料庫（PostgreSQL + Qdrant）
cd 04_data_collection && docker compose up -d

# 2. 後端 API → http://localhost:8000/docs
cd 05_backend && cp .env.example .env && uv run uvicorn app.main:app --reload

# 3. 前端網頁 → http://localhost:8501
cd 06_frontend_ui && cp .env.example .env && uv run streamlit run main.py
```
