"""Support (生体, 生用) next to the parties (体党, 用党) of Plum Blossom charts.

体用总诀 counts only a trigram of the same phase in a party: "如卦体是金，而互变皆金，则是体之党多". The worked examples
of the book, which read support separately, are in test_plum_blossom_examples.py.
"""

import json
from itertools import product

import pytest

from ichingpy import (
    LineStatus,
    PartySide,
    PhaseRelation,
    PlumBlossomCaster,
    PlumBlossomChart,
    PlumBlossomDivinationEngine,
    PlumBlossomRules,
    SupportSide,
    ThreeNumberLine,
    TrigramRole,
)

THIRD = PlumBlossomRules(three_number_line=ThreeNumberLine.THIRD)
# 先天 numbers of the trigrams
QIAN, DUI, LI, ZHEN, XUN, KAN, GEN, KUN = range(1, 9)
BODY_NUCLEAR, USE_NUCLEAR, TRANSFORMED_USE = (
    TrigramRole.BODY_NUCLEAR,
    TrigramRole.USE_NUCLEAR,
    TrigramRole.TRANSFORMED_USE,
)


def chart_of(upper: int, lower: int, moving: int) -> PlumBlossomChart:
    # With the third number alone, the numbers give the trigrams and the moving line directly.
    cast = PlumBlossomCaster(THIRD).from_numbers(upper, lower, moving)
    return PlumBlossomDivinationEngine().interpret(cast)


def names(chart: PlumBlossomChart) -> tuple[str, str, str, str, str]:
    return (
        chart.body.name,
        chart.use.name,
        chart.body_nuclear.name,
        chart.use_nuclear.name,
        chart.transformed_use.name,
    )


def test_support_of_both() -> None:
    # 离 over 离, the first line moving: body and use are both fire, and the use nuclear 巽木 generates both.
    chart = chart_of(LI, LI, 1)
    assert names(chart) == ("离", "离", "兑", "巽", "艮")
    assert [m.side for m in chart.support.members] == [SupportSide.NEITHER, SupportSide.BOTH, SupportSide.NEITHER]
    assert chart.support.body_support == chart.support.use_support == (USE_NUCLEAR,)


def test_support_to_dict() -> None:
    chart = chart_of(GEN, DUI, 5)
    result = chart.to_dict()
    assert json.loads(json.dumps(result, ensure_ascii=False)) == result
    support = result["support"]
    assert [m["side"]["label"] for m in support["members"]] == ["不生体用", "生体", "不生体用"]
    assert [m["trigram"] for m in support["members"]] == ["震", "坤", "巽"]
    assert [r["label"] for r in support["body_support"]] == ["用互"]
    assert support["use_support"] == []


@pytest.mark.parametrize(("upper", "lower", "moving"), list(product(range(1, 9), range(1, 9), range(1, 7))))
def test_every_chart(upper: int, lower: int, moving: int) -> None:
    chart = chart_of(upper, lower, moving)
    support = chart.support
    trigrams = [chart.body_nuclear, chart.use_nuclear, chart.transformed_use]
    assert [m.role for m in support.members] == [BODY_NUCLEAR, USE_NUCLEAR, TRANSFORMED_USE]
    for member, party, trigram in zip(support.members, chart.parties.members, trigrams, strict=True):
        assert (member.trigram, member.phase) == (trigram.name, trigram.phase)
        with_body = trigram.phase.generates is chart.body.phase
        with_use = trigram.phase.generates is chart.use.phase
        expected = {
            (True, True): SupportSide.BOTH,
            (True, False): SupportSide.BODY,
            (False, True): SupportSide.USE,
            (False, False): SupportSide.NEITHER,
        }[(with_body, with_use)]
        assert member.side is expected
        # A trigram generates the body exactly when it relates to the body as 生体.
        assert with_body == (party.body_relation is PhaseRelation.GENERATES)
        # Support never changes the parties, which only count the same phase.
        assert (party.side in (PartySide.BODY, PartySide.BOTH)) == (trigram.phase is chart.body.phase)
    assert support.body_support == tuple(
        m.role for m in support.members if m.side in (SupportSide.BODY, SupportSide.BOTH)
    )
    assert support.use_support == tuple(
        m.role for m in support.members if m.side in (SupportSide.USE, SupportSide.BOTH)
    )
    if chart.body.phase is chart.use.phase:
        assert support.body_support == support.use_support


def test_labels() -> None:
    assert [side.label for side in SupportSide] == ["生体", "生用", "兼生体用", "不生体用"]


def test_chart_from_statuses() -> None:
    # 革 with the first line moving, built from its lines.
    y, n = LineStatus.STATIC_YANG, LineStatus.STATIC_YIN
    chart = PlumBlossomChart((LineStatus.CHANGING_YANG, n, y, y, y, n))
    assert chart.support.use_support == (USE_NUCLEAR,)
