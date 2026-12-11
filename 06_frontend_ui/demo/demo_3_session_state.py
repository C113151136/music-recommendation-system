# 6.2.2 使用 st.session_state 儲存互動狀態
import streamlit as st

st.title("Session State 範例")

if "count" not in st.session_state:
    st.session_state.count = 0


def increment():
    st.session_state.count += 1


st.write("目前計數：", st.session_state.count)
st.button("點我加一", on_click=increment)
