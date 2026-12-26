# migrate_postgres.py：7.1.3 把本機 PostgreSQL 的資料搬到 Render（執行：uv run python migrate_postgres.py）
# 書中在主機執行 pg_dump > 檔案、psql < 檔案；PowerShell 5.1 不支援 <，> 也會改變編碼，
# 所以兩個指令都在 postgres_db 容器裡執行，主機不用另外安裝 psql。
import os
import subprocess
import sys
from urllib.parse import urlparse

from dotenv import load_dotenv

CONTAINER = "postgres_db"
LOCAL_USER = "username"
LOCAL_DB = "music_database"
DUMP_FILE = "/tmp/music_db_dump.sql"
TABLES = ["artists", "songs", "audio_features", "user_song_plays"]

COUNT_SQL = " UNION ALL ".join(f"SELECT '{t}', count(*) FROM {t}" for t in TABLES)
TABLE_COUNT_SQL = "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'"


def run_in_container(command: str) -> str:
    # -e 只傳變數名稱，值從目前的環境變數取得，密碼不會出現在指令中
    result = subprocess.run(
        ["docker", "exec", "-e", "RENDER_DATABASE_URL", CONTAINER, "sh", "-c", command],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        sys.exit(f"執行失敗：\n{result.stderr.strip()}")
    return result.stdout.strip()


def query_local(sql: str) -> str:
    return run_in_container(f'psql -U {LOCAL_USER} -d {LOCAL_DB} -At -c "{sql}"')


def query_render(sql: str) -> str:
    return run_in_container(f'psql "$RENDER_DATABASE_URL" -At -c "{sql}"')


def check_url() -> None:
    url = os.getenv("RENDER_DATABASE_URL")
    if not url:
        sys.exit("請先在 .env 填入 RENDER_DATABASE_URL")
    host = urlparse(url).hostname or ""
    if host.startswith("dpg-") and "." not in host:
        sys.exit("這是 Internal Database URL，只能在 Render 內部使用；請改填 External Database URL")


def main() -> None:
    load_dotenv()
    check_url()

    # Render 上已經有資料表時停止，避免重複匯入
    if query_render(TABLE_COUNT_SQL) != "0":
        sys.exit("Render 資料庫裡已經有資料表，停止匯入")

    print("1. 匯出本機資料…")
    run_in_container(f"pg_dump -U {LOCAL_USER} --no-owner --no-privileges -f {DUMP_FILE} {LOCAL_DB}")

    print("2. 匯入 Render（需要幾分鐘）…")
    # --single-transaction：中途失敗時全部取消，不會留下一半的資料
    run_in_container(
        f'psql "$RENDER_DATABASE_URL" -q -v ON_ERROR_STOP=1 --single-transaction -f {DUMP_FILE} > /dev/null'
    )
    run_in_container(f"rm {DUMP_FILE}")

    print("3. 比對筆數（本機 / Render）")
    local = dict(line.split("|") for line in query_local(COUNT_SQL).splitlines())
    render = dict(line.split("|") for line in query_render(COUNT_SQL).splitlines())
    for table in TABLES:
        mark = "一致" if local[table] == render[table] else "不一致！"
        print(f"   {table:<16} {local[table]:>8} / {render[table]:>8}  {mark}")
    print("Render 資料庫大小：", query_render("SELECT pg_size_pretty(pg_database_size(current_database()))"))
    if local != render:
        sys.exit("筆數不一致，請檢查匯入結果")


if __name__ == "__main__":
    main()
