"""9.1.1～9.1.2：依標籤找出 MLflow 上的模型版本，下載後存進 BentoML 模型庫。

執行前先啟動 Chapter 8 的 MLflow（08_popularity_prediction 的 docker compose）。
"""

import os

import bentoml
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient

# 讓 MLflow 能從 MinIO 下載模型檔（和 Chapter 8 相同的 S3 設定）
os.environ.setdefault("MLFLOW_S3_ENDPOINT_URL", "http://localhost:9000")
os.environ.setdefault("AWS_ACCESS_KEY_ID", "mlflow_access_key")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "mlflow_secret_key")
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))

FEATURES = ["year", "artist_hotness", "loudness", "tempo", "key", "listener_count", "total_plays"]

client = MlflowClient()
model_name = "MusicPopularityModel"
target_tag_key = "stage"
target_tag_value = "staging"

# 搜尋符合 tag 的模型版本（有多個版本符合時取最新的）
target_version = None
download_uri = None
model_versions = client.search_model_versions(f"name='{model_name}'")
for mv in sorted(model_versions, key=lambda v: int(v.version), reverse=True):
    tags = client.get_model_version(mv.name, mv.version).tags
    if tags.get(target_tag_key) == target_tag_value:
        target_version = mv.version
        download_uri = client.get_model_version_download_uri(mv.name, mv.version)
        break

if target_version is None:
    raise SystemExit(f"找不到 {target_tag_key}={target_tag_value} 的 {model_name} 版本")

champion = client.get_model_version_by_alias(model_name, "champion").version
print(f"找到 {model_name} 版本 {target_version}（champion 別名指向版本 {champion}）")
print("模型位置:", download_uri)

# 載入 MLflow 模型。Chapter 8 的模型是 Pipeline，前處理（補值）已包含在內，不需要另外下載 Preprocessor
model = mlflow.sklearn.load_model(download_uri)

# 註冊至 BentoML
bento_model = bentoml.sklearn.save_model(
    "music_popularity_model",
    model,
    metadata={
        "mlflow_model_name": model_name,
        "mlflow_model_version": target_version,
        "mlflow_model_uri": download_uri,
        "features": FEATURES,
    },
)

print("Model saved to BentoML:", bento_model)
