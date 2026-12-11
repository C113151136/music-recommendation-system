# Chapter 6：搜尋畫面的 UI 建立（Streamlit）

```
06_frontend_ui/
├─ main.py                     # 6.3：音樂推薦系統搜尋網頁
├─ demo/                       # 6.2：Streamlit 核心概念範例
│  ├─ demo_1.py                # 基本介面
│  ├─ demo_2.py                # 互動元件：簡易音樂推薦系統
│  ├─ demo_3_session_state.py  # st.session_state
│  ├─ demo_4_cache_data.py     # @st.cache_data
│  ├─ demo_5_cache_resource.py # @st.cache_resource
│  ├─ demo_6_sidebar.py        # 側邊欄
│  ├─ demo_7_columns.py        # 多欄（album_cover.jpg 為自製示意圖）
│  └─ demo_8_tabs.py           # 分頁標籤
├─ .env.example                # 複製成 .env（FASTAPI_URL）
└─ pyproject.toml
```

## 執行步驟

前提：資料庫已啟動（`04_data_collection` 的 docker compose），並在 `05_backend` 啟動 FastAPI。

```bash
cp .env.example .env
uv sync
uv run streamlit run main.py        # 開啟 http://localhost:8501
uv run streamlit run demo/demo_2.py # 執行範例（其他範例同理）
```

## 頁面

| 分頁 | 功能 | 呼叫的 API |
|---|---|---|
| 探索所有歌曲 | 輸入 skip、limit，以 5 欄卡片顯示歌名、歌手、歌曲 ID | `GET /songs/` |
| 推薦與歌曲清單 | 從前 10 位使用者中選一位，顯示推薦歌曲卡片 | `GET /users/`、`GET /users/{user_id}/recommendations` |

## 測試結果（以 Streamlit AppTest 模擬操作）

- 探索所有歌曲：skip=0、limit=10 → 10 張卡片。
- 推薦與歌曲清單：前 10 位使用者中 5 位有推薦（3～10 首），5 位顯示「目前沒有找到推薦歌曲」。書中圖 6-23 的使用者 `0000d3c8…` 取得 10 首，其中包含書中也出現的 Drive。
- 後端未啟動：顯示「無法連線到後端服務」，下拉選單為「無可用使用者」，程式不會中斷。
- 8 個範例都能正常執行。

沒有推薦的使用者大多只聽過一首歌（見 Ch5 README）。書中提到資料只是 subset，有時找不到可推薦的歌，所以用提示訊息處理，這裡照書做。

## 與書中做法的差異
| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| 請求 `/songs` | `/songs` | `/songs/` | 路由定義在 `/songs/`，少斜線會多一次 307 轉址 |
| `data` 變數 | 只在成功時設定 | 先設為 `None` | 失敗時後面的 `if data` 會出現 NameError；連線失敗時也不再多顯示「沒有資料」 |
| 推薦 API 回傳 404 | 未處理 | 顯示「沒有找到推薦歌曲」 | 查無向量時後端回傳 404 |
| 歌曲卡片 | 兩個分頁各寫一次 HTML | 抽成 `song_card()`、`show_song_cards()` | 避免重複；樣式與書中相同 |
| 卡片中的歌名、歌手 | 直接放進 HTML | 先用 `html.escape()` 跳脫 | 名稱若含 `<`、`>` 會破壞版面 |
| `FASTAPI_URL` | 無預設值 | 預設 `http://localhost:8000` | 沒有 .env 時也能執行 |
| demo 檔名 | 只命名 demo_1、demo_2 | 其餘依主題命名 | 書中未指定檔名 |
| 專輯封面圖 | 自備 | Pillow 產生的示意圖 | 書中圖片未提供 |
