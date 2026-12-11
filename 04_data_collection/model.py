"""music_database 的資料表定義：artists、songs、audio_features、user_song_plays。

artists 1 ── * songs 1 ── 1 audio_features
               songs 1 ── * user_song_plays
"""

import os
from typing import Optional

from sqlmodel import Field, Relationship, Session, SQLModel, create_engine

# SQLAlchemy 2.1 的 postgresql:// 預設是 psycopg 3，這裡安裝的是 psycopg2，所以明確指定驅動
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://username:password@localhost:5432/music_database",
)

engine = create_engine(DATABASE_URL)


class Artist(SQLModel, table=True):
    __tablename__ = "artists"

    artist_id: str = Field(primary_key=True)
    artist_name: str
    artist_hotness: float | None = None

    # 一位歌手有多首歌
    songs: list["Song"] = Relationship(back_populates="artist")


class Song(SQLModel, table=True):
    __tablename__ = "songs"

    song_id: str = Field(primary_key=True)
    song_title: str = Field(index=True)
    artist_id: str = Field(foreign_key="artists.artist_id", index=True)
    song_hotness: float | None = None
    year: int | None = Field(default=None, index=True)

    # 每首歌屬於一位歌手
    artist: Artist | None = Relationship(back_populates="songs")
    # 每首歌最多一筆音訊特徵（uselist=False 讓這個關聯變成一對一）
    # 尚未定義的類別要寫成 Optional["類別"]；寫成 "AudioFeatures | None" 字串，SQLModel 無法解析
    audio_features: Optional["AudioFeatures"] = Relationship(
        back_populates="song", sa_relationship_kwargs={"uselist": False}
    )


class AudioFeatures(SQLModel, table=True):
    __tablename__ = "audio_features"

    # 主鍵同時也是參照 songs 的外鍵
    song_id: str = Field(foreign_key="songs.song_id", primary_key=True)
    danceability: float | None = None
    energy: float | None = None
    key: int | None = None
    loudness: float | None = None
    tempo: float | None = None

    song: Song | None = Relationship(back_populates="audio_features")


class UserSongPlay(SQLModel, table=True):
    """Taste Profile 的聆聽紀錄：某位使用者播放某首歌幾次。"""

    __tablename__ = "user_song_plays"

    id: int | None = Field(default=None, primary_key=True)
    # 書中沒有外鍵與索引；這裡加上外鍵確保 song_id 一定存在於 songs，
    # 並為 user_id、song_id 建索引，加快「某使用者聽過哪些歌」「誰聽過這首歌」的查詢
    user_id: str = Field(max_length=40, nullable=False, index=True)
    song_id: str = Field(max_length=18, nullable=False, foreign_key="songs.song_id", index=True)
    play_count: int = Field(nullable=False)


def create_table(engine=engine) -> None:
    """建立所有資料表（已存在的表不會被覆蓋）。"""
    SQLModel.metadata.create_all(engine)


def drop_table(engine=engine) -> None:
    """刪除本檔案定義的所有資料表。"""
    SQLModel.metadata.drop_all(engine)


def create_session(engine=engine) -> Session:
    """建立新的 session；呼叫端用完要 close()，或搭配 with 使用。"""
    return Session(engine)
