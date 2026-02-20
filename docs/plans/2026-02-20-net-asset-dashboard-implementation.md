# 个人净资产配置看板 - 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个基于 Streamlit 的本地个人净资产配置看板，支持月度复盘和历史数据对比

**Architecture:** 采用 Streamlit 作为前端框架，数据存储在本地 JSON 文件，使用 Plotly 进行数据可视化。界面分为侧边栏（编辑）和主界面（查看）两个区域，支持按日期查看历史资产数据。

**Tech Stack:** Streamlit, Plotly Express, Python datetime, JSON

---

### Task 1: 创建项目基础结构

**Files:**
- Create: `app.py`
- Create: `requirements.txt`
- Create: `data_manager.py`
- Create: `.gitignore`

**Step 1: 创建 requirements.txt**

```txt
streamlit>=1.28.0
plotly>=5.17.0
```

**Step 2: 创建 .gitignore**

```txt
assets.json
*.pyc
__pycache__/
```

**Step 3: 创建 data_manager.py 基础框架**

```python
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

DEFAULT_DATA = {
    "version": "1.0",
    "asset_categories": {
        "流动资产": ["现金", "银行卡", "理财"],
        "投资资产": ["股票", "基金", "债券"],
        "固定资产": ["房产", "汽车"],
        "负债": ["房贷", "车贷", "信用卡"]
    },
    "history": {}
}

DATA_FILE = Path(__file__).parent / "assets.json"


def load_data() -> Dict[str, Any]:
    """加载资产数据，如果文件不存在则创建默认数据"""
    if not DATA_FILE.exists():
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA.copy()

    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(data: Dict[str, Any]) -> None:
    """保存资产数据到文件"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_latest_date(data: Dict[str, Any]) -> Optional[str]:
    """获取最新日期的记录"""
    if not data["history"]:
        return None
    return max(data["history"].keys())


def get_asset_data_for_date(data: Dict[str, Any], date: str) -> Dict[str, Any]:
    """获取指定日期的资产数据"""
    if date not in data["history"]:
        return {}
    return data["history"][date]


def save_asset_data(data: Dict[str, Any], date: str, asset_data: Dict[str, Any]) -> Dict[str, Any]:
    """保存指定日期的资产数据"""
    data["history"][date] = asset_data
    save_data(data)
    return data


def get_all_dates(data: Dict[str, Any]) -> list:
    """获取所有历史日期列表"""
    return sorted(data["history"].keys(), reverse=True)
```

**Step 4: 创建 app.py 基础框架**

```python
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
```

**Step 5: 提交**

```bash
git add requirements.txt .gitignore data_manager.py app.py
git commit -m "feat: add project structure and basic framework"
```

---

### Task 2: 实现侧边栏编辑功能

**Files:**
- Modify: `app.py`

**Step 1: 在侧边栏添加编辑模式UI**

将 app.py 中的 TODO 部分替换为：

```python
# 侧边栏 - 编辑模式
with st.sidebar:
    st.header("📝 编辑资产")

    # 编辑日期
    latest_date = get_latest_date(data)
    if latest_date:
        default_edit_date = datetime.strptime(latest_date, "%Y-%m-%d").date()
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
        st.session_state.data = save_asset_data(data, edit_date_str, new_edit_data)
        st.success(f"已保存 {edit_date_str} 的数据！")
        st.rerun()
```

**Step 2: 运行验证**

```bash
streamlit run app.py
```

Expected: 侧边栏显示编辑日期、四个资产分类的展开器、各子项输入框和保存按钮

**Step 3: 提交**

```bash
git add app.py
git commit -m "feat: add sidebar editing functionality"
```

---

### Task 3: 实现主界面查看功能 - 指标卡片

**Files:**
- Modify: `app.py`

**Step 1: 在主界面顶部添加日期选择器和指标卡片**

在 app.py 中添加以下代码（在侧边栏代码之后）：

```python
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
for category in ["流动资产", "投资资产", "固定资产"]:
    for value in view_data.get(category, {}).values():
        total_assets += float(value)

# 计算总负债
total_liabilities = 0.0
for value in view_data.get("负债", {}).values():
    total_liabilities += float(value)

# 计算净资产
net_assets = total_assets - total_liabilities

# 显示三个指标卡片
metric_col1, metric_col2, metric_col3 = st.columns(3)
with metric_col1:
    st.metric(
        label="💎 净资产",
        value=f"{net_assets:,.2f}",
        delta=f"{'+' if net_assets >= 0 else ''}{net_assets:,.2f}"
    )
with metric_col2:
    st.metric(
        label="💰 总资产",
        value=f"{total_assets:,.2f}",
        delta=f"{total_assets:,.2f}"
    )
with metric_col3:
    st.metric(
        label="📉 总负债",
        value=f"{total_liabilities:,.2f}",
        delta=f"{total_liabilities:,.2f}"
    )
```

**Step 2: 运行验证**

```bash
streamlit run app.py
```

Expected: 主界面顶部显示日期选择器和三个指标卡片（净资产、总资产、总负债）

**Step 3: 提交**

```bash
git add app.py
git commit -m "feat: add main view metrics cards"
```

---

### Task 4: 实现主界面查看功能 - 资产配比饼图

**Files:**
- Modify: `app.py`

**Step 1: 添加资产配比饼图**

在 app.py 中添加以下代码（在指标卡片之后）：

```python
# 资产配比饼图
st.header("🥧 资产配比")

asset_values = []
asset_labels = []

for category in ["流动资产", "投资资产", "固定资产"]:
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
```

**Step 2: 运行验证**

```bash
streamlit run app.py
```

Expected: 主界面中间显示资产配比饼图

**Step 3: 提交**

```bash
git add app.py
git commit -m "feat: add asset allocation pie chart"
```

---

### Task 5: 添加错误处理和数据验证

**Files:**
- Modify: `data_manager.py`

**Step 1: 增强数据加载的错误处理**

更新 `load_data` 函数：

```python
def load_data() -> Dict[str, Any]:
    """加载资产数据，如果文件不存在或格式错误则创建默认数据"""
    if not DATA_FILE.exists():
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA.copy()

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)

        # 验证数据结构
        if not all(key in loaded_data for key in ["version", "asset_categories", "history"]):
            raise ValueError("数据结构不完整")

        return loaded_data
    except (json.JSONDecodeError, ValueError) as e:
        print(f"数据文件格式错误: {e}")
        backup_file = DATA_FILE.with_suffix('.json.backup')
        if DATA_FILE.exists():
            DATA_FILE.rename(backup_file)
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA.copy()
```

**Step 2: 添加数据验证辅助函数**

在 `data_manager.py` 中添加：

```python
def validate_asset_data(asset_data: Dict[str, Any]) -> bool:
    """验证资产数据格式是否正确"""
    required_categories = ["流动资产", "投资资产", "固定资产", "负债"]
    for category in required_categories:
        if category not in asset_data:
            return False
        if not isinstance(asset_data[category], dict):
            return False
    return True
```

**Step 3: 在 app.py 中添加错误提示**

在侧边栏保存按钮部分添加：

```python
    # 保存按钮
    if st.button("💾 保存数据", type="primary", use_container_width=True):
        if validate_asset_data(new_edit_data):
            st.session_state.data = save_asset_data(data, edit_date_str, new_edit_data)
            st.success(f"已保存 {edit_date_str} 的数据！")
            st.rerun()
        else:
            st.error("数据格式错误，请检查输入")
```

同时在文件顶部添加导入：

```python
from data_manager import (
    load_data, save_data, get_latest_date,
    get_asset_data_for_date, save_asset_data, get_all_dates,
    validate_asset_data  # 添加这个
)
```

**Step 4: 运行验证**

```bash
streamlit run app.py
```

Expected: 程序正常启动，可以正常保存和加载数据

**Step 5: 提交**

```bash
git add data_manager.py app.py
git commit -m "feat: add error handling and data validation"
```

---

### Task 6: 添加 README 文档

**Files:**
- Create: `README.md`

**Step 1: 创建 README.md**

```markdown
# 个人净资产配置看板

一个基于 Streamlit 的本地个人净资产配置看板，用于月度复盘，支持资产数据的历史记录和可扩展的资产分类。

## 功能特性

- 📝 **侧边栏编辑**: 按日期编辑各资产分类下的数值
- 📊 **指标卡片**: 显示净资产、总资产、总负债
- 🥧 **资产配比图**: 可视化展示各资产大类占比
- 📅 **历史记录**: 支持查看不同日期的资产数据
- 💾 **本地存储**: 数据保存在本地 JSON 文件

## 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
streamlit run app.py
```

## 数据结构

应用会在当前目录创建 `assets.json` 文件，数据结构如下：

```json
{
  "version": "1.0",
  "asset_categories": {
    "流动资产": ["现金", "银行卡", "理财"],
    "投资资产": ["股票", "基金", "债券"],
    "固定资产": ["房产", "汽车"],
    "负债": ["房贷", "车贷", "信用卡"]
  },
  "history": {
    "2026-02-20": {
      "流动资产": {"现金": 10000, "银行卡": 50000, "理财": 20000},
      "投资资产": {"股票": 30000, "基金": 15000, "债券": 10000},
      "固定资产": {"房产": 800000, "汽车": 150000},
      "负债": {"房贷": 500000, "车贷": 80000, "信用卡": 5000}
    }
  }
}
```

## 自定义资产分类

如需自定义资产分类，请直接编辑 `assets.json` 中的 `asset_categories` 字段。

## 界面说明

### 侧边栏（编辑模式）
- 选择编辑日期
- 展开各资产分类
- 输入/修改各项数值
- 点击"保存数据"按钮保存

### 主界面（查看模式）
- 选择查看日期
- 查看三个指标卡片（净资产、总资产、总负债）
- 查看资产配比饼图

## 技术栈

- Streamlit
- Plotly Express
- Python datetime
- JSON
```

**Step 2: 提交**

```bash
git add README.md
git commit -m "docs: add README documentation"
```

---

## 完成验证

运行以下命令验证应用完整功能：

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动应用
streamlit run app.py

# 3. 验证功能
# - 侧边栏显示编辑日期和资产分类输入框
# - 输入数值后点击保存
# - 主界面显示三个指标卡片
# - 主界面显示资产配比饼图
# - 选择不同查看日期，卡片和饼图动态更新
```

## 预期结果

- ✅ 应用正常启动，界面布局正确
- ✅ 可以编辑和保存资产数据
- ✅ 指标卡片正确计算和显示
- ✅ 饼图正确显示资产配比
- ✅ 支持查看历史日期数据
- ✅ 错误处理正常工作
