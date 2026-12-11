"""確認 PostgreSQL 與 Qdrant 都能連線（先在本資料夾執行 docker compose up -d）。

執行：uv run python check_connections.py
"""

from qdrant_client import QdrantClient
from sqlalchemy import text
from sqlmodel import create_engine

POSTGRES_URL = "postgresql+psycopg2://username:password@localhost:5432/music_database"
QDRANT_PORT = 16333


def check_postgres() -> None:
    engine = create_engine(POSTGRES_URL)
    with engine.connect() as conn:
        version = conn.execute(text("SELECT version()")).scalar_one()
    print(f"[OK] PostgreSQL：{version.split(',')[0]}")


def check_qdrant() -> None:
    client = QdrantClient("localhost", port=QDRANT_PORT)
    collections = [c.name for c in client.get_collections().collections]
    print(f"[OK] Qdrant：collections = {collections}")


if __name__ == "__main__":
    for check in (check_postgres, check_qdrant):
        try:
            check()
        except Exception as e:
            print(f"[FAIL] {check.__name__}：{e}")
