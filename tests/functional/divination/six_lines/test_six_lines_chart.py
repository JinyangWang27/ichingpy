import json
from itertools import combinations

import pytest

import ichingpy as icp
from ichingpy.enum.palace import Palace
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
    hexagram = icp.Hexagram.from_binary([3, 1, 2, 0, 1, 1])
    chart = engine.interpret(hexagram)
    engine.execute(hexagram)
    assert chart.render() == str(chart) == str(hexagram)
    icp.set_language("en")
    try:
        assert chart.render(lang="en") == str(hexagram)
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
    }
    assert result["transformed"]["lines"][0]["branch"]["label"] == "丑"


def test_execute_interprets_the_transformed_hexagram_it_is_attached_to():
    hexagram = icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1])
    hexagram.lines[0].status = icp.LineStatus.CHANGING_YIN
    icp.SixLinesDivinationEngine().execute(hexagram)
    inner = hexagram.transformed.inner
    assert inner.interpretation is not None
    assert [line.status for line in inner.interpretation.lines] == [line.status for line in inner.lines]
