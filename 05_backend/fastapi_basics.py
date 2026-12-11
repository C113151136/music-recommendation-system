# 5.1.4 第一隻 API 與路徑參數（執行：uv run uvicorn fastapi_basics:app --reload）
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/songs/{song_id}")
async def get_song(song_id: int):
    # song_id 宣告為 int，傳入 /songs/abc 時 FastAPI 會自動回傳 422 驗證錯誤
    return {"song_id": song_id}
