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
