from datetime import datetime, timedelta, timezone

import pytest

from ichingpy.model.four_pillars import FourPillars


@pytest.mark.parametrize(
    "dt, year_str",
    [
        (datetime(2025, 1, 1), "甲辰"),
        (datetime(2025, 7, 1), "乙巳"),
    ],
)
def test_four_pillars_get_year_pillar(dt: datetime, year_str: str):
    assert repr(FourPillars.get_year_pillar(dt)) == year_str


@pytest.mark.parametrize(
    "dt, day_str",
    [
        (datetime(2025, 1, 1), "庚午"),
        (datetime(2025, 7, 1), "辛未"),
    ],
)
def test_four_pillars_get_day_pillar(dt: datetime, day_str: str):
    assert repr(FourPillars.get_day_pillar(dt)) == day_str


@pytest.mark.parametrize(
    "dt, pillar_str",
    [
        (datetime(2025, 1, 1, 0, 0, 0), "甲辰年 丙子月 庚午日 丙子时"),
        (datetime(2025, 3, 1, 0, 0, 0), "乙巳年 戊寅月 己巳日 甲子时"),
        (datetime(2025, 3, 1, 2, 0, 0), "乙巳年 戊寅月 己巳日 乙丑时"),
        (datetime(2000, 7, 15, 11, 0, 0), "庚辰年 癸未月 甲戌日 庚午时"),
    ],
)
def test_four_pillars(dt: datetime, pillar_str: str):
    # add more test cases
    assert FourPillars.from_datetime(dt).get_pillars() == pillar_str


def test_four_pillars_month_adjust():
    assert repr(FourPillars.from_datetime(datetime(2025, 2, 3, 11, 0, 0), month_adjust=1)) == "乙巳 戊寅 癸卯 戊午"


# Expected values checked with tyme4py
@pytest.mark.parametrize(
    "dt, year_str, month_str",
    [
        (datetime(2025, 2, 3, 22, 0), "甲辰", "丁丑"),  # 立春 2025-02-03 22:10
        (datetime(2025, 2, 3, 22, 30), "乙巳", "戊寅"),
        (datetime(2024, 2, 4, 12, 0), "癸卯", "乙丑"),  # 立春 2024-02-04 16:27
        (datetime(2024, 2, 4, 17, 0), "甲辰", "丙寅"),
        (datetime(2024, 3, 5, 12, 0), "甲辰", "丁卯"),  # 惊蛰 on 5 March, not 6 March
        (datetime(2026, 10, 8, 12, 0), "丙午", "丁酉"),  # 寒露 in the afternoon
        (datetime(2026, 11, 7, 12, 0), "丙午", "戊戌"),  # 立冬 in the afternoon
    ],
)
def test_four_pillars_change_at_the_moment_of_the_solar_term(dt: datetime, year_str: str, month_str: str):
    pillars = FourPillars.from_datetime(dt)
    assert (repr(pillars.year), repr(pillars.month)) == (year_str, month_str)


@pytest.mark.parametrize(
    "dt, pillar_str",
    [
        (datetime(2026, 12, 16, 0, 30), "丙午 庚子 甲子 甲子"),
        (datetime(2026, 12, 16, 22, 59), "丙午 庚子 甲子 乙亥"),
        (datetime(2026, 12, 16, 23, 0), "丙午 庚子 乙丑 丙子"),
        (datetime(2026, 12, 17, 0, 30), "丙午 庚子 乙丑 丙子"),
    ],
)
def test_four_pillars_day_begins_at_23(dt: datetime, pillar_str: str):
    assert repr(FourPillars.from_datetime(dt)) == pillar_str


def test_four_pillars_convert_time_zone_to_beijing_time():
    aware = datetime(2026, 2, 3, 15, 30, tzinfo=timezone(timedelta(hours=-5)))
    assert repr(FourPillars.from_datetime(aware)) == repr(FourPillars.from_datetime(datetime(2026, 2, 4, 4, 30)))
    assert FourPillars.get_day_pillar(aware) == FourPillars.get_day_pillar(datetime(2026, 2, 4, 4, 30))
