"""把 Million Song Subset（10,000 個 h5 檔）寫入 PostgreSQL 的 artists、songs、audio_features。

執行前先 docker compose up -d，再執行：uv run python app.py
每次執行都會先刪除再重建這三張表。
"""

import glob
import math
import os

from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from model import Artist, AudioFeatures, Song, create_session, create_table, drop_table, engine
from utils import hdf5_getters
from utils.utils import extract_h5_info


def sanitize_value(value):
    """NaN 統一轉成 None，寫入資料庫時會變成 NULL。"""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return value


def sanitize_year(year: int):
    """MSD 用 0 表示年份不明，轉成 None。"""
    return year if year else None


def insert_song_data_bulk_mappings(session: Session, h5_data_list: list[dict]) -> None:
    """把一批歌曲資料寫入三張表；任何一步失敗就整批 rollback。"""
    try:
        # 1. 歌手：不同歌曲可能是同一位歌手，遇到重複的 artist_id 就略過
        artist_rows = [
            {
                "artist_id": info["artist_id"],
                "artist_name": info["artist_name"],
                "artist_hotness": sanitize_value(info["artist_hotness"]),
            }
            for info in h5_data_list
        ]
        stmt = insert(Artist).values(artist_rows).on_conflict_do_nothing(index_elements=["artist_id"])
        session.exec(stmt)

        # 2. 歌曲
        song_rows = [
            {
                "song_id": info["song_id"],
                "artist_id": info["artist_id"],
                "song_title": info["song_title"],
                "song_hotness": sanitize_value(info["song_hotness"]),
                "year": sanitize_year(info["year"]),
            }
            for info in h5_data_list
        ]
        session.bulk_insert_mappings(Song, song_rows)

        # 3. 音訊特徵
        feature_rows = [
            {"song_id": info["song_id"], **{k: sanitize_value(v) for k, v in info["audio_features"].items()}}
            for info in h5_data_list
        ]
        session.bulk_insert_mappings(AudioFeatures, feature_rows)

        session.commit()
        print(f"已寫入 {len(h5_data_list)} 筆")
    except Exception as e:
        session.rollback()
        print(f"批次寫入失敗：{e}")


def process_h5_files_in_batches(h5_files: list[str], batch_size: int = 1000) -> None:
    """逐一讀取 h5 檔，每累積 batch_size 首歌就寫入一次資料庫。"""
    batch: list[dict] = []

    def flush():
        with create_session() as session:
            insert_song_data_bulk_mappings(session, batch)
        batch.clear()

    for file_path in h5_files:
        try:
            h5 = hdf5_getters.open_h5_file_read(file_path)
        except Exception as e:
            print(f"無法開啟 {file_path}：{e}")
            continue
        try:
            for i in range(hdf5_getters.get_num_songs(h5)):
                batch.append(extract_h5_info(h5, i))
        except Exception as e:
            print(f"讀取 {file_path} 失敗：{e}")
        finally:
            h5.close()  # 不論成功與否都要關檔

        if len(batch) >= batch_size:
            flush()

    if batch:  # 最後不滿一批的資料
        flush()


if __name__ == "__main__":
    root_dir = os.path.join("dataset", "MillionSongSubset")
    h5_files = glob.glob(os.path.join(root_dir, "**", "*.h5"), recursive=True)
    print(f"找到 {len(h5_files)} 個 h5 檔")

    print("刪除舊資料表...")
    drop_table()
    print("建立資料表...")
    create_table()

    print("開始寫入資料...")
    process_h5_files_in_batches(h5_files, batch_size=1000)
    print("完成")
