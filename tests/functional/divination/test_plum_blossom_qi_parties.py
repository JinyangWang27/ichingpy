import json
from datetime import datetime
from itertools import product

import pytest

from ichingpy import (
    DecliningSeason,
    EarthlyBranch,
    FivePhase,
    LeapMonth,
    MonthBasis,
    PartyBalance,
    PartyRelation,
    PartySide,
    PhaseRelation,
    PlumBlossomCaster,
    PlumBlossomChart,
    PlumBlossomDivinationEngine,
    PlumBlossomRules,
    SeasonalStrength,
    SeasonalVigor,
    ThreeNumberLine,
    TrigramRole,
)
from ichingpy.divination.plum_blossom_chart import season_month

THIRD = PlumBlossomRules(three_number_line=ThreeNumberLine.THIRD)
GENEROUS = PlumBlossomRules(party_relation=PartyRelation.SAME_OR_GENERATING)
RESTING = PlumBlossomRules(declining_season=DecliningSeason.GENERATES_SEASON)
SINGLE_MOVING = list(product(range(1, 9), range(1, 9), range(1, 7)))
# 先天 numbers of the trigrams
QIAN, DUI, LI, ZHEN, XUN, KAN, GEN, KUN = range(1, 9)


def chart_of(
    upper: int, lower: int, moving: int, rules: PlumBlossomRules | None = None, month: EarthlyBranch | None = None
) -> PlumBlossomChart:
    # With the third number alone, the numbers give the trigrams and the moving line directly.
    cast = PlumBlossomCaster(THIRD).from_numbers(upper, lower, moving)
    return PlumBlossomDivinationEngine(rules).interpret(cast, month=month)


def plum_viewing(rules: PlumBlossomRules | None = None) -> PlumBlossomChart:
    # 观梅占 in 《梅花易数》卷一: 辰年十二月十七日申时, 革 with the first line moving.
    cast = PlumBlossomCaster(rules).from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    return PlumBlossomDivinationEngine(rules).interpret(cast)


def test_plum_viewing_seasonal_qi() -> None:
    chart = plum_viewing()
    # 十二月 is 丑, an earth month (四季之月).
    assert chart.month is EarthlyBranch.Chou
    qi = chart.seasonal_qi
    assert qi is not None
    expected = [
        (TrigramRole.BODY, "兑", FivePhase.METAL, SeasonalStrength.STRONG, SeasonalVigor.NEITHER),
        (TrigramRole.USE, "离", FivePhase.FIRE, SeasonalStrength.RESTING, SeasonalVigor.NEITHER),
        (TrigramRole.BODY_NUCLEAR, "乾", FivePhase.METAL, SeasonalStrength.STRONG, SeasonalVigor.NEITHER),
        (TrigramRole.USE_NUCLEAR, "巽", FivePhase.WOOD, SeasonalStrength.IMPRISONED, SeasonalVigor.NEITHER),
        (TrigramRole.TRANSFORMED_USE, "艮", FivePhase.EARTH, SeasonalStrength.PROSPEROUS, SeasonalVigor.FLOURISHING),
    ]
    assert [(q.role, q.trigram, q.phase, q.strength, q.vigor) for q in qi] == expected
    assert [q.vigor.label for q in qi] == ["不盛不衰", "不盛不衰", "不盛不衰", "不盛不衰", "盛"]

    # By 八卦旺衰, 离 declines in the earth months ("离旺于夏，衰于四季").
    resting = plum_viewing(RESTING).seasonal_qi
    assert resting is not None
    assert [q.vigor for q in resting] == [
        SeasonalVigor.NEITHER,
        SeasonalVigor.DECLINING,
        SeasonalVigor.NEITHER,
        SeasonalVigor.NEITHER,
        SeasonalVigor.FLOURISHING,
    ]


def test_plum_viewing_parties() -> None:
    # 体互 乾金 has the body's phase: "如卦体是金，而互变皆金，则是体之党多".
    parties = plum_viewing().parties
    assert [(m.role, m.trigram, m.side) for m in parties.members] == [
        (TrigramRole.BODY_NUCLEAR, "乾", PartySide.BODY),
        (TrigramRole.USE_NUCLEAR, "巽", PartySide.NEITHER),
        (TrigramRole.TRANSFORMED_USE, "艮", PartySide.NEITHER),
    ]
    assert parties.body_party == (TrigramRole.BODY_NUCLEAR,)
    assert parties.use_party == ()
    assert parties.balance is PartyBalance.BODY
    use_nuclear = parties.members[1]
    assert use_nuclear.body_relation is PhaseRelation.OVERCOME_BY  # 金克木
    assert use_nuclear.use_relation is PhaseRelation.GENERATES  # 木生火

    # The book reads 巽木 as strengthening the use ("互中巽木，复生离火，则克体之卦气盛") and 艮土 as helping the body
    # ("变为艮土，兑金得生"): with generation counted, they join the use's and the body's parties.
    generous = plum_viewing(GENEROUS).parties
    assert [m.side for m in generous.members] == [PartySide.BODY, PartySide.USE, PartySide.BODY]
    assert generous.body_party == (TrigramRole.BODY_NUCLEAR, TrigramRole.TRANSFORMED_USE)
    assert generous.use_party == (TrigramRole.USE_NUCLEAR,)
    assert generous.balance is PartyBalance.BODY
    assert [m.side.label for m in generous.members] == ["体党", "用党", "体党"]


def test_plum_viewing_to_dict() -> None:
    result = plum_viewing().to_dict()
    assert json.loads(json.dumps(result, ensure_ascii=False)) == result
    assert result["month"] == EarthlyBranch.Chou.to_dict()
    assert [q["vigor"]["label"] for q in result["seasonal_qi"]] == ["不盛不衰"] * 4 + ["盛"]
    assert result["parties"]["balance"]["label"] == "体党多"
    assert [m["side"]["label"] for m in result["parties"]["members"]] == ["体党", "非党", "非党"]
    assert [r["label"] for r in result["parties"]["body_party"]] == ["体互"]
    assert result["parties"]["use_party"] == []


@pytest.mark.parametrize(
    ("season", "months", "flourishing", "overcome", "resting"),
    [
        # 体用总诀: "盛者，如春震巽、秋乾兑、夏离、冬坎，四季之月坤艮是也。
        # 衰者，春坤艮、秋震巽、夏乾兑、冬离、四季之月坎是也"
        # 八卦旺衰: 乾兑衰于冬, 震巽衰于夏, 坤艮衰于秋, 离衰于四季, 坎衰于春.
        ("春", ["Yin", "Mao"], {ZHEN, XUN}, {KUN, GEN}, {KAN}),
        ("夏", ["Si", "Wu"], {LI}, {QIAN, DUI}, {ZHEN, XUN}),
        ("秋", ["Shen", "You"], {QIAN, DUI}, {ZHEN, XUN}, {KUN, GEN}),
        ("冬", ["Hai", "Zi"], {KAN}, {LI}, {QIAN, DUI}),
        ("四季", ["Chen", "Wei", "Xu", "Chou"], {KUN, GEN}, {KAN}, {LI}),
    ],
)
def test_vigor_by_season(
    season: str, months: list[str], flourishing: set[int], overcome: set[int], resting: set[int]
) -> None:
    for month_name, rules in product(months, (PlumBlossomRules(), RESTING)):
        declining = overcome if rules.declining_season is DecliningSeason.OVERCOME_BY_SEASON else resting
        for body in range(1, 9):
            # The upper trigram is the body when the first line moves.
            qi = chart_of(body, QIAN, 1, rules, EarthlyBranch[month_name]).seasonal_qi
            assert qi is not None
            vigor = qi[0].vigor
            if body in flourishing:
                assert vigor is SeasonalVigor.FLOURISHING, (season, body)
            elif body in declining:
                assert vigor is SeasonalVigor.DECLINING, (season, body)
            else:
                assert vigor is SeasonalVigor.NEITHER, (season, body)


def test_month_basis() -> None:
    # 6 February 2024 is 甲辰年 by 立春 (4 February) but still 癸卯年十二月 by the lunar calendar (春节 is 10 February).
    moment = datetime(2024, 2, 6, 12, 0)
    lunar = PlumBlossomRules()
    solar = PlumBlossomRules(month_basis=MonthBasis.SOLAR_TERM)
    assert PlumBlossomDivinationEngine(lunar).interpret(PlumBlossomCaster(lunar).from_datetime(moment)).month is (
        EarthlyBranch.Chou
    )
    assert PlumBlossomDivinationEngine(solar).interpret(PlumBlossomCaster(solar).from_datetime(moment)).month is (
        EarthlyBranch.Yin
    )
    assert [label.label for label in MonthBasis] == ["农历月", "节气月"]


@pytest.mark.parametrize(
    ("month", "branch"), [(1, "Yin"), (2, "Mao"), (6, "Wei"), (10, "Hai"), (11, "Zi"), (12, "Chou")]
)
def test_lunar_month_branch(month: int, branch: str) -> None:
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Zi, month, 1, EarthlyBranch.Zi)
    assert season_month(cast, PlumBlossomRules()) is EarthlyBranch[branch]


def test_leap_month_counts_by_rule() -> None:
    same = PlumBlossomRules()
    following = PlumBlossomRules(leap_month=LeapMonth.NEXT_NUMBER)
    for rules, branch in ((same, EarthlyBranch.Chou), (following, EarthlyBranch.Yin)):
        cast = PlumBlossomCaster(rules).from_lunar(EarthlyBranch.Zi, 12, 1, EarthlyBranch.Zi, is_leap_month=True)
        assert PlumBlossomDivinationEngine(rules).interpret(cast).month is branch


def test_no_month() -> None:
    solar = PlumBlossomRules(month_basis=MonthBasis.SOLAR_TERM)
    # A cast from a lunar date has no moment, so it has no 节气 month.
    cast = PlumBlossomCaster(solar).from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    assert season_month(cast, solar) is None
    chart = PlumBlossomDivinationEngine(solar).interpret(cast)
    assert chart.month is None
    assert chart.seasonal_qi is None
    assert chart.to_dict()["month"] is None
    assert chart.to_dict()["seasonal_qi"] is None
    # The parties need no month.
    assert chart.parties.balance is PartyBalance.BODY

    # A number cast and a hexagram have no month unless one is given.
    assert chart_of(DUI, LI, 1).month is None
    assert season_month(None, PlumBlossomRules()) is None
    hexagram = plum_viewing().original
    assert PlumBlossomDivinationEngine().interpret(hexagram).month is None
    given = PlumBlossomDivinationEngine().interpret(hexagram, month=EarthlyBranch.Wu)
    assert given.month is EarthlyBranch.Wu
    assert given.seasonal_qi is not None
    assert given.seasonal_qi[1].vigor is SeasonalVigor.FLOURISHING  # 离 in summer


def test_given_month_overrides_cast() -> None:
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    chart = PlumBlossomDivinationEngine().interpret(cast, month=EarthlyBranch.You)
    assert chart.month is EarthlyBranch.You
    assert chart.seasonal_qi is not None
    assert chart.seasonal_qi[0].vigor is SeasonalVigor.FLOURISHING  # 兑 in autumn


@pytest.mark.parametrize(
    ("numbers", "rules", "sides", "balance"),
    [
        # 乾 over 离, the fourth line moving: the use 乾 has 乾 in its nuclear trigram.
        ((QIAN, LI, 4), None, [PartySide.NEITHER, PartySide.USE, PartySide.NEITHER], PartyBalance.USE),
        # One member on each side: the book gives no rule.
        ((QIAN, LI, 5), None, [PartySide.NEITHER, PartySide.USE, PartySide.BODY], PartyBalance.EVEN),
        ((QIAN, ZHEN, 3), GENEROUS, [PartySide.USE, PartySide.BODY, PartySide.NEITHER], PartyBalance.EVEN),
        # 乾金 over 坎水: 兑金 has the body's phase and generates the use, so it counts for both.
        ((QIAN, KAN, 1), GENEROUS, [PartySide.NEITHER, PartySide.NEITHER, PartySide.BOTH], PartyBalance.EVEN),
        ((QIAN, KAN, 1), None, [PartySide.NEITHER, PartySide.NEITHER, PartySide.BODY], PartyBalance.BODY),
        ((QIAN, KAN, 3), GENEROUS, [PartySide.NEITHER, PartySide.NEITHER, PartySide.NEITHER], PartyBalance.NONE),
        ((QIAN, GEN, 3), GENEROUS, [PartySide.BODY, PartySide.NEITHER, PartySide.BOTH], PartyBalance.BODY),
        ((QIAN, KUN, 6), GENEROUS, [PartySide.BOTH, PartySide.NEITHER, PartySide.USE], PartyBalance.USE),
    ],
)
def test_parties(
    numbers: tuple[int, int, int], rules: PlumBlossomRules | None, sides: list[PartySide], balance: PartyBalance
) -> None:
    parties = chart_of(*numbers, rules=rules).parties
    assert [m.side for m in parties.members] == sides
    assert parties.balance is balance


def test_same_phase_body_and_use() -> None:
    # 乾 over 兑: body and use are both metal, so the parties are always even or empty.
    for upper, lower, moving in SINGLE_MOVING:
        for rules in (None, GENEROUS):
            chart = chart_of(upper, lower, moving, rules)
            if chart.body.phase is chart.use.phase:
                parties = chart.parties
                assert parties.body_party == parties.use_party
                assert parties.balance in (PartyBalance.EVEN, PartyBalance.NONE)
                assert all(m.side in (PartySide.BOTH, PartySide.NEITHER) for m in parties.members)


@pytest.mark.parametrize(("upper", "lower", "moving"), SINGLE_MOVING)
def test_every_chart(upper: int, lower: int, moving: int) -> None:
    month = EarthlyBranch((upper + lower + moving) % 12 + 1)
    for rules in (PlumBlossomRules(), GENEROUS, RESTING):
        chart = chart_of(upper, lower, moving, rules, month)
        qi = chart.seasonal_qi
        assert qi is not None
        trigrams = [chart.body, chart.use, chart.body_nuclear, chart.use_nuclear, chart.transformed_use]
        assert [q.role for q in qi] == list(TrigramRole)
        for q, trigram in zip(qi, trigrams, strict=True):
            assert (q.trigram, q.phase) == (trigram.name, trigram.phase)
            assert q.strength is trigram.phase.seasonal_strength(month.phase)
            assert (q.vigor is SeasonalVigor.FLOURISHING) == (q.strength is SeasonalStrength.PROSPEROUS)

        parties = chart.parties
        assert [m.role for m in parties.members] == list(TrigramRole)[2:]
        for member, trigram in zip(parties.members, trigrams[2:], strict=True):
            assert member.phase is trigram.phase
            assert member.body_relation is trigram.phase.relation_to(chart.body.phase)
            assert member.use_relation is trigram.phase.relation_to(chart.use.phase)
            allied = {PhaseRelation.SAME} | (
                {PhaseRelation.GENERATES} if rules.party_relation is PartyRelation.SAME_OR_GENERATING else set()
            )
            with_body, with_use = member.body_relation in allied, member.use_relation in allied
            expected = {
                (True, True): PartySide.BOTH,
                (True, False): PartySide.BODY,
                (False, True): PartySide.USE,
                (False, False): PartySide.NEITHER,
            }[(with_body, with_use)]
            assert member.side is expected
        body, use = len(parties.body_party), len(parties.use_party)
        if body > use:
            assert parties.balance is PartyBalance.BODY
        elif use > body:
            assert parties.balance is PartyBalance.USE
        else:
            assert parties.balance is (PartyBalance.EVEN if body else PartyBalance.NONE)
        assert json.loads(json.dumps(chart.to_dict(), ensure_ascii=False)) == chart.to_dict()


def test_labels() -> None:
    assert [role.label for role in TrigramRole] == ["体卦", "用卦", "体互", "用互", "变卦"]
    assert [vigor.label for vigor in SeasonalVigor] == ["盛", "衰", "不盛不衰"]
    assert [side.label for side in PartySide] == ["体党", "用党", "两党", "非党"]
    assert [balance.label for balance in PartyBalance] == ["体党多", "用党多", "党数相当", "无党"]
    assert [d.label for d in DecliningSeason] == ["受克为衰", "泄气为衰"]
    assert [p.label for p in PartyRelation] == ["比和为党", "比和生扶为党"]
    rules = PlumBlossomRules()
    assert rules.month_basis is MonthBasis.LUNAR_MONTH
    assert rules.declining_season is DecliningSeason.OVERCOME_BY_SEASON
    assert rules.party_relation is PartyRelation.SAME_PHASE
