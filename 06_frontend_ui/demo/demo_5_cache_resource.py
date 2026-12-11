# 6.2.2 使用 @st.cache_resource 快取資源物件
import time

import streamlit as st


class FakeModel:
    def __init__(self):
        time.sleep(5)  # 模擬模型載入很久

    def predict(self, x):
        return x * 2


@st.cache_resource
def load_model():
    return FakeModel()


st.title("Cache Resource 範例")

model = load_model()  # 只會在第一次執行時慢慢載入

input_val = st.number_input("輸入數字", value=1)
result = model.predict(input_val)
st.write(f"模型預測結果：{result}")
