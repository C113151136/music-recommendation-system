# app/main.py
from fastapi import FastAPI

from app.api.routers import songs, users  # 導入 songs、users 路由

app = FastAPI()  # 創建 FastAPI 應用實例

# 包含路由，使其所有端點生效
# 這會將 songs.py、users.py 中定義的每個端點註冊到主應用程式
app.include_router(songs.router)
app.include_router(users.router)  # 新增：包含用戶推薦路由


@app.get("/")
async def root():
    """
    應用程式的根目錄端點，回傳歡迎訊息。
    """
    return {"message": "Hello Music Recommendation System!"}
