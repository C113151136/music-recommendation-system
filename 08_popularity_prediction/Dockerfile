FROM python:3.11-slim

WORKDIR /app

# 書上裝 mlflow 和 psycopg2-binary，這裡有兩處不同：
# 1. SQLAlchemy 2.1 起，postgresql:// 預設改用 psycopg（第 3 版）驅動，
#    只裝 psycopg2-binary 會出現 No module named 'psycopg'，所以改裝 psycopg[binary]。
# 2. artifacts 改存 MinIO（S3）後，伺服器列出、下載 artifacts 也要用 boto3，所以一併安裝。
# mlflow 版本固定成和本機 client 相同（3.19.0）。
RUN pip install --no-cache-dir mlflow==3.19.0 "psycopg[binary]" boto3

EXPOSE 5000

# 不寫 CMD：啟動指令統一放在 docker-compose.yml
