# upload_to_qdrant_cloud.py：7.3.2 上傳使用者向量到 Qdrant Cloud（執行：uv run python upload_to_qdrant_cloud.py）
# 書中是重跑 4.3.4（重新計算 SVD 再上傳）；本機 Qdrant 已經有算好的向量，這裡直接讀出來上傳，內容相同。
# 中斷時重新執行即可，會從雲端已有的筆數繼續。
import os
import sys
import time

from dotenv import load_dotenv
from qdrant_client import QdrantClient, models

COLLECTION_NAME = "user_song_vectors"
VECTOR_SIZE = 256
BATCH_SIZE = 100  # 書中建議：寫入遠端時 batch_size 調小
MAX_RETRIES = 5


def connect_cloud() -> QdrantClient:
    url = os.getenv("QDRANT_CLOUD_URL")
    api_key = os.getenv("QDRANT_CLOUD_API_KEY")
    if not url or not api_key:
        sys.exit("請先在 .env 填入 QDRANT_CLOUD_URL 和 QDRANT_CLOUD_API_KEY")
    # gRPC 以二進位傳送向量，傳輸量比 REST 的 JSON 小很多
    return QdrantClient(
        url=url,
        api_key=api_key,
        prefer_grpc=True,
        grpc_port=int(os.getenv("QDRANT_CLOUD_GRPC_PORT", "6334")),
        timeout=60,
    )


def upsert_with_retry(cloud: QdrantClient, points: list[models.PointStruct]) -> None:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            cloud.upsert(collection_name=COLLECTION_NAME, points=points)
            return
        except Exception as e:
            if attempt == MAX_RETRIES:
                sys.exit(f"上傳失敗，請稍後重新執行（會從中斷的地方繼續）：{e}")
            time.sleep(2**attempt)


def main() -> None:
    load_dotenv()
    local = QdrantClient(url="http://localhost:16333", grpc_port=16334, prefer_grpc=True, timeout=60)
    cloud = connect_cloud()

    # 檢查 Collection 是否存在，若不存在則建立
    if not cloud.collection_exists(COLLECTION_NAME):
        cloud.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(size=VECTOR_SIZE, distance=models.Distance.COSINE),
        )
        # 依使用者 ID 查向量用的索引（見 05_backend/create_payload_index.py）
        cloud.create_payload_index(COLLECTION_NAME, "original_id", models.PayloadSchemaType.KEYWORD, wait=True)

    total = local.count(COLLECTION_NAME, exact=True).count
    # 點的 id 是 0、1、2…，而且依序上傳，所以雲端的筆數就是下一個要上傳的 id
    done = cloud.count(COLLECTION_NAME, exact=True).count
    print(f"本機 {total:,} 筆，雲端已有 {done:,} 筆")

    offset = done if done < total else None
    start_time, start_done, next_report = time.time(), done, done
    while offset is not None:
        records, offset = local.scroll(
            COLLECTION_NAME, limit=BATCH_SIZE, offset=offset, with_payload=True, with_vectors=True
        )
        upsert_with_retry(
            cloud, [models.PointStruct(id=r.id, vector=r.vector, payload=r.payload) for r in records]
        )
        done += len(records)
        if done >= next_report or offset is None:
            elapsed = time.time() - start_time
            remaining = elapsed / (done - start_done) * (total - done)
            print(f"已上傳 {done:,} / {total:,}（剩餘約 {remaining / 60:.0f} 分鐘）", flush=True)
            next_report += 20_000

    cloud_total = cloud.count(COLLECTION_NAME, exact=True).count
    print("資料數量：", cloud_total)
    if cloud_total != total:
        sys.exit("筆數和本機不一致，請重新執行")


if __name__ == "__main__":
    main()
