"""為 Qdrant 的 user_song_vectors 建立 original_id 索引（書中沒有這一步，只需執行一次）。

/users/{user_id}/recommendations 會用 original_id 篩選出使用者的向量。
沒有索引時，Qdrant 要逐筆檢查 41 萬個點（約 0.8 秒）；建立 keyword 索引後約 0.03 秒。
重新執行 4.3 的 notebook 會重建 collection，索引也會消失，屆時要再執行一次。

執行：uv run python create_payload_index.py
"""

from qdrant_client import QdrantClient, models

from app.core.config import settings

client = QdrantClient(url=settings.VECTOR_DATABASE_URL)
client.create_payload_index(
    collection_name=settings.COLLECTION_NAME_USER_HISTORY,
    field_name="original_id",
    field_schema=models.PayloadSchemaType.KEYWORD,
    wait=True,
)
info = client.get_collection(settings.COLLECTION_NAME_USER_HISTORY)
print("payload 索引：", info.payload_schema)
