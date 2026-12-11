# 6.2.3 版面佈局：側邊欄
import streamlit as st

# 側邊欄的內容
# 將所有元件都自動放置於側邊欄
with st.sidebar:
    st.header("📊 設定選項")
    year = st.slider("選擇年份", 2000, 2024, 2023)  # 2023 為預設值
    st.write(f"您選擇的年份是：**{year}**")

# 主區域的內容
# 不在 'with st.sidebar:' 語法塊內的元件會顯示在主要內容區
st.title("📈 年度資料分析報告")
st.write(f"目前顯示 **{year}** 年的綜合資料。請在左側側邊欄調整年份來查看不同時期的數據。")
