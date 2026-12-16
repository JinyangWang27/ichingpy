import json
from datetime import datetime
from itertools import product

import pytest

import ichingpy as icp


def test_sexagenary_cycle_to_dict():
    assert icp.SexagenaryCycle.from_int(60).to_dict() == {
        "name": "GuiHai",
        "value": 60,
        "label": "癸亥",
        "stem": {"name": "Gui", "value": 10, "label": "癸"},
        "branch": {"name": "Hai", "value": 12, "label": "亥"},
    }


def test_four_pillars_to_dict():
    pillars = icp.FourPillars.from_datetime(datetime(2026, 12, 16, 23, 30)).to_dict()
    assert {key: pillar["label"] for key, pillar in pillars.items()} == {
        "year": "丙午",
        "month": "庚子",
        "day": "乙丑",
        "hour": "丙子",
    }


def test_hexagram_to_dict():
    # 蒙 -> 未济
    assert icp.Hexagram.from_binary([2, 1, 2, 0, 2, 1]).to_dict() == {
        "lines": [
            {"name": "STATIC_YIN", "value": 2, "label": "少阴"},
            {"name": "STATIC_YANG", "value": 1, "label": "少阳"},
            {"name": "STATIC_YIN", "value": 2, "label": "少阴"},
            {"name": "CHANGING_YIN", "value": 0, "label": "老阴"},
            {"name": "STATIC_YIN", "value": 2, "label": "少阴"},
            {"name": "STATIC_YANG", "value": 1, "label": "少阳"},
        ],
        "inner": {"name": "WATER", "value": 6, "label": "坎"},
        "outer": {"name": "MOUNTAIN", "value": 7, "label": "艮"},
        "transformed": {
            "lines": [
                {"name": "STATIC_YIN", "value": 2, "label": "少阴"},
                {"name": "STATIC_YANG", "value": 1, "label": "少阳"},
                {"name": "STATIC_YIN", "value": 2, "label": "少阴"},
                {"name": "STATIC_YANG", "value": 1, "label": "少阳"},
                {"name": "STATIC_YIN", "value": 2, "label": "少阴"},
                {"name": "STATIC_YANG", "value": 1, "label": "少阳"},
            ],
            "inner": {"name": "WATER", "value": 6, "label": "坎"},
            "outer": {"name": "FIRE", "value": 3, "label": "离"},
        },
    }


def test_hexagram_to_dict_without_changing_lines():
    assert icp.Hexagram.from_binary([1, 1, 1, 1, 1, 1]).to_dict()["transformed"] is None


@pytest.mark.parametrize("values", list(product([1, 2], repeat=3)))
def test_trigram_to_dict_has_the_label_of_the_trigram(values: tuple[int, int, int]):
    trigram = icp.Trigram.from_binary(list(values))
    assert trigram.to_dict()["label"] == trigram.name
    assert trigram.to_dict()["value"] == trigram.pre_trigram_number


def test_to_dict_is_json_and_ignores_the_display_language():
    pillars = icp.FourPillars.from_datetime(datetime(2026, 12, 16, 12))
    hexagram = icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1])
    chinese = [pillars.to_dict(), hexagram.to_dict()]
    assert json.loads(json.dumps(chinese)) == chinese
    icp.set_language("en")
    try:
        assert [pillars.to_dict(), hexagram.to_dict()] == chinese
    finally:
        icp.set_language("zh")
