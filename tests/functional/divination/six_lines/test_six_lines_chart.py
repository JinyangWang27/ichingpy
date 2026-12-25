import json
from itertools import combinations

import pytest

import ichingpy as icp
from ichingpy.divination.six_lines_chart import SixLinesChartLine
from ichingpy.divination.six_lines_rules import SixLinesRules
from ichingpy.enum.language import Language
from ichingpy.enum.palace import Palace
from ichingpy.enum.seasonal_strength import SeasonalStrength
from ichingpy.enum.six_spirit import SixSpirit

# 京房八宫：the hexagrams of each palace in order, written as outer and inner trigram
PALACES = {
    "乾": "乾乾 乾巽 乾艮 乾坤 巽坤 艮坤 离坤 离乾",
    "坎": "坎坎 坎兑 坎震 坎离 兑离 震离 坤离 坤坎",
    "艮": "艮艮 艮离 艮乾 艮兑 离兑 乾兑 巽兑 巽艮",
    "震": "震震 震坤 震坎 震巽 坤巽 坎巽 兑巽 兑震",
    "巽": "巽巽 巽乾 巽离 巽震 乾震 离震 艮震 艮巽",
    "离": "离离 离艮 离巽 离坎 艮坎 巽坎 乾坎 乾离",
    "坤": "坤坤 坤震 坤兑 坤乾 震乾 兑乾 坎乾 坎坤",
    "兑": "兑兑 兑坎 兑坤 兑艮 坎艮 坤艮 震艮 震兑",
}
SUBJECT_LINES = (6, 1, 2, 3, 4, 5, 4, 3)  # 世爻 for each position in a palace
# 纳甲: the stem and branches of each trigram as inner and as outer trigram
STEMS_AND_BRANCHES = {
    "乾": ("甲子寅辰", "壬午申戌"),
    "坤": ("乙未巳卯", "癸丑亥酉"),
    "震": ("庚子寅辰", "庚午申戌"),
    "巽": ("辛丑亥酉", "辛未巳卯"),
    "坎": ("戊寅辰午", "戊申戌子"),
    "离": ("己卯丑亥", "己酉未巳"),
    "艮": ("丙辰午申", "丙戌子寅"),
    "兑": ("丁巳卯丑", "丁亥酉未"),
}
HEXAGRAMS = [
    (palace, names, subject)
    for palace, hexagrams in PALACES.items()
    for names, subject in zip(hexagrams.split(), SUBJECT_LINES)
]


# 五行 of each branch, and of each palace
BRANCH_PHASES = dict(zip("子丑寅卯辰巳午未申酉戌亥", "水土木木土火火土金金土水"))
PALACE_PHASES = {"乾": "金", "兑": "金", "离": "火", "震": "木", "巽": "木", "坎": "水", "艮": "土", "坤": "土"}
# 六亲, by palace phase then branch phase: 生我者父母，我生者子孙，克我者官鬼，我克者妻财，比和者兄弟
RELATIVES = {
    "金": {"土": "父母", "水": "子孙", "火": "官鬼", "木": "妻财", "金": "兄弟"},
    "木": {"水": "父母", "火": "子孙", "金": "官鬼", "土": "妻财", "木": "兄弟"},
    "水": {"金": "父母", "木": "子孙", "土": "官鬼", "火": "妻财", "水": "兄弟"},
    "火": {"木": "父母", "土": "子孙", "水": "官鬼", "金": "妻财", "火": "兄弟"},
    "土": {"火": "父母", "金": "子孙", "木": "官鬼", "水": "妻财", "土": "兄弟"},
}
# 六神 from the bottom line, by day stem: 甲乙起青龙，丙丁起朱雀，戊日起勾陈，己日起腾蛇，庚辛起白虎，壬癸起玄武
SPIRITS = "青龙 朱雀 勾陈 腾蛇 白虎 玄武".split()
FIRST_SPIRITS = dict(zip("甲乙丙丁戊己庚辛壬癸", "青龙 青龙 朱雀 朱雀 勾陈 腾蛇 白虎 白虎 玄武 玄武".split()))


def create_hexagram(names: str, changing: tuple[int, ...] = ()) -> icp.Hexagram:
    """Create a hexagram from its outer and inner trigram names, with the given lines (1 to 6) changing."""
    values = {name: list(key) for key, name in icp.Trigram.NAME_MAP.items()}
    bits = values[names[1]] + values[names[0]]
    # LineStatus: 0 changing yin, 1 static yang, 2 static yin, 3 changing yang
    status = [(3 if bit else 0) if i + 1 in changing else (bit or 2) for i, bit in enumerate(bits)]
    return icp.Hexagram.from_binary(status)


def flip(names: str, changing: tuple[int, ...]) -> str:
    """Return the outer and inner trigram names after the given lines (1 to 6) change."""
    values = {name: list(key) for key, name in icp.Trigram.NAME_MAP.items()}
    bits = values[names[1]] + values[names[0]]
    bits = [1 - bit if i + 1 in changing else bit for i, bit in enumerate(bits)]
    return icp.Trigram.NAME_MAP[tuple(bits[3:])] + icp.Trigram.NAME_MAP[tuple(bits[:3])]  # type: ignore[index]


def stems_and_branches(names: str) -> list[str]:
    inner, outer = STEMS_AND_BRANCHES[names[1]][0], STEMS_AND_BRANCHES[names[0]][1]
    return [inner[0] + branch for branch in inner[1:]] + [outer[0] + branch for branch in outer[1:]]


def test_table_has_all_hexagrams():
    assert len({names for _, names, _ in HEXAGRAMS}) == 64


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_chart_matches_the_traditional_tables(palace: str, names: str, subject: int):
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names))
    assert chart.palace.label == palace

    roles = [line.role.label if line.role else "" for line in chart.lines]
    assert (roles.index("世") + 1, roles.index("应") + 1) == (subject, (subject + 2) % 6 + 1)
    assert roles.count("") == 4

    assert [line.stem.label + line.branch.label for line in chart.lines] == stems_and_branches(names)


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_relatives_follow_the_palace_phase(palace: str, names: str, subject: int):
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names))
    relatives = RELATIVES[PALACE_PHASES[palace]]
    assert [line.relative.label for line in chart.lines] == [
        relatives[BRANCH_PHASES[b[1]]] for b in stems_and_branches(names)
    ]


# All 63 nonempty sets of changing lines (1 to 6)
CHANGES = [changing for size in range(1, 7) for changing in combinations(range(1, 7), size)]


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_transformed_chart_keeps_the_relatives_of_the_original_palace(palace: str, names: str, subject: int):
    palace_of = {names: palace for palace, names, _ in HEXAGRAMS}
    relatives = RELATIVES[PALACE_PHASES[palace]]
    for changing in CHANGES:
        chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names, changing))
        transformed_names = flip(names, changing)
        assert chart.palace.label == palace
        assert chart.transformed is not None
        assert chart.transformed.palace.label == palace_of[transformed_names]
        expected = stems_and_branches(transformed_names)
        assert [line.stem.label + line.branch.label for line in chart.transformed.lines] == expected
        assert [line.relative.label for line in chart.transformed.lines] == [
            relatives[BRANCH_PHASES[b[1]]] for b in expected
        ]
        assert all(line.role is None for line in chart.transformed.lines)


@pytest.mark.parametrize("value", range(1, 61))
def test_spirits_start_from_the_day_stem(value: int):
    day = icp.SexagenaryCycle.from_int(value)
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram("乾乾"), day_pillar=day)
    first = SPIRITS.index(FIRST_SPIRITS[day.stem.label])
    assert [line.spirit.label if line.spirit else "" for line in chart.lines] == [
        SPIRITS[(first + i) % 6] for i in range(6)
    ]


def test_chart_with_day_pillar():
    # 乾 -> 姤 on the day 甲子: 戌 and 亥 are void
    day = icp.SexagenaryCycle(icp.HeavenlyStem.Jia, icp.EarthlyBranch.Zi)
    chart = icp.SixLinesDivinationEngine().interpret(icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1]), day_pillar=day)
    assert chart.day_pillar == day
    assert [line.spirit for line in chart.lines] == list(SixSpirit)
    assert [line.is_void for line in chart.lines] == [False, False, False, False, False, True]
    assert chart.transformed is not None
    assert chart.transformed.palace is Palace.HEAVEN
    assert [line.is_void for line in chart.transformed.lines] == [False, True, False, False, False, True]
    assert all(line.spirit is None and line.role is None for line in chart.transformed.lines)


def test_relatives_of_transformed_chart_use_the_original_palace():
    # 乾 (metal) -> 坤 (earth): 未 earth is the parent of metal, but a sibling in its own palace
    chart = icp.SixLinesDivinationEngine().interpret(icp.Hexagram.from_binary([3, 3, 3, 3, 3, 3]))
    assert chart.transformed is not None
    assert chart.transformed.palace is Palace.EARTH
    assert chart.transformed.lines[0].relative.label == "父母"


def test_chart_without_day_pillar_or_changing_lines():
    chart = icp.SixLinesDivinationEngine().interpret(icp.Hexagram.from_binary([1, 1, 1, 1, 1, 1]))
    assert chart.transformed is None
    assert chart.day_pillar is None
    assert all(line.spirit is None and line.is_void is None for line in chart.lines)


def test_interpret_does_not_change_the_hexagram():
    hexagram = icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1])
    interpretation, text = hexagram.interpretation, str(hexagram)
    icp.SixLinesDivinationEngine().interpret(hexagram)
    icp.IChingDivinationEngine().interpret(hexagram)
    assert hexagram.interpretation is interpretation
    assert str(hexagram) == text
    for part in (hexagram, hexagram.transformed):
        assert part.inner.interpretation is None
        assert part.outer.interpretation is None


def test_render_matches_execute_and_takes_the_language_per_call():
    engine = icp.SixLinesDivinationEngine()
    hexagram = icp.Hexagram.from_binary([3, 1, 1, 1, 1, 3])  # 乾 -> 大过: all five relatives, so no hidden lines
    chart = engine.interpret(hexagram)
    engine.execute(hexagram)
    assert chart.render() == str(chart)

    def without_change_marks(text: str, language: Language) -> list[str]:
        # The chart adds the marks of a changing line (here 化退神 and 化进神); the hexagram does not
        return [
            line.removesuffix(" ".join(chart_line.render_change_marks(language))).rstrip()
            for line, chart_line in zip(text.splitlines(), chart.lines[::-1])
        ]

    assert without_change_marks(chart.render(), Language.CHINESE) == [
        line.rstrip() for line in str(hexagram).splitlines()
    ]
    icp.set_language("en")
    try:
        assert without_change_marks(chart.render(lang="en"), Language.ENGLISH) == [
            line.rstrip() for line in str(hexagram).splitlines()
        ]
        assert chart.render(lang="zh") != str(hexagram)
    finally:
        icp.set_language("zh")


def test_chart_to_dict():
    day = icp.SexagenaryCycle.from_int(1)
    chart = icp.SixLinesDivinationEngine().interpret(icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1]), day_pillar=day)
    result = chart.to_dict()
    assert json.loads(json.dumps(result)) == result
    assert result["palace"]["label"] == "乾"
    assert result["day_pillar"]["label"] == "甲子"
    assert result["lines"][5] == {
        "status": {"name": "STATIC_YANG", "value": 1, "label": "少阳"},
        "stem": {"name": "Ren", "value": 9, "label": "壬"},
        "branch": {"name": "Xu", "value": 11, "label": "戌"},
        "phase": {"name": "EARTH", "value": 5, "label": "土"},
        "relative": {"name": "PARENTS", "value": 1, "label": "父母"},
        "role": {"name": "SUBJECT", "value": 0, "label": "世"},
        "spirit": {"name": "BLACK_TORTOISE", "value": 6, "label": "玄武"},
        "is_void": True,
        "hidden": None,
        "strength": None,
        "is_month_broken": None,
        "day_clash": None,
        "void_kind": None,
        "day_stage": {"name": "PEAK", "value": 5, "label": "帝旺"},  # 水土旺在子
        "day_combination": None,
        "month_combination": None,
        "combined_by": [],
        "clashed_by": [],
        "change_relation": None,
        "progression": None,
        "change_stage": None,
        "recitation": None,
        "changes_into_combination": None,
        "change_day_clash": None,
        "clash_combination": None,
        "god": None,
        "god_state": None,
    }
    # The first line, 甲子, changes into 辛丑: 丑 earth overcomes 子 water, and 子 and 丑 combine
    assert result["lines"][0]["day_combination"] is None
    assert result["lines"][0]["change_relation"]["label"] == "回头克"
    assert result["lines"][0]["changes_into_combination"] is True
    assert result["lines"][0]["recitation"] is None
    assert result["month_pillar"] is None
    assert result["harmony"] == {"name": "CLASH", "value": 1, "label": "六冲"}
    assert result["inner_recitation"] is None and result["outer_recitation"] is None
    assert result["three_harmonies"] == []
    assert result["lone_line"] == {"kind": {"name": "MOVING", "value": 1, "label": "独发"}, "position": 1}
    assert result["transformed"]["harmony"] is None
    assert result["transformed"]["lone_line"] is None
    assert result["inner_outer_moving"] is False and result["chaotic_moving"] is False
    assert result["transformed"]["inner_outer_moving"] is None and result["transformed"]["chaotic_moving"] is None
    assert result["transformed"]["lines"][0]["branch"]["label"] == "丑"
    assert result["useful_god"] is None


def test_execute_interprets_the_transformed_hexagram_it_is_attached_to():
    hexagram = icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1])
    hexagram.lines[0].status = icp.LineStatus.CHANGING_YIN
    icp.SixLinesDivinationEngine().execute(hexagram)
    inner = hexagram.transformed.inner
    assert inner.interpretation is not None
    assert [line.status for line in inner.interpretation.lines] == [line.status for line in inner.lines]


# 伏神: a relative missing from the hexagram hides under the line where it appears in the palace's first hexagram
FIRST_HEXAGRAMS = {palace: hexagrams.split()[0] for palace, hexagrams in PALACES.items()}


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_hidden_lines_come_from_the_first_hexagram_of_the_palace(palace: str, names: str, subject: int):
    relatives = RELATIVES[PALACE_PHASES[palace]]
    present = {relatives[BRANCH_PHASES[b[1]]] for b in stems_and_branches(names)}
    first = stems_and_branches(FIRST_HEXAGRAMS[palace])
    first_relatives = [relatives[BRANCH_PHASES[b[1]]] for b in first]
    assert len(set(first_relatives)) == 5  # every first hexagram has all five relatives
    for missing in set(relatives.values()) - present:
        assert first_relatives.count(missing) == 1  # so each missing relative hides under exactly one line
    expected = [b + relative if relative not in present else "" for b, relative in zip(first, first_relatives)]

    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names, changing=(1,)))
    hidden = [line.hidden for line in chart.lines]
    assert [h.stem.label + h.branch.label + h.relative.label if h else "" for h in hidden] == expected
    assert chart.transformed is not None
    assert all(line.hidden is None for line in chart.transformed.lines)


def test_hidden_lines_of_known_hexagrams():
    engine = icp.SixLinesDivinationEngine()
    gou = engine.interpret(create_hexagram("乾巽"))  # 天风姤: 妻财甲寅木 hides under 子孙辛亥水
    assert [line.hidden.render(Language.CHINESE) if line.hidden else "" for line in gou.lines] == [
        "",
        "伏妻财甲寅木",
        "",
        "",
        "",
        "",
    ]
    assert gou.lines[1].hidden is not None
    assert gou.lines[1].hidden.to_dict()["relative"]["label"] == "妻财"
    assert all(line.hidden is None for line in engine.interpret(create_hexagram("乾乾")).lines)
    assert sum(line.hidden is not None for line in engine.interpret(create_hexagram("巽兑")).lines) == 2  # 中孚


# Independent tables for the month and the day
CLASHES = {a: b for pair in "子午 丑未 寅申 卯酉 辰戌 巳亥".split() for a, b in (pair, pair[::-1])}
GENERATES = dict(zip("木火土金水", "火土金水木"))  # 木生火, 火生土, ...
OVERCOMES = dict(zip("木火土金水", "土金水木火"))  # 木克土, 火克金, ...
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEMS = "甲乙丙丁戊己庚辛壬癸"


def strength(branch: str, month: str) -> str:
    """旺相休囚死 of a branch in a month: 当令者旺，令生者相，生令者休，克令者囚，令克者死."""
    line, month_phase = BRANCH_PHASES[branch], BRANCH_PHASES[month]
    if line == month_phase:
        return "旺"
    if line == GENERATES[month_phase]:
        return "相"
    if GENERATES[line] == month_phase:
        return "休"
    if OVERCOMES[line] == month_phase:
        return "囚"
    assert OVERCOMES[month_phase] == line
    return "死"


def void_branches(day: str) -> str:
    """旬空: the two branches after the last day of the day's 旬."""
    first = BRANCHES.index(day[1]) - STEMS.index(day[0])  # branch of the 旬首 (甲 day)
    return BRANCHES[(first + 10) % 12] + BRANCHES[(first + 11) % 12]


def day_pillar(label: str) -> icp.SexagenaryCycle:
    return next(icp.SexagenaryCycle.from_int(v) for v in range(1, 61) if repr(icp.SexagenaryCycle.from_int(v)) == label)


def month_pillar(branch: str) -> icp.SexagenaryCycle:
    """A month pillar with the given branch. The stem does not matter for the rules."""
    value = next(v for v in range(1, 61) if BRANCHES[(v - 1) % 12] == branch)
    return icp.SexagenaryCycle.from_int(value)


# 乾为天 and 坤为地 have all twelve branches as static lines between them
STATIC_HEXAGRAMS = ("乾乾", "坤坤")


@pytest.mark.parametrize("month", list(BRANCHES))
def test_strength_and_month_break_for_every_month(month: str):
    for _, names, _ in HEXAGRAMS:
        chart = icp.SixLinesDivinationEngine().interpret(
            create_hexagram(names, changing=(2, 5)), month_pillar=month_pillar(month)
        )
        assert chart.month_pillar == month_pillar(month)
        assert chart.transformed is not None
        for part in (chart, chart.transformed):
            branches = [line.branch.label for line in part.lines]
            assert [line.strength.label if line.strength else "" for line in part.lines] == [
                strength(b, month) for b in branches
            ]
            assert [line.is_month_broken for line in part.lines] == [CLASHES[b] == month for b in branches]
            assert all(line.day_clash is None for line in part.lines)  # no day pillar


def is_weak(branch: str, month: str) -> bool:
    """增删卜易: 旺相 is strong, and a 月破 line is weak whatever its phase."""
    return strength(branch, month) not in "旺相" or CLASHES[branch] == month


def supports(supporter: str, branch: str) -> bool:
    """生扶: the supporter's phase generates the branch's phase, or is the same phase."""
    phase = BRANCH_PHASES[branch]
    return BRANCH_PHASES[supporter] == phase or GENERATES[BRANCH_PHASES[supporter]] == phase


def expected_void_kind(branch: str, day: str, month: str, changing: bool, moving: str) -> str | None:
    """旬空章: 动不为空; 冲空则实; 月破为空; 旺不为空; 有日建动爻生扶者，亦不为空; otherwise 真空."""
    if branch not in void_branches(day):
        return None
    if changing or CLASHES[branch] == day[1]:
        return "假空"
    if CLASHES[branch] == month:
        return "真空"
    if strength(branch, month) == "旺":
        return "假空"
    if any(supports(other, branch) for other in day[1] + moving):
        return "假空"
    return "真空"


def label(value: icp.DayClash | icp.VoidKind | None) -> str | None:
    return value.label if value else None


@pytest.mark.parametrize("month", list(BRANCHES))
def test_day_clash_and_void_kind_of_static_lines_for_every_month_and_day(month: str):
    engine = icp.SixLinesDivinationEngine()
    for value in range(1, 61):
        day = icp.SexagenaryCycle.from_int(value)
        day_label = repr(day)
        for names in STATIC_HEXAGRAMS:
            chart = engine.interpret(create_hexagram(names), day_pillar=day, month_pillar=month_pillar(month))
            for line in chart.lines:
                b = line.branch.label
                assert line.is_void == (b in void_branches(day_label))
                if CLASHES[b] != day_label[1]:
                    expected = None  # the day does not clash the line
                elif line.is_void:
                    expected = "冲实"  # 冲空则实
                elif is_weak(b, month):
                    expected = "日破"
                else:
                    expected = "暗动"
                assert label(line.day_clash) == expected, (month, day_label, b)
                assert label(line.void_kind) == expected_void_kind(b, day_label, month, False, ""), (month, day, b)


@pytest.mark.parametrize("month", list(BRANCHES))
def test_changing_lines_are_scattered_when_weak_for_every_month_and_day(month: str):
    # 乾 and 坤 with every line changing have all twelve branches as changing lines between them
    engine = icp.SixLinesDivinationEngine()
    for value in range(1, 61):
        day = icp.SexagenaryCycle.from_int(value)
        day_label = repr(day)
        for names in STATIC_HEXAGRAMS:
            chart = engine.interpret(
                create_hexagram(names, changing=(1, 2, 3, 4, 5, 6)), day_pillar=day, month_pillar=month_pillar(month)
            )
            assert chart.transformed is not None
            for line in chart.lines:
                b = line.branch.label
                expected = "冲散" if CLASHES[b] == day_label[1] and is_weak(b, month) else None
                assert label(line.day_clash) == expected, (month, day_label, b)
                assert label(line.void_kind) == ("假空" if line.is_void else None)  # 动不为空
            for line in chart.transformed.lines:
                assert line.day_clash is None
                assert label(line.void_kind) == ("假空" if line.is_void else None)  # 动而化空


@pytest.mark.parametrize("month", list(BRANCHES))
def test_void_kind_with_changing_lines_for_every_month_and_day(month: str):
    # Lines 2 and 5 changing in the first hexagram of each palace, so some void lines are supported by a changing
    # line (动爻生扶) and not by the day
    engine = icp.SixLinesDivinationEngine()
    changing = (2, 5)
    supported_by_moving_line = 0
    for value in range(1, 61):
        day = icp.SexagenaryCycle.from_int(value)
        day_label = repr(day)
        for names in (palace * 2 for palace in PALACES):
            chart = engine.interpret(
                create_hexagram(names, changing=changing), day_pillar=day, month_pillar=month_pillar(month)
            )
            branches = [line.branch.label for line in chart.lines]
            moving = "".join(branches[i - 1] for i in changing)
            for i, line in enumerate(chart.lines, start=1):
                expected = expected_void_kind(branches[i - 1], day_label, month, i in changing, moving)
                assert label(line.void_kind) == expected, (names, month, day_label, i)
                without_moving = expected_void_kind(branches[i - 1], day_label, month, i in changing, "")
                supported_by_moving_line += expected != without_moving
            assert chart.transformed is not None
            for i, line in enumerate(chart.transformed.lines, start=1):
                assert label(line.void_kind) == ("假空" if line.is_void and i in changing else None)
    assert supported_by_moving_line > 0


@pytest.mark.parametrize("month", list(BRANCHES))
def test_hidden_lines_have_void_kind_for_every_month_and_day(month: str):
    engine = icp.SixLinesDivinationEngine()
    # A few hexagrams whose hidden lines have every branch that a hidden line can have (never an earth branch)
    with_hidden: list[str] = []
    covered: set[str] = set()
    for _, names, _ in HEXAGRAMS:
        branches = {line.hidden.branch.label for line in engine.interpret(create_hexagram(names)).lines if line.hidden}
        if branches - covered:
            with_hidden.append(names)
            covered |= branches
    assert covered == set("子寅卯巳午申酉亥")
    for value in range(1, 61):
        day = icp.SexagenaryCycle.from_int(value)
        day_label = repr(day)
        for names in with_hidden:
            chart = engine.interpret(create_hexagram(names), day_pillar=day, month_pillar=month_pillar(month))
            for hidden in (line.hidden for line in chart.lines if line.hidden is not None):
                b = hidden.branch.label
                assert hidden.is_void == (b in void_branches(day_label))
                assert hidden.strength is not None and hidden.strength.label == strength(b, month)
                assert hidden.is_month_broken == (CLASHES[b] == month)
                # 伏而旺相不为空，伏而被克（休囚）亦为空
                expected = ("真空" if is_weak(b, month) else "假空") if hidden.is_void else None
                assert label(hidden.void_kind) == expected, (names, month, day_label, b)


def test_hidden_lines_with_one_pillar():
    gou = create_hexagram("乾巽")  # the hidden line is 甲寅
    hidden = icp.SixLinesDivinationEngine().interpret(gou, day_pillar=day_pillar("甲午")).lines[1].hidden
    assert hidden is not None  # 辰 and 巳 are void
    assert (hidden.is_void, hidden.strength, hidden.is_month_broken, hidden.void_kind) == (False, None, None, None)
    hidden = icp.SixLinesDivinationEngine().interpret(gou, month_pillar=month_pillar("申")).lines[1].hidden
    assert hidden is not None
    assert hidden.is_void is None and hidden.is_month_broken and hidden.void_kind is None


def test_day_clash_needs_both_pillars():
    day = icp.SexagenaryCycle.from_int(7)  # 庚午 clashes 子
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram("乾乾"), day_pillar=day)
    assert all(line.strength is None and line.is_month_broken is None for line in chart.lines)
    assert all(line.day_clash is None and line.void_kind is None for line in chart.lines)


def chart_line(
    engine: icp.SixLinesDivinationEngine,
    names: str,
    day: str,
    month: str,
    branch: str,
    changing: tuple[int, ...] = (),
) -> SixLinesChartLine:
    chart = engine.interpret(
        create_hexagram(names, changing), day_pillar=day_pillar(day), month_pillar=month_pillar(month)
    )
    return next(line for line in chart.lines if line.branch.label == branch)


def day_clash_of(
    engine: icp.SixLinesDivinationEngine, names: str, day: str, month: str, branch: str, changing: tuple[int, ...] = ()
) -> str | None:
    return label(chart_line(engine, names, day, month, branch, changing).day_clash)


def test_month_break_is_weak_can_be_turned_off():
    # 辰 in a 戌 month is 旺 by phase but 月破; a 戌 day clashes it
    assert day_clash_of(icp.SixLinesDivinationEngine(), "乾乾", "甲戌", "戌", "辰") == "日破"
    engine = icp.SixLinesDivinationEngine(SixLinesRules(month_break_is_weak=False))
    assert day_clash_of(engine, "乾乾", "甲戌", "戌", "辰") == "暗动"


def test_void_day_clash_can_be_changed():
    # On 戊辰, 戌 and 亥 are void and the day clashes 戌. In a 午 month 戌 is 相; in a 子 month it is 休.
    default = icp.SixLinesDivinationEngine()
    assert day_clash_of(default, "乾乾", "戊辰", "午", "戌") == "冲实"
    assert day_clash_of(default, "乾乾", "戊辰", "子", "戌") == "冲实"
    engine = icp.SixLinesDivinationEngine(SixLinesRules(void_day_clash=icp.VoidDayClash.BY_STRENGTH))
    assert day_clash_of(engine, "乾乾", "戊辰", "午", "戌") == "暗动"
    assert day_clash_of(engine, "乾乾", "戊辰", "子", "戌") == "日破"
    # Without 冲实, the day still supports the void line (辰 and 戌 are both earth), so it is 假空
    assert label(chart_line(engine, "乾乾", "戊辰", "子", "戌").void_kind) == "假空"
    engine = icp.SixLinesDivinationEngine(SixLinesRules(void_day_clash=icp.VoidDayClash.IGNORED))
    assert day_clash_of(engine, "乾乾", "戊辰", "午", "戌") is None


def test_scatter_rule_can_be_changed():
    # A 午 day clashes the changing 子 line. 子 is 休 in a 卯 month, 旺 in a 亥 month, and the month branch in 子.
    default = icp.SixLinesDivinationEngine()
    assert day_clash_of(default, "乾乾", "庚午", "卯", "子", changing=(1,)) == "冲散"
    assert day_clash_of(default, "乾乾", "庚午", "亥", "子", changing=(1,)) is None
    engine = icp.SixLinesDivinationEngine(SixLinesRules(scatter=icp.ScatterRule.EXCEPT_MONTH_BRANCH))
    assert day_clash_of(engine, "乾乾", "庚午", "卯", "子", changing=(1,)) == "冲散"
    assert day_clash_of(engine, "乾乾", "庚午", "亥", "子", changing=(1,)) == "冲散"
    assert day_clash_of(engine, "乾乾", "庚午", "子", "子", changing=(1,)) is None
    engine = icp.SixLinesDivinationEngine(SixLinesRules(scatter=icp.ScatterRule.NEVER))
    assert day_clash_of(engine, "乾乾", "庚午", "卯", "子", changing=(1,)) is None


def test_void_strong_can_be_changed():
    # On 甲子, 戌 and 亥 are void, and the day 子 neither generates 戌 nor shares its phase.
    default = icp.SixLinesDivinationEngine()
    assert label(chart_line(default, "乾乾", "甲子", "酉", "戌").void_kind) == "真空"  # 休
    # In a 巳 month 戌 is 相: 真空 by default (有气不动亦为空), 假空 if 相 counts
    assert label(chart_line(default, "乾乾", "甲子", "巳", "戌").void_kind) == "真空"
    void_strong = frozenset({SeasonalStrength.PROSPEROUS, SeasonalStrength.STRONG})
    engine = icp.SixLinesDivinationEngine(SixLinesRules(void_strong=void_strong))
    assert label(chart_line(engine, "乾乾", "甲子", "巳", "戌").void_kind) == "假空"


def test_strong_strengths_can_be_changed():
    # 子 is 休 in a 卯 month; a 午 day clashes it
    assert day_clash_of(icp.SixLinesDivinationEngine(), "乾乾", "庚午", "卯", "子") == "日破"
    strong = frozenset({SeasonalStrength.PROSPEROUS, SeasonalStrength.STRONG, SeasonalStrength.RESTING})
    engine = icp.SixLinesDivinationEngine(SixLinesRules(strong=strong))
    assert day_clash_of(engine, "乾乾", "庚午", "卯", "子") == "暗动"


def test_render_shows_hidden_lines_and_marks():
    engine = icp.SixLinesDivinationEngine()
    # 天风姤 on a 甲寅 day in a 巳 month: the month clashes 亥 (月破); the day clashes 申, which is 死, so 日破
    chart = engine.interpret(
        create_hexagram("乾巽"), day_pillar=icp.SexagenaryCycle.from_int(51), month_pillar=month_pillar("巳")
    )
    assert chart.render().splitlines() == [
        "玄武 　　　　　　 父母 壬 戌土 -----",
        "白虎 　　　　　　 兄弟 壬 申金 ----- 日破",
        "腾蛇 　　　　　　 官鬼 壬 午火 ----- 应 ",
        "勾陈 　　　　　　 兄弟 辛 酉金 -----",
        "朱雀 伏妻财甲寅木 子孙 辛 亥水 ----- 月破",
        "青龙 　　　　　　 父母 辛 丑土 -- -- 世 真空",
    ]
    assert chart.render(lang="en").splitlines()[4] == (
        "VERMILION_BIRD (WEALTH Jia Yin) CHILDREN Xin  (8) Hai  (12) WATER ----- MONTH_BREAK"
    )


def test_render_shows_filled_and_scattered_lines():
    engine = icp.SixLinesDivinationEngine()
    # 乾为天 on 戊辰 (戌 and 亥 void) in a 子 month: the day clashes the void 戌 line, so 冲实
    chart = engine.interpret(create_hexagram("乾乾"), day_pillar=day_pillar("戊辰"), month_pillar=month_pillar("子"))
    assert chart.render().splitlines()[0].endswith("世 假空 冲实")
    assert chart.render(lang="en").splitlines()[0].endswith("FALSE_VOID CLASH_FILLED")
    # Line 1 changing on 戊午 (子 and 丑 void) in a 卯 month: the day clashes 子, which is 休, so 冲散
    chart = engine.interpret(
        create_hexagram("乾乾", changing=(1,)), day_pillar=day_pillar("戊午"), month_pillar=month_pillar("卯")
    )
    # 子 changes into 丑 (化合) and the 午 day clashes it: 合处逢冲
    assert chart.render().splitlines()[-1].endswith("假空 冲散 合处逢冲")
