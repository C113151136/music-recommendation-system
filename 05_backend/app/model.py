"""資料表模型，與 04_data_collection/model.py 相同（API 只讀取，不建表）。

artists 1 ── * songs 1 ── 1 audio_features
               songs 1 ── * user_song_plays
"""

from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class Artist(SQLModel, table=True):
    __tablename__ = "artists"

    artist_id: str = Field(primary_key=True)
    artist_name: str
    artist_hotness: float | None = None

    songs: list["Song"] = Relationship(back_populates="artist")


class Song(SQLModel, table=True):
    __tablename__ = "songs"

    song_id: str = Field(primary_key=True)
    song_title: str = Field(index=True)
    artist_id: str = Field(foreign_key="artists.artist_id", index=True)
    song_hotness: float | None = None
    year: int | None = Field(default=None, index=True)

    artist: Artist | None = Relationship(back_populates="songs")
    audio_features: Optional["AudioFeatures"] = Relationship(
        back_populates="song", sa_relationship_kwargs={"uselist": False}
    )


class AudioFeatures(SQLModel, table=True):
    __tablename__ = "audio_features"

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
    user_id: str = Field(max_length=40, nullable=False, index=True)
    song_id: str = Field(max_length=18, nullable=False, foreign_key="songs.song_id", index=True)
    play_count: int = Field(nullable=False)
