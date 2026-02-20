import streamlit as st
import plotly.express as px
from data_manager import (
    load_data, save_data, get_latest_date,
    get_asset_data_for_date, save_asset_data, get_all_dates,
    validate_asset_data
)
from datetime import datetime
from typing import Dict, Any

# 资产分类常量
ASSET_CATEGORIES_FOR_CALCULATION = ["流动资产", "投资资产", "固定资产"]
LIABILITIES_CATEGORY = "负债"
DATE_FORMAT = "%Y-%m-%d"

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

    # 侧边栏 - 编辑模式
    with st.sidebar:
        st.header("📝 编辑资产")

        # 编辑日期
        latest_date = get_latest_date(data)
        if latest_date:
            try:
                default_edit_date = datetime.strptime(latest_date, "%Y-%m-%d").date()
            except ValueError:
                st.warning(f"日期格式错误: {latest_date}")
                default_edit_date = datetime.now().date()
        else:
            default_edit_date = datetime.now().date()

        edit_date = st.date_input(
            "编辑日期",
            value=default_edit_date,
            key="edit_date"
        )

        edit_date_str = edit_date.strftime("%Y-%m-%d")

        # 获取当前编辑日期的数据
        edit_data = get_asset_data_for_date(data, edit_date_str)
        new_edit_data = {}

        # 创建资产分类输入框
        for category, items in data["asset_categories"].items():
            with st.expander(f"📁 {category}", expanded=True):
                category_data = edit_data.get(category, {})
                new_edit_data[category] = {}
                for item in items:
                    default_value = category_data.get(item, 0.0)
                    value = st.number_input(
                        item,
                        value=float(default_value),
                        min_value=0.0,
                        step=1000.0,
                        key=f"{edit_date_str}_{category}_{item}"
                    )
                    new_edit_data[category][item] = value

        # 保存按钮
        if st.button("💾 保存数据", type="primary", use_container_width=True):
            if validate_asset_data(new_edit_data):
                st.session_state.data = save_asset_data(data, edit_date_str, new_edit_data)
                st.success(f"已保存 {edit_date_str} 的数据！")
                st.rerun()
            else:
                st.error("数据格式错误，请检查输入")

    # 主界面 - 查看模式
    st.header("📊 资产概览")

    # 查看日期选择器
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        all_dates = get_all_dates(data)
        if all_dates:
            default_view_date = datetime.strptime(all_dates[0], "%Y-%m-%d").date()
        else:
            default_view_date = datetime.now().date()

        view_date = st.date_input(
            "查看日期",
            value=default_view_date,
            key="view_date"
        )
        view_date_str = view_date.strftime("%Y-%m-%d")

    # 获取查看日期的数据
    view_data = get_asset_data_for_date(data, view_date_str)

    # 计算总资产
    total_assets = 0.0
    for category in ASSET_CATEGORIES_FOR_CALCULATION:
        category_values = view_data.get(category, {})
        for amount in category_values.values():
            try:
                total_assets += float(amount)
            except (ValueError, TypeError):
                pass  # 忽略无效数据

    # 计算总负债
    total_liabilities = 0.0
    for amount in view_data.get(LIABILITIES_CATEGORY, {}).values():
        try:
            total_liabilities += float(amount)
        except (ValueError, TypeError):
            pass  # 忽略无效数据

    # 计算净资产
    net_assets = total_assets - total_liabilities

    # 显示三个指标卡片
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    with metric_col1:
        st.metric(
            label="💎 净资产",
            value=f"{net_assets:,.2f}"
        )
    with metric_col2:
        st.metric(
            label="💰 总资产",
            value=f"{total_assets:,.2f}"
        )
    with metric_col3:
        st.metric(
            label="📉 总负债",
            value=f"{total_liabilities:,.2f}"
        )

    # 资产配比饼图
    st.header("🥧 资产配比")

    asset_values = []
    asset_labels = []

    for category in ASSET_CATEGORIES_FOR_CALCULATION:
        category_total = sum(float(v) for v in view_data.get(category, {}).values())
        if category_total > 0:
            asset_values.append(category_total)
            asset_labels.append(category)

    if asset_values:
        fig = px.pie(
            values=asset_values,
            names=asset_labels,
            title="资产大类占比",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无资产数据，请在侧边栏添加数据后保存")


if __name__ == "__main__":
    main()
