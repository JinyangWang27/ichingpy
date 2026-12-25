"""冲中逢合, 合处逢冲 (爻之冲合) and 乱动, against an independent reading of the text and the book's examples."""

import pytest
from test_six_lines_changes import COMBINES, changes_between
from test_six_lines_chart import (
    BRANCHES,
    CHANGES,
    CLASHES,
    HEXAGRAMS,
    create_hexagram,
    day_pillar,
    flip,
    month_pillar,
    stems_and_branches,
)

import ichingpy as icp
from ichingpy.divination.six_lines_chart import SixLinesChart
from ichingpy.divination.six_lines_rules import SixLinesRules

# How far each source is from the line: its own change, another changing line, then the day and the month
DISTANCE = {"变爻": 0, "动爻": 1, "日辰": 2, "月建": 2}


def sources(
    branch: str,
    i: int,
    branches: str,
    changed: str,
    changing: tuple[int, ...],
    day: str,
    month: str,
    table: dict[str, str],
) -> list[str]:
    """The sources of a relation (冲 with CLASHES, 合 with COMBINES) of the line at position i, nearest first."""
    found = []
    if i in changing and table[branch] == changed[i - 1]:
        found.append("变爻")
    if any(j != i and table[branches[j - 1]] == branch for j in changing):
        found.append("动爻")
    if day and table[day] == branch:
        found.append("日辰")
    if month and table[month] == branch:
        found.append("月建")
    return found


def expected(clashes: list[str], combinations: list[str]) -> str | None:
    """六冲章 恒之豫: the clash is nearer (化冲), then 逢合 (童试章 names 冲中逢合 without the clash's source).
    千金赋: the combination is nearer (爻相合), then 日月动爻冲克. The same distance has no name."""
    if not (clashes and combinations):
        return None
    clash, combination = DISTANCE[clashes[0]], DISTANCE[combinations[0]]
    return "冲中逢合" if clash < combination else "合处逢冲" if combination < clash else "冲合并见"


def check(chart: SixLinesChart, names: str, changing: tuple[int, ...], day: str = "", month: str = "") -> None:
    branches = "".join(b[1] for b in stems_and_branches(names))
    changed = "".join(b[1] for b in stems_and_branches(flip(names, changing)))
    for i, line in enumerate(chart.lines, start=1):
        b = branches[i - 1]
        partners = tuple(j for j in changing if j != i and CLASHES[branches[j - 1]] == b)
        assert line.clashed_by == partners, (names, changing, i)
        clashes = sources(b, i, branches, changed, changing, day, month, CLASHES)
        combinations = sources(b, i, branches, changed, changing, day, month, COMBINES)
        found = line.clash_combination
        kind = expected(clashes, combinations)
        assert (found.kind.label if found else None) == kind, (names, changing, day, month, i)
        if found is not None:
            assert [s.label for s in found.clashes] == clashes and [s.label for s in found.combinations] == combinations
    inner, outer = any(i <= 3 for i in changing), any(i > 3 for i in changing)
    assert chart.inner_outer_moving == (inner and outer)
    assert chart.chaotic_moving == (inner and outer and len(changing) >= 4)
    if chart.transformed is not None:
        transformed = chart.transformed
        assert transformed.inner_outer_moving is None and transformed.chaotic_moving is None
        assert all(line.clash_combination is None and line.clashed_by == () for line in transformed.lines)


@pytest.mark.parametrize("index, hexagram", list(enumerate(HEXAGRAMS)))
def test_clash_and_combination_of_every_change(index: int, hexagram: tuple[str, str, int]) -> None:
    _, names, _ = hexagram
    engine = icp.SixLinesDivinationEngine()
    # Every change without pillars, and with a day and a month that differ from one hexagram to the next
    day_label = repr(icp.SexagenaryCycle.from_int(index + 1))
    month = BRANCHES[(index * 5) % 12]
    for changing in ((), *CHANGES):
        hexagram_ = create_hexagram(names, changing)
        check(engine.interpret(hexagram_), names, changing)
        chart = engine.interpret(hexagram_, day_pillar=day_pillar(day_label), month_pillar=month_pillar(month))
        check(chart, names, changing, day_label[1], month)


def test_heng_changing_into_yu_is_a_clash_met_by_a_combination() -> None:
    # 《增删卜易》六冲章: 午月丙辰日占出外经商贸易得恒之豫. "世爻酉金，化卯相冲，乃反吟之卦。幸辰日合之，冲中逢合，
    # 又得戌土为财，暗动生世，虽则反复不常，却有财利。"
    names = "震巽"  # 雷风恒
    chart = icp.SixLinesDivinationEngine().interpret(
        create_hexagram(names, changes_between(names, "震坤")),  # 雷地豫
        day_pillar=day_pillar("丙辰"),
        month_pillar=month_pillar("午"),
    )
    subject = chart.lines[2]
    assert subject.role is icp.HexagramRole.SUBJECT and subject.branch.label == "酉"
    assert subject.recitation is icp.Recitation.REVERSE  # 酉金化卯相冲
    assert subject.day_combination is icp.Combination.BOUND  # 辰日合之
    found = subject.clash_combination
    assert found is not None and found.kind is icp.ClashCombination.CLASH_THEN_COMBINATION
    assert found.clashes == (icp.RelationSource.CHANGE,) and found.combinations == (icp.RelationSource.DAY,)
    assert chart.lines[5].branch.label == "戌" and chart.lines[5].day_clash is icp.DayClash.HIDDEN_MOVEMENT  # 戌土暗动
    # 亥 changes into 巳 too (回头冲), but nothing combines it
    assert chart.lines[1].recitation is icp.Recitation.REVERSE and chart.lines[1].clash_combination is None
    assert chart.render().splitlines()[3].endswith("冲中逢合")
    assert chart.render("en").splitlines()[3].endswith("CLASH_THEN_COMBINATION")
    assert chart.to_dict()["lines"][2]["clash_combination"] == found.to_dict()
    assert found.to_dict()["kind"]["label"] == "冲中逢合"
    assert not chart.inner_outer_moving and not chart.chaotic_moving  # 动爻少者


def test_lines_combined_with_each_other_and_clashed_by_the_day_or_month() -> None:
    # 增删黄金策千金赋, on "合遭破以无功": "旧注爻相合……若日月动爻冲克者，则为合处逢冲……且如爻中寅与亥合，事若在申巳
    # 之日月方成其事". 地天泰 has 寅 (二爻) and 亥 (五爻); with both changing they combine each other.
    names = "坤乾"
    chart = icp.SixLinesDivinationEngine().interpret(
        create_hexagram(names, (2, 5)), day_pillar=day_pillar("甲申"), month_pillar=month_pillar("巳")
    )
    yin, hai = chart.lines[1], chart.lines[4]
    assert (yin.branch.label, hai.branch.label) == ("寅", "亥")
    assert yin.combined_by == (5,) and hai.combined_by == (2,)
    for line, outside in ((yin, icp.RelationSource.DAY), (hai, icp.RelationSource.MONTH)):  # 申日冲寅, 巳月冲亥
        found = line.clash_combination
        assert found is not None and found.kind is icp.ClashCombination.COMBINATION_THEN_CLASH
        assert found.combinations == (icp.RelationSource.MOVING,) and found.clashes == (outside,)
    assert chart.render().splitlines()[4].endswith("合处逢冲")
    # Without the pillars, the two lines are only combined
    assert all(
        line.clash_combination is None
        for line in icp.SixLinesDivinationEngine().interpret(create_hexagram(names, (2, 5))).lines
    )


def test_a_day_combination_and_a_month_clash_are_not_ordered() -> None:
    # 子 on a 丑 day (日合) in a 午 month (月破): both from outside, and the book names neither order
    chart = icp.SixLinesDivinationEngine().interpret(
        create_hexagram("乾乾"), day_pillar=day_pillar("乙丑"), month_pillar=month_pillar("午")
    )
    found = chart.lines[0].clash_combination
    assert found is not None and found.kind is icp.ClashCombination.UNORDERED and found.kind.label == "冲合并见"
    assert found.clashes == (icp.RelationSource.MONTH,) and found.combinations == (icp.RelationSource.DAY,)
    assert not chart.render().splitlines()[-1].endswith("冲合并见")  # not shown
    assert chart.inner_outer_moving is False and chart.chaotic_moving is False


@pytest.mark.parametrize(
    "changing, inner_outer, chaotic",
    [
        ((), False, False),
        ((1,), False, False),
        ((1, 2, 3), False, False),  # 三爻俱动 in the inner trigram only
        ((1, 4), True, False),  # 内外竞发 with few lines
        ((1, 2, 4), True, False),
        ((1, 2, 3, 4), True, True),
        ((2, 3, 5, 6), True, True),
        ((1, 2, 3, 4, 5), True, True),  # 独静 is 乱动 too
        ((1, 2, 3, 4, 5, 6), True, True),
    ],
)
def test_chaotic_moving(changing: tuple[int, ...], inner_outer: bool, chaotic: bool) -> None:
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram("乾乾", changing))
    assert (chart.inner_outer_moving, chart.chaotic_moving) == (inner_outer, chaotic)
    assert chart.to_dict()["inner_outer_moving"] is inner_outer and chart.to_dict()["chaotic_moving"] is chaotic


def test_chaotic_moving_lines_rule() -> None:
    every = icp.SixLinesDivinationEngine(SixLinesRules(chaotic_moving_lines=2))  # 内外竞发 is 乱动
    assert every.interpret(create_hexagram("乾乾", (1, 4))).chaotic_moving
    assert not every.interpret(create_hexagram("乾乾", (1, 2))).chaotic_moving  # one trigram only
    six = icp.SixLinesDivinationEngine(SixLinesRules(chaotic_moving_lines=6))
    assert not six.interpret(create_hexagram("乾乾", (1, 2, 3, 4, 5))).chaotic_moving
    assert six.interpret(create_hexagram("乾乾", (1, 2, 3, 4, 5, 6))).chaotic_moving
    for value in (1, 7):
        with pytest.raises(ValueError):
            SixLinesRules(chaotic_moving_lines=value)
