import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

# Patch CHANNELS_PATH before importing inventory so it picks up the fixture
_FIXTURE = {
    "last_updated": "2026-01-01",
    "channels": [
        {
            "product": "演示产品A",
            "region": "默认区域",
            "method": "直付",
            "supplier": "供应商A",
            "cost_usd": 10,
            "cost_cny_approx": 80,
            "lead_time_hours": 1,
            "reliability": "high",
            "backup": None,
        },
        {
            "product": "演示产品A",
            "region": "默认区域",
            "method": "代购",
            "supplier": "供应商B",
            "cost_usd": 12,
            "cost_cny_approx": 90,
            "lead_time_hours": 2,
            "reliability": "medium",
            "backup": "供应商A",
        },
        {
            "product": "演示产品B",
            "region": "区域B",
            "method": "直付",
            "supplier": "供应商C",
            "cost_usd": 15,
            "cost_cny_approx": 110,
            "lead_time_hours": 0.5,
            "reliability": "high",
            "backup": None,
        },
    ],
}

# Write fixture to a temp file and set env var before importing
_fd, _fixture_path = tempfile.mkstemp(suffix=".json")
os.close(_fd)
with open(_fixture_path, "w", encoding="utf-8") as _f:
    json.dump(_FIXTURE, _f, ensure_ascii=False)
os.environ["OPS_CHANNELS_PATH"] = _fixture_path

from core.supply.inventory import calculate_margin, get_best_channel


def test_get_best_channel_picks_highest_reliability():
    """高可靠性渠道优先"""
    best = get_best_channel("演示产品A")
    assert best is not None
    assert best["supplier"] == "供应商A"
    assert best["reliability"] == "high"
    assert best["cost_cny_approx"] == 80


def test_get_best_channel_with_region_filter():
    """按区域筛选渠道"""
    best = get_best_channel("演示产品B", region="区域B")
    assert best is not None
    assert best["supplier"] == "供应商C"


def test_get_best_channel_returns_none_for_unknown():
    """未知产品返回 None"""
    assert get_best_channel("不存在的产品") is None


def test_calculate_margin():
    """利润计算"""
    result = calculate_margin("演示产品A", 100)
    assert result is not None
    assert result["cost"] == 80
    assert result["sell_price"] == 100
    assert result["margin"] == 20
    assert result["margin_rate"] == 20.0
    assert result["method"] == "直付"
    assert result["supplier"] == "供应商A"


def test_calculate_margin_unknown_product():
    """未知产品利润计算返回 None"""
    assert calculate_margin("不存在的产品", 100) is None


# Cleanup fixture
def teardown_module():
    if os.path.exists(_fixture_path):
        os.unlink(_fixture_path)
    os.environ.pop("OPS_CHANNELS_PATH", None)
