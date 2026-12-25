from collections import Counter
from datetime import datetime
from itertools import product
from random import Random

import pytest

from ichingpy.enum import LineStatus
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.line import Line
from ichingpy.model.trigram import Trigram


def test_hexagram_correct_range_of_line_number():
    results: list[int] = []
    for _ in range(1000):
        yu_ce_1 = Hexagram.bian(49)
        yu_ce_2 = Hexagram.bian(yu_ce_1)
        yu_ce_3 = Hexagram.bian(yu_ce_2)
        results.append(yu_ce_3 // 4)
    assert max(results) == 9
    assert min(results) == 6


def test_hexagram_from_datetime():
    dt = datetime(2022, 3, 31, 11, 0, 0)  # 壬寅年 癸卯月 癸未日 戊午时
    hexagram = Hexagram.from_datetime(dt)  # 蒙之未济卦
    assert [line.status.value for line in hexagram.lines] == [2, 1, 2, 0, 2, 1]


def test_yarrow_stalks_have_the_traditional_odds():
    rng = Random(42)
    count = 50_000
    results = Counter(Hexagram.get_line(rng) for _ in range(count))
    for line, sixteenths in {6: 1, 7: 5, 8: 7, 9: 3}.items():
        assert abs(results[line] / count - sixteenths / 16) < 0.01


def test_get_transformed_shares_no_lines():
    hexagram = Hexagram.from_binary([3, 1, 1, 1, 1, 1])
    transformed = hexagram.get_transformed()
    assert transformed.values == hexagram.transformed.values == [2, 1, 1, 1, 1, 1]
    transformed.lines[1].status = LineStatus.STATIC_YIN
    assert hexagram.values == [3, 1, 1, 1, 1, 1]


ALL_HEXAGRAMS = [list(bits) for bits in product([1, 2], repeat=6)]  # 1: static yang, 2: static yin


def _from_names(outer: str, inner: str) -> Hexagram:
    numbers = {name: number for number, name in enumerate(Trigram.NAME_MAP.values(), start=1)}
    return Hexagram(
        inner=Trigram.from_pre_trigram_number(numbers[inner]), outer=Trigram.from_pre_trigram_number(numbers[outer])
    )


@pytest.mark.parametrize(
    "original, nuclear",
    [
        (("兑", "离"), ("乾", "巽")),  # 泽火革 互 天风姤 (观梅占)
        (("坎", "震"), ("艮", "坤")),  # 水雷屯 互 山地剥
        (("艮", "坎"), ("坤", "震")),  # 山水蒙 互 地雷复
        (("乾", "乾"), ("乾", "乾")),  # 乾 互 乾
        (("坤", "坤"), ("坤", "坤")),  # 坤 互 坤
        (("坎", "离"), ("离", "坎")),  # 既济 互 未济
        (("离", "坎"), ("坎", "离")),  # 未济 互 既济
    ],
)
def test_nuclear_examples(original: tuple[str, str], nuclear: tuple[str, str]) -> None:
    result = _from_names(*original).get_nuclear()
    assert (result.outer.name, result.inner.name) == nuclear


@pytest.mark.parametrize("statuses", ALL_HEXAGRAMS)
def test_nuclear_all_hexagrams(statuses: list[int]) -> None:
    hexagram = Hexagram.from_binary(statuses)
    nuclear = hexagram.get_nuclear()
    # The inner trigram is lines 2 to 4 and the outer is lines 3 to 5, counted from the bottom.
    positions = [1, 2, 3, 2, 3, 4]
    assert [line.is_yang for line in nuclear.lines] == [hexagram.lines[i].is_yang for i in positions]
    assert not any(line.is_transform for line in nuclear.lines)
    assert nuclear.interpretation is None
    # Taking the nuclear hexagram twice always ends at 乾, 坤, 既济 or 未济.
    twice = nuclear.get_nuclear()
    assert (twice.outer.name, twice.inner.name) in {("乾", "乾"), ("坤", "坤"), ("坎", "离"), ("离", "坎")}


def test_nuclear_hexagrams_are_sixteen() -> None:
    nuclears = Counter(tuple(Hexagram.from_binary(statuses).get_nuclear().values) for statuses in ALL_HEXAGRAMS)
    assert len(nuclears) == 16
    assert set(nuclears.values()) == {4}
    # A nuclear hexagram repeats its 3rd and 4th lines as its 4th and 5th: lines 2 = 4 and 3 = 5.
    assert all(values[1] == values[3] and values[2] == values[4] for values in nuclears)


def test_nuclear_ignores_changing_lines() -> None:
    # 泽火革 with its first line changing, as in 观梅占.
    lines = [Line(status=LineStatus(status)) for status in [3, 2, 1, 1, 1, 2]]
    hexagram = Hexagram(inner=Trigram(lines=lines[:3]), outer=Trigram(lines=lines[3:]))
    nuclear = hexagram.get_nuclear()
    assert (nuclear.outer.name, nuclear.inner.name) == ("乾", "巽")
    assert nuclear.values == [2, 1, 1, 1, 1, 1]
    assert all(nuclear_line is not line for nuclear_line in nuclear.lines for line in hexagram.lines)
    # The trigrams overlap, but each position has its own Line.
    assert len({id(line) for line in nuclear.lines}) == 6
    nuclear.lines[1].status = LineStatus.CHANGING_YANG
    assert [line.is_transform for line in nuclear.lines] == [False, True, False, False, False, False]
    # The transformed hexagram is 泽山咸.
    transformed = hexagram.get_transformed()
    assert (transformed.outer.name, transformed.inner.name) == ("兑", "艮")
