"""Exact solar term (节气) boundaries for the sexagenary year and month."""

from datetime import datetime, timedelta, timezone
from functools import lru_cache

from lunar_lite import SolarTerm, solar_term_datetime

BEIJING_TIME = timezone(timedelta(hours=8))

# The twelve 节 that start a sexagenary month, in the order of the solar year.
# 小寒 starts the 丑 month, 立春 starts the 寅 month and the sexagenary year.
MONTH_START_TERMS = (
    SolarTerm.XIAO_HAN,
    SolarTerm.LI_CHUN,
    SolarTerm.JING_ZHE,
    SolarTerm.QING_MING,
    SolarTerm.LI_XIA,
    SolarTerm.MANG_ZHONG,
    SolarTerm.XIAO_SHU,
    SolarTerm.LI_QIU,
    SolarTerm.BAI_LU,
    SolarTerm.HAN_LU,
    SolarTerm.LI_DONG,
    SolarTerm.DA_XUE,
)


def to_beijing_time(dt: datetime) -> datetime:
    """Return a datetime without time zone, in Beijing time (UTC+8).

    Args:
        dt (datetime): A datetime with a time zone is converted. One without a time zone is already Beijing time.
    """
    if dt.utcoffset() is None:
        return dt.replace(tzinfo=None)
    return dt.astimezone(BEIJING_TIME).replace(tzinfo=None)


@lru_cache
def get_term_start(year: int, term: SolarTerm) -> datetime:
    """Return when a solar term begins, in Beijing time.

    Args:
        year (int): The solar year.
        term (SolarTerm): The solar term.
    """
    start = solar_term_datetime(year, term)
    date = start.date
    offset = 0
    if (date.year, date.month, date.day) < (1582, 10, 15):
        # lunar_lite uses the Julian calendar here, while datetime is always Gregorian.
        century_year = date.year if date.month > 2 else date.year - 1
        offset = century_year // 100 - century_year // 400 - 2
    # Count from the 1st: 29 February of a Julian leap year may not exist in datetime.
    return datetime(date.year, date.month, 1, start.hour, start.minute, start.second) + timedelta(
        days=date.day - 1 + offset
    )


def get_sexagenary_year_month(dt: datetime) -> tuple[int, int]:
    """Return the sexagenary year and the month branch of a datetime.

    The year changes at the moment of 立春 and the month at the moment of each 节.

    Args:
        dt (datetime): The datetime object. Without a time zone, it is Beijing time.

    Returns:
        tuple[int, int]: The solar year in which the sexagenary year began, and the month branch from 1 (子) to 12 (亥).
    """
    dt = to_beijing_time(dt)
    # In the far future 小寒 moves into December, so in December start from the next year.
    last_year = dt.year + 1 if dt.month == 12 else dt.year
    for year in range(last_year, dt.year - 2, -1):
        for index in reversed(range(len(MONTH_START_TERMS))):
            if get_term_start(year, MONTH_START_TERMS[index]) <= dt:
                return (year if index > 0 else year - 1), (index + 1) % 12 + 1
    raise NotImplementedError  # Should never reach here
