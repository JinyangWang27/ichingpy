from datetime import UTC, datetime, timedelta, timezone

import pytest
from lunar_lite import SolarTerm

from ichingpy.calendar import get_sexagenary_year_month, get_term_start, to_beijing_time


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
    assert get_sexagenary_year_month(datetime(9999, 12, 31)) == (9999, 1)


def test_before_the_first_supported_solar_term():
    with pytest.raises(ValueError):
        get_sexagenary_year_month(datetime(1, 1, 1))
