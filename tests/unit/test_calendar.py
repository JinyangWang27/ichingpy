from datetime import UTC, date, datetime, timedelta, timezone

import pytest
from lunar_lite import SolarTerm

from ichingpy.calendar import get_sexagenary_year_month, get_term_start, to_beijing_time, to_solar_date


def test_to_beijing_time():
    naive = datetime(2026, 2, 4, 4, 30)
    assert to_beijing_time(naive) == naive
    assert to_beijing_time(datetime(2026, 2, 3, 20, 30, tzinfo=UTC)) == naive
    assert to_beijing_time(datetime(2026, 2, 3, 15, 30, tzinfo=timezone(timedelta(hours=-5)))) == naive


@pytest.mark.parametrize(
    "year, term, julian_to_gregorian",
    [
        (1327, SolarTerm.LI_CHUN, datetime(1327, 2, 4)),  # 27 January in the Julian calendar
        (1000, SolarTerm.JING_ZHE, datetime(1000, 3, 6)),  # 29 February, which datetime does not have
        (1500, SolarTerm.BAI_LU, datetime(1500, 9, 8)),  # 29 August in the Julian calendar
    ],
)
def test_term_start_before_1582_is_gregorian(year: int, term: SolarTerm, julian_to_gregorian: datetime):
    assert get_term_start(year, term).date() == julian_to_gregorian.date()


def test_year_and_month_at_the_ends_of_the_year():
    assert get_sexagenary_year_month(datetime(2026, 1, 1)) == (2025, 1)
    assert get_sexagenary_year_month(datetime(2026, 1, 31)) == (2025, 2)
    assert get_sexagenary_year_month(datetime(2026, 12, 31)) == (2026, 1)
    # 小寒 of 9999 is on 31 December 9998 at 15:31
    assert get_sexagenary_year_month(datetime(9998, 12, 31, 15, 0)) == (9998, 1)
    assert get_sexagenary_year_month(datetime(9998, 12, 31, 16, 0)) == (9998, 2)


@pytest.mark.parametrize("dt", [datetime(1, 1, 1), datetime(9999, 12, 31, 23, 30)])
def test_outside_the_supported_solar_terms(dt: datetime):
    with pytest.raises(ValueError):
        get_sexagenary_year_month(dt)


@pytest.mark.parametrize(
    "gregorian, julian",
    [
        (date(1582, 10, 15), (1582, 10, 15)),  # the first Gregorian day
        (date(1582, 10, 14), (1582, 10, 4)),  # the last Julian day
        (date(1500, 3, 10), (1500, 2, 29)),  # a Julian leap day that datetime does not have
        (date(1000, 3, 1), (1000, 2, 24)),
        (date(2025, 1, 16), (2025, 1, 16)),
    ],
)
def test_to_solar_date(gregorian: date, julian: tuple[int, int, int]):
    solar = to_solar_date(gregorian)
    assert (solar.year, solar.month, solar.day) == julian
