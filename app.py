import streamlit as st
import plotly.express as px
from data_manager import (
    load_data, save_data, get_latest_date,
    get_asset_data_for_date, save_asset_data, get_all_dates
)
from datetime import datetime

st.set_page_config(
    page_title="个人净资产配置看板",
    page_icon="💰",
    layout="wide"
)

st.title("💰 个人净资产配置看板")

# 加载数据
if 'data' not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

# TODO: 实现侧边栏编辑功能
# TODO: 实现主界面查看功能
