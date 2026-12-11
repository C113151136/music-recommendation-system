# app/crud/crud_vector.py
from typing import List, Optional

from qdrant_client import models

from app.core.config import settings
from app.core.vector_store import VectorStore


class VectorRepository:
    def __init__(self):
        vector_store = VectorStore()
        self.vector_client = vector_store.client

    async def search_vector_by_user_id(self, user_id: str) -> Optional[List[float]]:
        """
        根據 user_id 搜尋對應的使用者向量。

        Args:
            user_id: 使用者 ID。

        Returns:
            如果找到，則回傳使用者向量 (List[float])；否則回傳 None。
        """
        try:
            # 使用 scroll API 搜尋
            # 加上 limit=1 因為我們預期每個 user_id 只有一個向量
            records, _ = self.vector_client.scroll(
                collection_name=settings.COLLECTION_NAME_USER_HISTORY,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="original_id",
                            match=models.MatchValue(value=user_id),
                        ),
                    ]
                ),
                limit=1,
                with_vectors=True,
            )

            # 如果找不到任何記錄，表示該使用者沒有向量
            if not records:
                print(f"找不到 user_id '{user_id}' 的向量。")
                return None

            # 回傳第一個找到的向量
            user_vector = records[0].vector
            return user_vector

        except Exception as e:
            print(f"搜尋 user_id '{user_id}' 的向量時發生錯誤: {e}")
            raise

    async def search_similar_users(self, query_vector: List[float], limit: int):
        """
        根據輸入的查詢向量（query_vector）在向量資料庫中搜尋相似的使用者。

        Args:
            query_vector (List[float]): 查詢的向量，通常代表某個使用者的特徵表示。
            limit (int): 要返回的相似使用者數量上限。

        Returns:
            向量搜尋結果，包含相似使用者的資料與其相似度。
        """
        try:
            # 書中用 search()；qdrant-client 1.20 已移除，改用 query_points()，參數意義相同
            results = self.vector_client.query_points(
                collection_name=settings.COLLECTION_NAME_USER_HISTORY,
                query=query_vector,
                limit=limit,
                with_payload=True,
            ).points

            return results

        except Exception as e:
            print(f"搜尋相似用戶的向量時發生錯誤: {e}")
            raise

    def cleanup(self):
        # QdrantClient 是同步客戶端，close() 不能 await
        self.vector_client.close()
