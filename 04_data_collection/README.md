# Chapter 4：資料搜集、處理和管理

```
04_data_collection/
├─ docker-compose.yml               # 複製自 3.6（PostgreSQL + Qdrant）
├─ model.py                         # 資料表：artists、songs、audio_features、user_song_plays
├─ app.py                           # 4.2：Million Song Subset → PostgreSQL
├─ utils/
│  ├─ hdf5_getters.py               # MSD 官方腳本（已修正 openFile → open_file）
│  └─ utils.py                      # extract_h5_info()
├─ notebooks/
│  ├─ process_million_song.ipynb    # 4.2.1：探索 HDF5、資料品質檢查
│  ├─ process_taste_profile.ipynb   # 4.3：聆聽紀錄 → PostgreSQL、user-song matrix、Qdrant
│  └─ process_spotify.ipynb         # 4.4：Spotify 資料清理、欄位轉換、分割
├─ .dvc/  .dvcignore                # 4.5：DVC 設定（以 dvc init --subdir 建立）
├─ dvc_dataset_demo/                # 4.5：DVC 版本管理示範（Git 只追蹤 .dvc 指標檔）
└─ dataset/                         # 原始資料（不進 Git）
```

## 執行步驟

```bash
docker compose up -d     # 若 03_database_demo 的服務正在執行，會被這份設定取代（同為 music_app 專案）
```

### 4.2 Million Song Subset
1. 下載 <http://labrosa.ee.columbia.edu/~dpwe/tmp/millionsongsubset.tar.gz>（1.98 GB；官網連結已失效），解壓到 `dataset/MillionSongSubset/`
2. `uv run python app.py`（約 1～2 分鐘；**每次執行會刪除並重建所有資料表**，包含 4.3 的 `user_song_plays`）

### 4.3 Taste Profile
1. 下載 <http://millionsongdataset.com/sites/default/files/challenge/train_triplets.txt.zip>（512 MB），解壓到 `dataset/train_triplets.txt`
2. 依序執行 `notebooks/process_taste_profile.ipynb`（約 3 分鐘）

### 4.4 Spotify Tracks Dataset
1. 下載 <https://huggingface.co/datasets/maharshipandya/spotify-tracks-dataset/resolve/main/dataset.csv>，存成 `dataset/spotify_track_dataset.csv`
   （和書中 Kaggle 版本為同一作者的相同資料，不需登入）
2. 執行 `notebooks/process_spotify.ipynb` → 產生 `spotify_track_dataset_current.csv`（100,000 筆）與 `spotify_track_dataset_new.csv`（12,419 筆）

### 4.5 DVC
DVC 遠端儲存設在 `資料庫/Projects/dvc_remote/`（和「music-recommendation-system」資料夾同一層，用相對路徑設定）。

```bash
uv run dvc pull                                  # 從遠端取得目前版本的資料
git checkout data-v1.0 -- dvc_dataset_demo/spotify_track_dataset.csv.dvc
uv run dvc checkout dvc_dataset_demo/spotify_track_dataset.csv.dvc   # 只把資料換成 v1.0
git checkout HEAD -- dvc_dataset_demo/spotify_track_dataset.csv.dvc
uv run dvc checkout dvc_dataset_demo/spotify_track_dataset.csv.dvc   # 換回最新版
uv run dvc status -c --all-tags                  # 確認所有標籤的資料都已推送到遠端
```

| 標籤 | 資料 | 筆數 | md5 |
|---|---|---|---|
| `data-v1.0` | spotify_track_dataset_current.csv | 100,000 | `0e8c94d8…` |
| `data-v2.0` | spotify_track_dataset_new.csv | 12,419 | `447f6f2e…` |

## 資料筆數

| 位置 | 名稱 | 筆數 |
|---|---|---|
| PostgreSQL | artists | 3,888 |
| PostgreSQL | songs | 10,000 |
| PostgreSQL | audio_features | 10,000 |
| PostgreSQL | user_song_plays | 772,661 |
| Qdrant | user_song_vectors（256 維、cosine） | 418,252 |

## 與書中做法的差異
| 項目 | 書中 | 本專案 | 原因 |
|---|---|---|---|
| Subset 下載網址 | 官網連結 | Columbia 鏡像 | 官網連結回傳 404 |
| `year` | 直接存 | 0 轉為 NULL | MSD 以 0 表示年份不明 |
| h5 關檔 | 在 try 內 | 在 finally | 讀檔失敗時也要關檔 |
| 讀取 triplets | 一次全部讀入 | 每次讀 500 萬筆並篩選 | 節省記憶體，結果相同 |
| `user_song_plays` | 無外鍵、無索引 | song_id 外鍵、user_id 與 song_id 索引 | 資料完整性與查詢效能 |
| 建立 CSR 矩陣 | `iterrows()` | `pd.factorize()` | 結果相同，速度快很多 |
| Qdrant 反查 user_id | 每次掃描整個 list | 事先建好索引陣列 | 避免 41 萬次全表掃描 |
| Qdrant port | 6333 | 16333 | 見 Ch3 |
| Spotify 資料來源 | Kaggle | Hugging Face（同作者、同內容） | Kaggle 需要登入 |
| 代碼轉文字 | `replace()` | `map()` | pandas 3 對 `replace()` 改變型別會發出警告 |
| 安裝 DVC | `pip install dvc` | `uv add dvc` | 專案統一用 uv 管理套件 |
| DVC 初始化 | `dvc init` | `dvc init --subdir` | Git repo 在上一層（music-recommendation-system），DVC 放在子資料夾 |
| v1.0 的 md5 | `ed0721…` | `0e8c94…` | 新版 pandas 寫出的 CSV 格式略有差異；筆數、欄位相同 |
