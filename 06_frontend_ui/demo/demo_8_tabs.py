# 6.2.3 版面佈局：分頁標籤
import streamlit as st

# 創建兩個分頁標籤，名稱分別為「推薦音樂」和「搜尋音樂」
tab_recommend, tab_search = st.tabs(["🎶 推薦音樂", "🔍 搜尋音樂"])

# 填入「推薦音樂」分頁的內容
with tab_recommend:
    st.header("為你精選的推薦音樂")
    st.write("這裡是根據你的聆聽習慣，為你量身打造的推薦音樂列表。")
    st.button("🔄 更新推薦")

# 填入「搜尋音樂」分頁的內容
with tab_search:
    st.header("搜尋你想聽的音樂")
    search_query = st.text_input("請輸入歌曲或歌手名稱：")
    if st.button("🔎 開始搜尋"):
        if search_query:
            st.write(f"正在搜尋關於 **'{search_query}'** 的音樂...")
        else:
            st.warning("請輸入搜尋關鍵字！")
