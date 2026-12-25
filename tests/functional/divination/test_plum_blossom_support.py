"""Support (生体, 生用) and parties (体党, 用党) in the worked examples of 《梅花易数》.

The passages are quoted from an online copy of the book. 体用总诀 counts only a trigram of the same phase in a party:
"如卦体是金，而互变皆金，则是体之党多。如用卦是金，而互变皆金，则是用之党多". The examples below speak of a trigram that
generates the body or the use separately, as 生体 or as strengthening the 卦气 of a side.
"""

import json
from itertools import product

import pytest

from ichingpy import (
    EarthlyBranch,
    LineStatus,
    PartyBalance,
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


def test_plum_viewing() -> None:
    """观梅占: 革 with the first line moving, 变咸, "互见乾巽".

    "右兑金为体，离火克之。互中巽木，复生离火，则克体之卦气盛" and "幸变为艮土，兑金得生". The use nuclear 巽木 is
    not of the use's phase, so it is no member of the use's party, but it generates the use. The transformed use 艮土
    generates the body. The body nuclear 乾金 has the body's phase, so it is in the body's party.
    """
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    chart = PlumBlossomDivinationEngine().interpret(cast)
    assert names(chart) == ("兑", "离", "乾", "巽", "艮")
    support = chart.support
    assert [m.side for m in support.members] == [SupportSide.NEITHER, SupportSide.USE, SupportSide.BODY]
    assert support.body_support == (TRANSFORMED_USE,)
    assert support.use_support == (USE_NUCLEAR,)
    parties = chart.parties
    assert parties.body_party == (BODY_NUCLEAR,)
    assert parties.use_party == ()


def test_west_grove_temple() -> None:
    """西林寺牌额占: "若添「林」字两勾，则十画，除八得二为兑卦，合上艮，是为山泽损",
    "第五爻变，动为中孚卦，互卦见坤、震，损者益之，用互俱生体，为吉卦".

    The use 艮土 and the use nuclear 坤土 both generate the body 兑金. 坤 also has the use's phase, so it is in the
    use's party: a trigram can be both a party member and support, and the book reads its support.
    """
    chart = chart_of(GEN, DUI, 5)
    assert names(chart) == ("兑", "艮", "震", "坤", "巽")
    assert chart.use_relation.label == "生体"
    support = chart.support
    assert [m.side for m in support.members] == [SupportSide.NEITHER, SupportSide.BODY, SupportSide.NEITHER]
    assert support.body_support == (USE_NUCLEAR,)
    assert support.use_support == ()
    parties = chart.parties
    assert parties.use_party == (USE_NUCLEAR,)
    assert parties.balance is PartyBalance.USE


def test_youth_with_joy() -> None:
    """少年有喜色占: "得山火贲", "卦则贲之家人，互见震、坎，离为体，互变俱生之".

    The use nuclear 震木 and the transformed use 巽木 generate the body 离火, while the body nuclear 坎水 overcomes it.
    No nuclear or transformed trigram has the phase of the body or of the use, so both parties are empty: the book
    reads support here, not parties.
    """
    chart = chart_of(GEN, LI, 5)
    assert names(chart) == ("离", "艮", "坎", "震", "巽")
    support = chart.support
    assert [m.side for m in support.members] == [SupportSide.NEITHER, SupportSide.BODY, SupportSide.BODY]
    assert support.body_support == (USE_NUCLEAR, TRANSFORMED_USE)
    assert chart.body_nuclear_relation.label == "克体"
    assert chart.parties.balance is PartyBalance.NONE


def test_peony() -> None:
    """牡丹占: "得天风姤", "得五爻动", "变鼎卦", "互见重乾";
    "巽木为体，乾金克之，互卦又见重乾，克体之卦多矣，卦中无生意".

    Both nuclear trigrams are 乾, the use's phase, so they are in the use's party. Nothing generates the body.
    """
    chart = chart_of(QIAN, XUN, 5)
    assert names(chart) == ("巽", "乾", "乾", "乾", "离")
    assert chart.parties.use_party == (BODY_NUCLEAR, USE_NUCLEAR)
    assert chart.parties.balance is PartyBalance.USE
    assert chart.support.body_support == ()
    assert chart.support.use_support == ()


def test_old_man_with_worry() -> None:
    """老人有忧色占: "是天风姤", "是为天风姤之九四", "巽木为体，乾金克之，互卦又见重乾，俱是克体，并无生气".

    The transformed use 巽 has the body's phase and joins the body's party, but nothing generates the body.
    """
    chart = chart_of(QIAN, XUN, 4)
    assert names(chart) == ("巽", "乾", "乾", "乾", "巽")
    assert [m.side for m in chart.parties.members] == [PartySide.USE, PartySide.USE, PartySide.BODY]
    assert chart.support.body_support == ()
    assert all(m.side is SupportSide.NEITHER for m in chart.support.members)


def test_ox_lowing() -> None:
    """牛哀鸣占: "得地水师之三爻", "师变升", "互坤、震"; "乃坤为体，互变俱克之，并无生气".

    The body nuclear 坤 has the body's phase. 震木 and 巽木 overcome the body, and nothing generates it.
    """
    chart = chart_of(KUN, KAN, 3)
    assert names(chart) == ("坤", "坎", "坤", "震", "巽")
    assert chart.parties.body_party == (BODY_NUCLEAR,)
    assert chart.support.body_support == ()
    assert chart.support.use_support == ()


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
