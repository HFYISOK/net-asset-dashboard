import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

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
    """加载资产数据，如果文件不存在则创建默认数据。

    Returns:
        Dict[str, Any]: 加载的数据字典

    Raises:
        RuntimeError: 当文件读取或 JSON 解析失败时
    """
    if not DATA_FILE.exists():
        try:
            save_data(DEFAULT_DATA)
            return DEFAULT_DATA.copy()
        except Exception as e:
            logger.error(f"创建默认数据文件失败: {e}")
            raise RuntimeError(f"无法创建数据文件: {e}") from e

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"JSON 解析失败: {e}")
        raise RuntimeError(f"数据文件格式错误: {e}") from e
    except IOError as e:
        logger.error(f"文件读取失败: {e}")
        raise RuntimeError(f"无法读取数据文件: {e}") from e


def save_data(data: Dict[str, Any]) -> None:
    """保存资产数据到文件。

    Args:
        data: 要保存的数据字典

    Raises:
        RuntimeError: 当文件写入失败时
    """
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        logger.error(f"文件写入失败: {e}")
        raise RuntimeError(f"无法写入数据文件: {e}") from e


def get_latest_date(data: Dict[str, Any]) -> Optional[str]:
    """获取最新日期的记录。

    Args:
        data: 数据字典

    Returns:
        Optional[str]: 最新日期字符串，如果没有历史记录则返回 None
    """
    if not data.get("history"):
        return None
    return max(data["history"].keys())


def get_asset_data_for_date(data: Dict[str, Any], date: str) -> Dict[str, Any]:
    """获取指定日期的资产数据。

    Args:
        data: 数据字典
        date: 日期字符串 (YYYY-MM-DD)

    Returns:
        Dict[str, Any]: 该日期的资产数据，如果不存在则返回空字典
    """
    return data.get("history", {}).get(date, {})


def save_asset_data(data: Dict[str, Any], date: str, asset_data: Dict[str, Any]) -> Dict[str, Any]:
    """保存指定日期的资产数据。

    Args:
        data: 数据字典
        date: 日期字符串 (YYYY-MM-DD)
        asset_data: 资产数据字典

    Returns:
        Dict[str, Any]: 更新后的数据字典
    """
    if "history" not in data:
        data["history"] = {}
    data["history"][date] = asset_data
    save_data(data)
    return data


def get_all_dates(data: Dict[str, Any]) -> List[str]:
    """获取所有历史日期列表。

    Args:
        data: 数据字典

    Returns:
        List[str]: 排序后的日期列表，最新的在前
    """
    history = data.get("history", {})
    return sorted(history.keys(), reverse=True)


def validate_asset_data(asset_data: Dict[str, Any]) -> bool:
    """验证资产数据格式是否正确。

    Args:
        asset_data: 资产数据字典

    Returns:
        bool: 数据格式是否有效
    """
    required_categories = ["流动资产", "投资资产", "固定资产", "负债"]
    for category in required_categories:
        if category not in asset_data:
            return False
        if not isinstance(asset_data[category], dict):
            return False
    return True
