"""Changes (动变), 反吟/伏吟, 六冲/六合, combinations, 三合局, 十二长生 and 独发/独静, against independent tables."""

import pytest
from test_six_lines_chart import (
    BRANCH_PHASES,
    BRANCHES,
    CHANGES,
    CLASHES,
    GENERATES,
    HEXAGRAMS,
    OVERCOMES,
    create_hexagram,
    day_pillar,
    flip,
    month_pillar,
    stems_and_branches,
)

import ichingpy as icp
from ichingpy.divination.six_lines_chart import SixLinesChart
from ichingpy.divination.six_lines_rules import EarthGrowth, SixLinesRules, TrigramReversal
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.growth_stage import GrowthStage
from ichingpy.enum.mixed_enum import MixEnum

COMBINES = {a: b for pair in "子丑 寅亥 卯戌 辰酉 巳申 午未".split() for a, b in (pair, pair[::-1])}
# 《增删卜易》进神退神章
ADVANCES = set("亥子 寅卯 巳午 申酉 丑辰 辰未 未戌 戌丑".split())
RETREATS = set("子亥 卯寅 午巳 酉申 辰丑 未辰 戌未 丑戌".split())
# 《增删卜易》生旺墓绝章: the twelve branches from 长生 for each phase, with 土 following 水 (水土长生在申)
STAGES = "长生 沐浴 冠带 临官 帝旺 衰 病 死 墓 绝 胎 养".split()
FROM_LONG_LIFE = {"金": "巳午未申酉戌亥子丑寅卯辰", "木": "亥子丑寅卯辰巳午未申酉戌", "火": "寅卯辰巳午未申酉戌亥子丑"}
FROM_LONG_LIFE["水"] = FROM_LONG_LIFE["土"] = "申酉戌亥子丑寅卯辰巳午未"
REPORTED = {"长生", "帝旺", "墓", "绝"}  # 只验生旺墓绝
THREE_HARMONIES = {"水": "申子辰", "木": "亥卯未", "火": "寅午戌", "金": "巳酉丑"}


def stage(phase: str, branch: str, from_long_life: dict[str, str] = FROM_LONG_LIFE) -> str:
    return STAGES[from_long_life[phase].index(branch)]


def reported_stage(phase: str, branch: str) -> str | None:
    name = stage(phase, branch)
    return name if name in REPORTED else None


def relation(phase: str, changed: str) -> str:
    """The relation of a changed line to its changing line: 回头生, 回头克, 比和, 我生, 我克."""
    if phase == changed:
        return "比和"
    if GENERATES[changed] == phase:
        return "回头生"
    if OVERCOMES[changed] == phase:
        return "回头克"
    return "我生" if GENERATES[phase] == changed else "我克"


def label(value: MixEnum | None) -> str | None:
    return value.label if value is not None else None


def expected_harmonies(branches: str, changed: str, changing: tuple[int, ...]) -> set[str]:
    """三合章, written as subsets of positions: the phases of the harmonies that are formed."""
    phases = set()
    moving = [i for i in range(1, 7) if i in changing]
    static = [i for i in range(1, 7) if i not in changing]
    for phase, group in THREE_HARMONIES.items():
        formed = any(
            {branches[a - 1], branches[b - 1], branches[c - 1]} == set(group)
            for a in moving
            for b in moving
            for c in moving
        )  # 三爻动
        formed |= any(
            {branches[a - 1], branches[b - 1], branches[c - 1]} == set(group)
            for a in moving
            for b in moving
            for c in static
        )  # 两爻动，一爻不动
        for first, third in ((1, 3), (4, 6)):  # 初三 or 四六 动, with their changed lines
            if first in changing and third in changing:
                found = {branches[first - 1], branches[third - 1], changed[first - 1], changed[third - 1]}
                formed |= set(group) <= found
        if formed:
            phases.add(phase)
    return phases


def trigram_recitation(before: str, after: str, rule: TrigramReversal = TrigramReversal.BRANCH_CLASH) -> str | None:
    """反伏章: 伏吟 is 乾 into 震 or 震 into 乾. 反吟 is 坤 into 巽 or 巽 into 坤 (爻支相冲), or the 后天 opposite."""
    if {before, after} == {"乾", "震"}:
        return "伏吟"
    pairs = ("坤巽",) if rule is TrigramReversal.BRANCH_CLASH else ("乾巽", "坎离", "艮坤", "震兑")
    return "反吟" if any({before, after} == set(pair) for pair in pairs) else None


def check_changes(chart: SixLinesChart, names: str, changing: tuple[int, ...]) -> None:
    branches = "".join(b[1] for b in stems_and_branches(names))
    changed = "".join(b[1] for b in stems_and_branches(flip(names, changing)))
    for i, line in enumerate(chart.lines, start=1):
        b, c = branches[i - 1], changed[i - 1]
        partners = tuple(j for j in changing if j != i and COMBINES[branches[j - 1]] == b)
        assert line.combined_by == partners, (names, changing, i)
        if i not in changing:
            assert line.change_relation is None and line.progression is None and line.change_stage is None
            assert line.recitation is None and line.changes_into_combination is None
            continue
        assert label(line.change_relation) == relation(BRANCH_PHASES[b], BRANCH_PHASES[c]), (names, changing, i)
        expected = "化进神" if b + c in ADVANCES else "化退神" if b + c in RETREATS else None
        assert label(line.progression) == expected, (names, changing, i)
        assert label(line.change_stage) == reported_stage(BRANCH_PHASES[b], c), (names, changing, i)
        expected = "反吟" if CLASHES[b] == c else "伏吟" if b == c else None
        assert label(line.recitation) == expected, (names, changing, i)
        assert line.changes_into_combination == (COMBINES[b] == c), (names, changing, i)
    after = flip(names, changing)
    assert label(chart.inner_recitation) == (trigram_recitation(names[1], after[1]) if names[1] != after[1] else None)
    assert label(chart.outer_recitation) == (trigram_recitation(names[0], after[0]) if names[0] != after[0] else None)
    assert {h.phase.label for h in chart.three_harmonies} == expected_harmonies(branches, changed, changing)
    for harmony in chart.three_harmonies:
        group = THREE_HARMONIES[harmony.phase.label]
        used = {branches[i - 1] for i in harmony.positions} | {changed[i - 1] for i in harmony.changed_positions}
        assert used == set(group)
        assert all(i in changing for i in harmony.changed_positions)
    lone = {1: "独发", 5: "独静"}.get(len(changing))
    assert label(chart.lone_line.kind if chart.lone_line else None) == lone
    if chart.lone_line is not None:
        assert (chart.lone_line.position in changing) == (lone == "独发")


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_changes_of_every_hexagram_into_every_transformed_hexagram(palace: str, names: str, subject: int):
    engine = icp.SixLinesDivinationEngine()
    for changing in CHANGES:
        chart = engine.interpret(create_hexagram(names, changing))
        check_changes(chart, names, changing)
        assert chart.transformed is not None
        assert chart.transformed.inner_recitation is None and chart.transformed.three_harmonies == ()
        assert chart.transformed.lone_line is None
        assert all(line.change_relation is None and line.combined_by == () for line in chart.transformed.lines)


def test_static_charts_have_no_changes():
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram("乾巽"))
    check_changes(chart, "乾巽", ())
    assert chart.lone_line is None and chart.three_harmonies == ()


# 《增删卜易》八宫图章: "此八宫第一卦，皆是六冲卦，再者天雷无妄、雷天大壮，亦是六冲卦，一共十卦。"
SIX_CLASH = {"乾乾", "坎坎", "艮艮", "震震", "巽巽", "离离", "坤坤", "兑兑", "乾震", "震乾"}  # 八纯, 无妄, 大壮
SIX_COMBINATION = {"乾坤", "坤乾", "震坤", "坤震", "坎兑", "兑坎", "离艮", "艮离"}  # 否, 泰, 豫, 复, 节, 困, 旅, 贲


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_six_clash_and_six_combination_hexagrams(palace: str, names: str, subject: int):
    expected = "六冲" if names in SIX_CLASH else "六合" if names in SIX_COMBINATION else None
    engine = icp.SixLinesDivinationEngine()
    assert label(engine.interpret(create_hexagram(names)).harmony) == expected
    # The transformed chart has its own: 坤 changing into 坤 is 六冲 into 六冲, 否 into 泰 is 六合 into 六合
    chart = engine.interpret(create_hexagram(names, changing=(1, 2, 3, 4, 5, 6)))
    assert chart.transformed is not None
    after = flip(names, (1, 2, 3, 4, 5, 6))
    assert label(chart.transformed.harmony) == (
        "六冲" if after in SIX_CLASH else "六合" if after in SIX_COMBINATION else None
    )


# The trigram examples of 《增删卜易》反伏章, as (original, transformed, inner, outer)
RECITATION_EXAMPLES = [
    ("坤巽", "巽坤", "反吟", "反吟"),  # 升变观: 内外反吟
    ("巽坤", "坤坤", None, "反吟"),  # 观变坤: 外卦反吟，内卦不动
    ("巽巽", "巽坤", "反吟", None),  # 巽变观: 内卦反吟，外卦不动
    ("坎坤", "坎巽", "反吟", None),  # 比之井: 内卦反吟
    ("坤兑", "巽兑", None, "反吟"),  # 临之中孚: 外卦反吟
    ("乾震", "震乾", "伏吟", "伏吟"),  # 无妄变大壮: 内外伏吟
    ("乾巽", "震巽", None, "伏吟"),  # 姤之恒: 外卦伏吟
]


def changes_between(names: str, after: str) -> tuple[int, ...]:
    return next(changing for changing in CHANGES if flip(names, changing) == after)


@pytest.mark.parametrize("names, after, inner, outer", RECITATION_EXAMPLES)
def test_recitation_examples_of_the_book(names: str, after: str, inner: str | None, outer: str | None):
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names, changes_between(names, after)))
    assert (label(chart.inner_recitation), label(chart.outer_recitation)) == (inner, outer)
    for i, line in enumerate(chart.lines, start=1):
        trigram = inner if i <= 3 else outer
        if trigram is not None and line.status.is_changing:  # each changing line is 反吟 or 伏吟 itself
            assert label(line.recitation) == trigram


def test_trigram_reversal_by_direction():
    engine = icp.SixLinesDivinationEngine(SixLinesRules(trigram_reversal=TrigramReversal.DIRECTION))
    # 《卜筮正宗》: 乾巽, 坎离, 艮坤 and 震兑 are 反吟; 坤 into 巽 is not
    chart = engine.interpret(create_hexagram("乾乾", changes_between("乾乾", "乾巽")))
    assert label(chart.inner_recitation) == "反吟" and chart.outer_recitation is None
    chart = engine.interpret(create_hexagram("坤巽", changes_between("坤巽", "巽坤")))
    assert chart.inner_recitation is None and chart.outer_recitation is None
    chart = engine.interpret(create_hexagram("乾震", changes_between("乾震", "震乾")))
    assert label(chart.inner_recitation) == label(chart.outer_recitation) == "伏吟"
    for names, after in (("坎坎", "离离"), ("艮兑", "坤震")):
        chart = engine.interpret(create_hexagram(names, changes_between(names, after)))
        assert label(chart.inner_recitation) == label(chart.outer_recitation) == "反吟"
    # The default rule: 乾变坤 (反伏章's first example) is neither
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram("乾乾", changes_between("乾乾", "坤坤")))
    assert chart.inner_recitation is None and chart.outer_recitation is None


@pytest.mark.parametrize("day", list(BRANCHES))
def test_day_stage_and_combinations_for_every_day_and_month(day: str):
    engine = icp.SixLinesDivinationEngine()
    all_stages = icp.SixLinesDivinationEngine(SixLinesRules(growth_stages=frozenset(GrowthStage)))
    with_fire = icp.SixLinesDivinationEngine(SixLinesRules(earth_growth=EarthGrowth.WITH_FIRE))
    fire_table = {**FROM_LONG_LIFE, "土": FROM_LONG_LIFE["火"]}  # 火土长生寅上排
    day_label = next(
        repr(icp.SexagenaryCycle.from_int(v)) for v in range(1, 61) if repr(icp.SexagenaryCycle.from_int(v))[1] == day
    )
    for month in BRANCHES:
        for names in ("乾乾", "坤坤"):  # all twelve branches between them
            for changing in ((), (1, 2, 3, 4, 5, 6)):
                pillars = {"day_pillar": day_pillar(day_label), "month_pillar": month_pillar(month)}
                hexagram = create_hexagram(names, changing)
                chart = engine.interpret(hexagram, **pillars)
                kind = "合绊" if changing else "合起"  # 动而逢合，谓之合绊；静而逢合，谓之合起
                for line in chart.lines:
                    b, phase = line.branch.label, BRANCH_PHASES[line.branch.label]
                    assert label(line.day_stage) == reported_stage(phase, day), (names, day, b)
                    assert label(line.day_combination) == (kind if COMBINES[b] == day else None)
                    assert label(line.month_combination) == (kind if COMBINES[b] == month else None)
                assert chart.transformed is None or all(
                    label(line.day_stage) == reported_stage(BRANCH_PHASES[line.branch.label], day)
                    and line.day_combination is None
                    and line.month_combination is None
                    for line in chart.transformed.lines
                )
            if month == day:  # the stages do not depend on the month
                chart = all_stages.interpret(hexagram, **pillars)
                assert [label(line.day_stage) for line in chart.lines] == [
                    stage(BRANCH_PHASES[line.branch.label], day) for line in chart.lines
                ]
                chart = with_fire.interpret(hexagram, **pillars)
                assert [label(line.day_stage) for line in chart.lines] == [
                    reported(stage(BRANCH_PHASES[line.branch.label], day, fire_table)) for line in chart.lines
                ]


def reported(name: str) -> str | None:
    return name if name in REPORTED else None


def test_hidden_lines_and_charts_without_a_day_have_day_stage():
    engine = icp.SixLinesDivinationEngine()
    gou = create_hexagram("乾巽")  # the hidden line is 甲寅 木
    assert all(line.day_stage is None and line.day_combination is None for line in engine.interpret(gou).lines)
    hidden = engine.interpret(gou, day_pillar=day_pillar("丁未")).lines[1].hidden  # 木墓于未
    assert hidden is not None and label(hidden.day_stage) == "墓"
    assert hidden.to_dict()["day_stage"]["label"] == "墓"
    hidden = engine.interpret(gou, day_pillar=day_pillar("甲申")).lines[1].hidden  # 木绝于申
    assert hidden is not None and label(hidden.day_stage) == "绝"


def test_render_shows_the_marks_of_a_change():
    engine = icp.SixLinesDivinationEngine()
    # 乾 with the fifth line changing: 申 into 未 (未 earth generates 申 metal: 回头生); the first into 丑
    lines = engine.interpret(create_hexagram("乾乾", changing=(1, 5))).render().splitlines()
    assert lines[1].endswith("回头生")
    assert lines[5].endswith("回头克 化扶")  # 子 into 丑
    # 坤 with the third line changing: 卯 into 辰 is 我克; 寅午戌: 巳 into 午? no. 卯 木 into 辰 earth
    # 观 into 坤: lines 5 and 6 change, 巳 into 亥 and 卯 into 酉. 卯 into 酉 is 回头克 and 反吟 (酉 is 胎 for 木,
    # which is not reported)
    chart = engine.interpret(create_hexagram("巽坤", changes_between("巽坤", "坤坤")))
    text = chart.render().splitlines()
    assert text[0].endswith("回头克 反吟") and text[1].endswith("回头克 化绝 反吟")  # 巳 火 into 亥: 火绝在亥
    assert chart.render(lang="en").splitlines()[1].endswith("OVERCOMES CHANGES_TO_EXTINCTION REVERSE")
    # 无妄 into 大壮: lines 2, 3, 5 and 6 change and keep their branches, so 伏吟. 辰 earth at 辰 is 墓 (水土墓在辰)
    text = engine.interpret(create_hexagram("乾震", changes_between("乾震", "震乾"))).render().splitlines()
    assert text[3].endswith("化墓 伏吟") and text[4].endswith("寅木 -- -- X -> ----- 伏吟")
    # 震 with the second line changing: 寅 into 卯 is 进神, and 卯 is 帝旺 for 木
    text = engine.interpret(create_hexagram("震震", changing=(2,))).render().splitlines()
    assert text[4].endswith("寅木 -- -- X -> ----- 化进神 化帝旺")
    assert (
        engine.interpret(create_hexagram("震震", changing=(2,)))
        .render(lang="en")
        .splitlines()[4]
        .endswith("ADVANCE CHANGES_TO_PEAK")
    )


def test_three_harmony_to_dict():
    # 乾为天: lines 1, 3 and 5 are 子, 辰 and 申, so changing them forms 申子辰 水局 (the first case).
    chart = icp.SixLinesDivinationEngine().interpret(icp.Hexagram.from_binary([3, 1, 3, 1, 3, 1]))
    assert [harmony.to_dict() for harmony in chart.three_harmonies] == [
        {"phase": FivePhase.WATER.to_dict(), "positions": [1, 3, 5], "changed_positions": []}
    ]
    assert chart.to_dict()["three_harmonies"] == [harmony.to_dict() for harmony in chart.three_harmonies]
