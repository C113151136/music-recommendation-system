# app/core/vector_store.py
from qdrant_client import QdrantClient

from app.core.config import settings


class VectorStore:
    """
    Qdrant 向量資料庫連接管理類別。
    """

    def __init__(self):
        # 初始化 Qdrant 客戶端，連線到指定 URL（Qdrant Cloud 另外需要 API key）
        self.client = QdrantClient(
            url=settings.VECTOR_DATABASE_URL,
            api_key=settings.VECTOR_DATABASE_API_KEY,
        )

    def close(self):
        """
        關閉 Qdrant 客戶端連線。
        """
        # 書中寫成 async 並 await close()；QdrantClient 是同步客戶端，close() 不能 await
        if self.client:
            self.client.close()
