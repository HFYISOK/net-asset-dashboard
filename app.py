import streamlit as st
import plotly.express as px
from data_manager import (
    load_data, save_data, get_latest_date,
    get_asset_data_for_date, save_asset_data, get_all_dates,
    validate_asset_data
)
from datetime import datetime
from typing import Dict, Any

# 应用配置
PAGE_CONFIG = {
    "page_title": "个人净资产配置看板",
    "page_icon": "💰",
    "layout": "wide"
}


def initialize_session_state() -> None:
    """初始化 session_state，加载数据"""
    try:
        if 'data' not in st.session_state:
            st.session_state.data = load_data()
    except RuntimeError as e:
        st.error(f"加载数据失败: {e}")
        st.session_state.data = {}


def main() -> None:
    """主应用函数"""
    st.set_page_config(**PAGE_CONFIG)

    st.title("💰 个人净资产配置看板")

    # 初始化数据
    initialize_session_state()

    data: Dict[str, Any] = st.session_state.data

    # 验证数据完整性
    if not data or "history" not in data:
        st.warning("数据尚未初始化，请先添加资产记录")
        return

    # TODO: 实现侧边栏编辑功能
    # TODO: 实现主界面查看功能


if __name__ == "__main__":
    main()
