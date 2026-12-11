# 6.2.2 使用 @st.cache_data 快取資料計算
import time

import streamlit as st


@st.cache_data
def slow_data_fetch(n):
    time.sleep(3)  # 模擬慢速資料讀取
    return list(range(n))


st.title("Cache Data 範例")

num = st.slider("選擇數字", 0, 100, 10)
data = slow_data_fetch(num)

st.write(f"資料長度：{len(data)}")
