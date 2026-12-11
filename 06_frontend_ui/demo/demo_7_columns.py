# 6.2.3 版面佈局：多欄
from pathlib import Path

import streamlit as st

# 圖片放在與本檔案相同的資料夾，從哪個目錄執行都找得到
cover = Path(__file__).with_name("album_cover.jpg")

# 創建兩欄，左欄寬度是右欄的一半
col1, col2 = st.columns([1, 2])

with col1:
    st.image(str(cover), caption="專輯封面")
with col2:
    st.header("推薦歌曲：きらり (Kirari)")
    st.write("歌手：藤井風")
