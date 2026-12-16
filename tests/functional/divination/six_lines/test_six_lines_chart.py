import json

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


def create_hexagram(names: str) -> icp.Hexagram:
    values = {name: [value or 2 for value in key] for key, name in icp.Trigram.NAME_MAP.items()}
    return icp.Hexagram.from_binary(values[names[1]] + values[names[0]])


def test_table_has_all_hexagrams():
    assert len({names for _, names, _ in HEXAGRAMS}) == 64


@pytest.mark.parametrize("palace, names, subject", HEXAGRAMS)
def test_chart_matches_the_traditional_tables(palace: str, names: str, subject: int):
    chart = icp.SixLinesDivinationEngine().interpret(create_hexagram(names))
    assert chart.palace.label == palace

    roles = [line.role.label if line.role else "" for line in chart.lines]
    assert (roles.index("世") + 1, roles.index("应") + 1) == (subject, (subject + 2) % 6 + 1)
    assert roles.count("") == 4

    inner, outer = STEMS_AND_BRANCHES[names[1]][0], STEMS_AND_BRANCHES[names[0]][1]
    expected = [inner[0] + branch for branch in inner[1:]] + [outer[0] + branch for branch in outer[1:]]
    assert [line.stem.label + line.branch.label for line in chart.lines] == expected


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
