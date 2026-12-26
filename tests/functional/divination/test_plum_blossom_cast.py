from datetime import UTC, date, datetime, timedelta
from itertools import product

import pytest
from lunar_lite import LunarDate, lunar_to_solar

from ichingpy import (
    CastMethod,
    DayBoundary,
    EarthlyBranch,
    LeapMonth,
    PlumBlossomCast,
    PlumBlossomCaster,
    PlumBlossomRules,
    ThreeNumberLine,
    YearBoundary,
)
from ichingpy.divination.iching import IChingDivinationEngine
from ichingpy.model.interpretation.hexagram.iching_hexagram import IChingHexagramInterp

# 观梅占 in 《梅花易数》卷一: 辰年十二月十七日申时. 甲辰年腊月十七 is 16 January 2025, and 16:00 is 申时.
PLUM_VIEWING = datetime(2025, 1, 16, 16, 0)


def hexagram_names(cast: PlumBlossomCast) -> tuple[str, str, str]:
    hexagram = cast.hexagram
    names: list[str] = []
    for each in (hexagram, hexagram.get_transformed(), hexagram.get_nuclear()):
        IChingDivinationEngine().execute(each)
        assert isinstance(each.interpretation, IChingHexagramInterp)
        names.append(each.interpretation.name)
    return names[0], names[1], names[2]


def test_plum_viewing_from_lunar() -> None:
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    assert cast.method is CastMethod.TIME
    assert cast.numbers == (5, 12, 17, 9)
    assert cast.upper_trigram.name == "兑"  # 34 mod 8 = 2
    assert cast.lower_trigram.name == "离"  # 43 mod 8 = 3
    assert cast.moving_line == 1  # 43 mod 6 = 1
    assert hexagram_names(cast) == ("革", "咸", "姤")


@pytest.mark.parametrize("boundary", list(YearBoundary))
def test_plum_viewing_from_datetime(boundary: YearBoundary) -> None:
    cast = PlumBlossomCaster(PlumBlossomRules(year_boundary=boundary)).from_datetime(PLUM_VIEWING)
    assert cast.numbers == (5, 12, 17, 9)
    assert cast.moment == PLUM_VIEWING
    assert not cast.is_leap_month
    assert hexagram_names(cast) == ("革", "咸", "姤")


def test_time_zone_is_converted_to_beijing_time() -> None:
    cast = PlumBlossomCaster().from_datetime(PLUM_VIEWING.replace(tzinfo=None) - timedelta(hours=8))
    assert cast.numbers == (5, 12, 17, 5)  # 08:00 is 辰时
    utc = PlumBlossomCaster().from_datetime(datetime(2025, 1, 16, 8, 0, tzinfo=UTC))
    assert utc.numbers == (5, 12, 17, 9)
    assert utc.moment == PLUM_VIEWING


def test_the_cast_has_exactly_one_moving_line() -> None:
    cast = PlumBlossomCaster().from_datetime(PLUM_VIEWING)
    assert [line.is_transform for line in cast.hexagram.lines] == [True, False, False, False, False, False]


def test_hexagram_is_a_new_object_each_time() -> None:
    cast = PlumBlossomCaster().from_datetime(PLUM_VIEWING)
    first, second = cast.hexagram, cast.hexagram
    assert first is not second
    assert not {id(line) for line in first.lines} & {id(line) for line in second.lines}


# 2025: 春节 is 29 January and 立春 is 3 February. 31 January is 乙巳年正月初三 but still in the 甲辰 sexagenary year.
@pytest.mark.parametrize(
    "dt, boundary, year",
    [
        (datetime(2025, 1, 31, 12), YearBoundary.LUNAR_NEW_YEAR, 6),
        (datetime(2025, 1, 31, 12), YearBoundary.SPRING_BEGINS, 5),
        (datetime(2025, 1, 28, 12), YearBoundary.LUNAR_NEW_YEAR, 5),
        (datetime(2025, 1, 28, 12), YearBoundary.SPRING_BEGINS, 5),
        (datetime(2025, 2, 3, 22, 0), YearBoundary.SPRING_BEGINS, 5),  # 立春 begins at 22:10
        (datetime(2025, 2, 3, 22, 20), YearBoundary.SPRING_BEGINS, 6),
    ],
)
def test_year_boundary(dt: datetime, boundary: YearBoundary, year: int) -> None:
    cast = PlumBlossomCaster(PlumBlossomRules(year_boundary=boundary)).from_datetime(dt)
    assert cast.numbers[0] == year


def test_year_and_month_at_lunar_new_year() -> None:
    cast = PlumBlossomCaster().from_datetime(datetime(2025, 1, 31, 12))
    assert cast.numbers == (6, 1, 3, 7)  # 乙巳年正月初三午时


def test_lunar_year_changes_at_23_on_new_years_eve() -> None:
    # 28 January 2025 is 除夕 (甲辰年腊月廿九). From 23:00 it is already 乙巳年正月初一.
    caster = PlumBlossomCaster()
    assert caster.from_datetime(datetime(2025, 1, 28, 22, 59)).numbers == (5, 12, 29, 12)
    assert caster.from_datetime(datetime(2025, 1, 28, 23, 0)).numbers == (6, 1, 1, 1)
    midnight = PlumBlossomCaster(PlumBlossomRules(day_boundary=DayBoundary.MIDNIGHT))
    assert midnight.from_datetime(datetime(2025, 1, 28, 23, 0)).numbers == (5, 12, 29, 1)


@pytest.mark.parametrize(
    "boundary, day",
    [(DayBoundary.ZI_HOUR_BEGINS, 18), (DayBoundary.MIDNIGHT, 17)],
)
def test_day_boundary(boundary: DayBoundary, day: int) -> None:
    caster = PlumBlossomCaster(PlumBlossomRules(day_boundary=boundary))
    assert caster.from_datetime(datetime(2025, 1, 16, 23, 30)).numbers == (5, 12, day, 1)
    assert caster.from_datetime(datetime(2025, 1, 16, 22, 59)).numbers == (5, 12, 17, 12)
    assert caster.from_datetime(datetime(2025, 1, 17, 0, 30)).numbers == (5, 12, 18, 1)


# 1 August 2025 is 乙巳年闰六月初八.
@pytest.mark.parametrize("rule, month", [(LeapMonth.SAME_NUMBER, 6), (LeapMonth.NEXT_NUMBER, 7)])
def test_leap_month(rule: LeapMonth, month: int) -> None:
    cast = PlumBlossomCaster(PlumBlossomRules(leap_month=rule)).from_datetime(datetime(2025, 8, 1, 12))
    assert cast.is_leap_month
    assert cast.numbers == (6, month, 8, 7)


def test_leap_twelfth_month_counts_as_the_first() -> None:
    caster = PlumBlossomCaster(PlumBlossomRules(leap_month=LeapMonth.NEXT_NUMBER))
    assert caster.from_lunar(EarthlyBranch.Zi, 12, 1, EarthlyBranch.Zi, is_leap_month=True).numbers == (1, 1, 1, 1)
    assert caster.from_lunar(EarthlyBranch.Zi, 12, 1, EarthlyBranch.Zi).numbers == (1, 12, 1, 1)


def test_before_the_gregorian_calendar() -> None:
    # lunar_lite gives 1327's 正月初一 as a Julian date; datetime counts the same day as Gregorian, 8 days later.
    julian = lunar_to_solar(LunarDate(1327, 1, 1))
    gregorian = date(julian.year, julian.month, julian.day) + timedelta(days=8)
    cast = PlumBlossomCaster().from_datetime(datetime.combine(gregorian, datetime.min.time()).replace(hour=12))
    assert cast.numbers[1:3] == (1, 1)


def test_follows_the_historical_calendar() -> None:
    # lunar_lite 2.3 and later follow the historical calendar before 1912: 光绪二十二年正月初一 (丙申) was
    # 13 February 1896. lunar_lite 0.1 put it on the 14th, making the 13th 乙未年十二月三十.
    cast = PlumBlossomCaster().from_datetime(datetime(1896, 2, 13, 12))
    assert cast.numbers == (9, 1, 1, 7)  # 申年正月初一午时


def test_casts_during_xin() -> None:
    # lunar_lite 0.1 gave days 31 to 36 on 88 dates in 10 to 21 CE, when 新朝's calendar started the year a month
    # early, so these casts raised ValueError. 2.3 and later give real lunar days.
    cast = PlumBlossomCaster().from_datetime(datetime(10, 7, 29, 12))
    assert cast.numbers == (7, 7, 2, 7)


@pytest.mark.parametrize("month, day", [(0, 1), (13, 1), (1, 0), (1, 31)])
def test_from_lunar_rejects_impossible_dates(month: int, day: int) -> None:
    with pytest.raises(ValueError):
        PlumBlossomCaster().from_lunar(EarthlyBranch.Zi, month, day, EarthlyBranch.Zi)


def test_remainder_zero_counts_as_eight_and_six() -> None:
    # 1 + 1 + 6 = 8 and 8 + 4 = 12: the upper trigram is 坤 (8), the lower 震 (4) and the moving line the 6th.
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Zi, 1, 6, EarthlyBranch.Mao)
    assert (cast.upper, cast.lower, cast.moving_line) == (8, 4, 6)
    # 16 + 8 = 24
    two = PlumBlossomCaster().from_numbers(16, 8)
    assert (two.upper, two.lower, two.moving_line) == (8, 8, 6)
    assert [line.is_transform for line in two.hexagram.lines] == [False] * 5 + [True]


def test_two_numbers() -> None:
    cast = PlumBlossomCaster().from_numbers(28, 36)
    assert cast.method is CastMethod.TWO_NUMBERS
    assert cast.numbers == (28, 36)
    assert (cast.upper, cast.lower, cast.moving_line) == (4, 4, 4)  # 28, 36 mod 8 = 4, 64 mod 6 = 4
    assert cast.added_hour is None


@pytest.mark.parametrize("rule, moving_line", [(ThreeNumberLine.TOTAL, 3), (ThreeNumberLine.THIRD, 3)])
def test_three_numbers_753(rule: ThreeNumberLine, moving_line: int) -> None:
    cast = PlumBlossomCaster(PlumBlossomRules(three_number_line=rule)).from_numbers(7, 5, 3)
    assert cast.method is CastMethod.THREE_NUMBERS
    assert (cast.upper, cast.lower, cast.moving_line) == (7, 5, moving_line)  # 15 mod 6 = 3, 3 mod 6 = 3


# 9 + 2 + 10 = 21 and 21 mod 6 = 3, while 10 mod 6 = 4.
@pytest.mark.parametrize("rule, moving_line", [(ThreeNumberLine.TOTAL, 3), (ThreeNumberLine.THIRD, 4)])
def test_three_numbers_rules_differ(rule: ThreeNumberLine, moving_line: int) -> None:
    cast = PlumBlossomCaster(PlumBlossomRules(three_number_line=rule)).from_numbers(9, 2, 10)
    assert (cast.upper, cast.lower, cast.moving_line) == (1, 2, moving_line)


def test_numbers_add_hour() -> None:
    caster = PlumBlossomCaster(PlumBlossomRules(numbers_add_hour=True))
    cast = caster.from_numbers(28, 36, hour=EarthlyBranch.Shen)
    assert cast.moving_line == 1  # 64 + 9 = 73
    assert cast.added_hour is EarthlyBranch.Shen
    assert caster.from_numbers(7, 5, 3, hour=EarthlyBranch.Zi).moving_line == 4  # 15 + 1
    with pytest.raises(ValueError):
        caster.from_numbers(28, 36)
    with pytest.raises(ValueError):
        PlumBlossomCaster().from_numbers(28, 36, hour=EarthlyBranch.Shen)


@pytest.mark.parametrize("numbers", [(1,), (1, 2, 3, 4), (0, 1), (1, -2), (1.5, 2), (True, 2)])
def test_from_numbers_rejects_bad_numbers(numbers: tuple[int, ...]) -> None:
    with pytest.raises(ValueError):
        PlumBlossomCaster().from_numbers(*numbers)


def test_every_trigram_pair_and_moving_line() -> None:
    # Two numbers from 1 to 8 for the trigrams and a third from 1 to 6 for the line give all 384 hexagrams with one
    # moving line, each exactly once.
    caster = PlumBlossomCaster(PlumBlossomRules(three_number_line=ThreeNumberLine.THIRD))
    seen: set[tuple[int, ...]] = set()
    for upper, lower, line in product(range(1, 9), range(1, 9), range(1, 7)):
        hexagram = caster.from_numbers(upper, lower, line).hexagram
        assert [i + 1 for i, each in enumerate(hexagram.lines) if each.is_transform] == [line]
        seen.add(tuple(hexagram.values))
    assert len(seen) == 384


def test_to_dict() -> None:
    data = PlumBlossomCaster().from_datetime(PLUM_VIEWING).to_dict()
    assert data["method"] == {"name": "TIME", "value": 1, "label": "年月日时起卦"}
    assert data["numbers"] == [5, 12, 17, 9]
    assert data["upper"]["label"] == "兑"
    assert data["lower"]["label"] == "离"
    assert data["moving_line"] == 1
    assert data["added_hour"] is None
    assert data["moment"] == "2025-01-16T16:00:00"
    assert data["is_leap_month"] is False
    assert data["hexagram"]["transformed"] is not None
    hour = PlumBlossomCaster(PlumBlossomRules(numbers_add_hour=True)).from_numbers(1, 2, hour=EarthlyBranch.Zi)
    assert hour.to_dict()["added_hour"] == {"name": "Zi", "value": 1, "label": "子"}
    assert hour.to_dict()["moment"] is None


def test_cast_is_frozen() -> None:
    cast = PlumBlossomCaster().from_numbers(1, 2)
    with pytest.raises(ValueError):
        cast.upper = 3
