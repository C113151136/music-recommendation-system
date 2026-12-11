# app/core/config.py
import re
from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 指定環境變數檔案和編碼
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    PROJECT_NAME: str = "Music API"
    VERSION: str = "1.0.0"
    API_STR: str = "/api"

    # 從環境變數讀取資料庫連線資訊（DATABASE_USERNAME、DATABASE_PASSWORD 寫在 .env）
    DATABASE_USERNAME: str | None = None
    DATABASE_PASSWORD: str | None = None
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "music_database"

    # Ch7：Render 直接提供完整的連線網址；沒有設定時，用上面的帳密組出本機的網址
    DATABASE_URL: str | None = None

    # Qdrant：Windows 保留了 6333 附近的 port，docker-compose 改對應到 16333（見 Ch3）
    VECTOR_DATABASE_URL: str = "http://localhost:16333"
    # Ch7：Qdrant Cloud 需要 API key；本機的 Qdrant 不用
    VECTOR_DATABASE_API_KEY: str | None = None
    COLLECTION_NAME_SONG: str = "song_features"
    COLLECTION_NAME_USER_HISTORY: str = "user_song_vectors"

    @model_validator(mode="after")
    def build_database_url(self) -> "Settings":
        if self.DATABASE_URL is None:
            if not (self.DATABASE_USERNAME and self.DATABASE_PASSWORD):
                raise ValueError("請設定 DATABASE_URL，或 DATABASE_USERNAME 和 DATABASE_PASSWORD")
            self.DATABASE_URL = (
                f"postgresql://"
                f"{self.DATABASE_USERNAME}:{self.DATABASE_PASSWORD}@"
                f"{self.DATABASE_HOST}:{self.DATABASE_PORT}/"
                f"{self.DATABASE_NAME}"
            )
        # SQLAlchemy 2.1 的 postgresql:// 預設是 psycopg 3，這裡安裝的是 psycopg2，所以明確指定驅動
        # Render 提供的網址是 postgresql://（舊格式為 postgres://），一併換掉
        self.DATABASE_URL = re.sub(r"^postgres(ql)?://", "postgresql+psycopg2://", self.DATABASE_URL)
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
