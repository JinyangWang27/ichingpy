import json
from dataclasses import FrozenInstanceError

import pytest

import ichingpy as icp


def read(lines: list[int]) -> icp.IChingReading:
    return icp.IChingDivinationEngine().interpret(icp.Hexagram.from_binary(lines))


@pytest.mark.parametrize(
    "lines, sources",
    [
        ([1, 1, 1, 1, 1, 1], [("乾", None, True)]),
        ([1, 3, 1, 1, 1, 1], [("乾", "九二", True)]),
        ([3, 3, 1, 1, 1, 1], [("乾", "初九", False), ("乾", "九二", True)]),
        ([3, 3, 3, 1, 1, 1], [("乾", None, True), ("否", None, True)]),
        ([3, 3, 3, 3, 1, 1], [("观", "上九", False), ("观", "九五", True)]),
        ([3, 3, 3, 3, 3, 1], [("剥", "上九", True)]),
        ([3, 3, 3, 3, 3, 3], [("乾", "用九", True)]),
        ([0, 0, 0, 0, 0, 0], [("坤", "用六", True)]),
        ([0, 0, 0, 3, 3, 3], [("泰", None, True)]),
    ],
)
def test_judgement_has_its_sources(lines: list[int], sources: list[tuple[str, str | None, bool]]):
    assert [(text.hexagram, text.line, text.is_main) for text in read(lines).judgement] == sources


def test_reading():
    reading = read([3, 1, 1, 1, 1, 1])
    assert (reading.name, reading.lines[0].name) == ("乾", "初九")
    assert reading.transformed is not None
    assert reading.transformed.name == "姤"
    assert reading.transformed.transformed is None
    assert read([1, 1, 1, 1, 1, 1]).transformed is None


def test_reading_is_read_only():
    with pytest.raises(FrozenInstanceError):
        read([1, 1, 1, 1, 1, 1]).name = "坤"  # type: ignore[misc]


@pytest.mark.parametrize("lines", [[1, 1, 1, 1, 1, 1], [3, 1, 2, 0, 1, 1]])
def test_render_matches_the_hexagram(lines: list[int]):
    assert read(lines).render() == str(icp.Hexagram.from_binary(lines)).rstrip("\n")


def test_reading_to_dict():
    result = read([3, 1, 1, 1, 1, 1]).to_dict()
    assert json.loads(json.dumps(result)) == result
    assert result["judgement"] == [{"hexagram": "乾", "line": "初九", "text": "潜龙勿用。", "is_main": True}]
    assert result["lines"][0] == {
        "status": {"name": "CHANGING_YANG", "value": 3, "label": "老阳"},
        "name": "初九",
        "text": "潜龙勿用。",
        "image": "潜龙勿用，阳在下也。",
    }
    assert result["transformed"]["name"] == "姤"


def test_results_use_the_current_status_of_the_lines():
    hexagram = icp.Hexagram.from_binary([1, 1, 1, 1, 1, 1])
    hexagram.lines[0].status = icp.LineStatus.CHANGING_YANG
    reading = icp.IChingDivinationEngine().interpret(hexagram)
    chart = icp.SixLinesDivinationEngine().interpret(hexagram)
    assert reading.transformed is not None
    assert reading.transformed.name == "姤"
    assert chart.transformed is not None
    assert chart.transformed.lines[0].status is icp.LineStatus.STATIC_YIN
    assert hexagram.to_dict()["transformed"]["inner"]["label"] == "巽"
