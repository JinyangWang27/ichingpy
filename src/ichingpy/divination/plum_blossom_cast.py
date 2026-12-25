from datetime import datetime, timedelta
from typing import Any

from lunar_lite import solar_to_lunar
from pydantic import BaseModel, ConfigDict, Field

from ichingpy.calendar import get_sexagenary_year_month, to_beijing_time, to_solar_date
from ichingpy.divination.plum_blossom_rules import (
    DayBoundary,
    LeapMonth,
    PlumBlossomRules,
    ThreeNumberLine,
    YearBoundary,
)
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.cast_method import CastMethod
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.trigram import Trigram


def _remainder(total: int, divisor: int) -> int:
    """Return the remainder of total divided by divisor, with 0 counted as the divisor (余数0作8, 余数0作6)."""
    remainder = total % divisor
    return divisor if remainder == 0 else remainder


class PlumBlossomCast(BaseModel):
    """A hexagram cast by Plum Blossom numerology (梅花易数起卦), with how it was cast.

    The upper and lower trigrams are given by their 先天 numbers (乾1 兑2 离3 震4 巽5 坎6 艮7 坤8), and the cast has
    exactly one moving line (动爻), counted from 1 at the bottom to 6 at the top.
    """

    model_config = ConfigDict(frozen=True)

    method: CastMethod
    """How the hexagram was cast."""
    numbers: tuple[int, ...]
    """The numbers of the cast. A time cast has the year branch number, the month, the day and the hour branch number
    (子 is 1). A number cast has the two or three numbers given."""
    upper: int = Field(ge=1, le=8)
    """The 先天 number of the upper trigram (上卦)."""
    lower: int = Field(ge=1, le=8)
    """The 先天 number of the lower trigram (下卦)."""
    moving_line: int = Field(ge=1, le=6)
    """The moving line (动爻), from 1 at the bottom to 6 at the top."""
    added_hour: EarthlyBranch | None = None
    """The hour branch whose number was added to the moving line of a number cast, if any."""
    moment: datetime | None = None
    """The moment of a time cast from a datetime, in Beijing time."""
    is_leap_month: bool = False
    """Whether the month of a time cast is a leap month (闰月)."""

    @property
    def upper_trigram(self) -> Trigram:
        """The upper trigram (上卦), with static lines."""
        return Trigram.from_pre_trigram_number(self.upper)

    @property
    def lower_trigram(self) -> Trigram:
        """The lower trigram (下卦), with static lines."""
        return Trigram.from_pre_trigram_number(self.lower)

    @property
    def hexagram(self) -> Hexagram:
        """The original hexagram (本卦), with the moving line changing.

        Each call creates a new Hexagram, so changing one does not change the cast.
        """
        lines = self.lower_trigram.lines + self.upper_trigram.lines
        lines[self.moving_line - 1] = lines[self.moving_line - 1].transform()
        return Hexagram.from_lines(lines=lines)

    @property
    def total(self) -> int:
        """The cast total (成卦之数): the sum of the numbers of the cast and of the added hour, if any.

        For a time cast it is the year, the month, the day and the hour, the total that 观梅占 divides by 6 for the
        moving line ("又上下总四十三数，以六除"). For a cast from a thing and a direction with the hour added it is the
        number of the timing in 老人有忧色占 ("以乾一巽五之数，加卯时四数，总十数"). With
        `ThreeNumberLine.THIRD` the moving line comes from the third number alone, but the total is still the sum.
        """
        return sum(self.numbers) + (0 if self.added_hour is None else self.added_hour.value)

    def to_dict(self) -> dict[str, Any]:
        """Return the cast and its hexagram, ready for JSON."""
        return {
            "method": self.method.to_dict(),
            "numbers": list(self.numbers),
            "total": self.total,
            "upper": self.upper_trigram.to_dict(),
            "lower": self.lower_trigram.to_dict(),
            "moving_line": self.moving_line,
            "added_hour": None if self.added_hour is None else self.added_hour.to_dict(),
            "moment": None if self.moment is None else self.moment.isoformat(),
            "is_leap_month": self.is_leap_month,
            "hexagram": self.hexagram.to_dict(),
        }


class PlumBlossomCaster:
    """Cast hexagrams by Plum Blossom numerology (梅花易数起卦).

    Only the time cast (年月日时起卦) and the casts from two or three numbers are supported. The other casts of
    《梅花易数》, such as from characters (字占), sounds (声音占) or things seen (物数占), are not.

    Args:
        rules (PlumBlossomRules | None): The conventions where schools differ. The default is `PlumBlossomRules()`.
    """

    def __init__(self, rules: PlumBlossomRules | None = None):
        self.rules = PlumBlossomRules() if rules is None else rules

    def from_datetime(self, dt: datetime) -> PlumBlossomCast:
        """Cast from a moment by the lunar year, month and day and the hour (年月日时起卦).

        The year is the lunar year or the sexagenary year (`PlumBlossomRules.year_boundary`), and the month and the
        day are those of the lunar calendar. The day changes at 23:00 or at midnight
        (`PlumBlossomRules.day_boundary`); the lunar year also changes with it.

        Args:
            dt (datetime): The moment. Without a time zone, it is Beijing time (UTC+8). With a time zone, it is
                converted to Beijing time.
        """
        dt = to_beijing_time(dt)
        day = dt + timedelta(hours=1) if self.rules.day_boundary is DayBoundary.ZI_HOUR_BEGINS else dt
        lunar = solar_to_lunar(to_solar_date(day.date()))
        if self.rules.year_boundary is YearBoundary.LUNAR_NEW_YEAR:
            year = lunar.year
        else:
            year, _ = get_sexagenary_year_month(dt)
        cast = self.from_lunar(
            year_branch=EarthlyBranch((year - 4) % 12 + 1),
            month=lunar.month,
            day=lunar.day,
            hour_branch=EarthlyBranch((dt.hour + 1) // 2 % 12 + 1),
            is_leap_month=lunar.is_leap_month,
        )
        return cast.model_copy(update={"moment": dt})

    def from_lunar(
        self,
        year_branch: EarthlyBranch,
        month: int,
        day: int,
        hour_branch: EarthlyBranch,
        is_leap_month: bool = False,
    ) -> PlumBlossomCast:
        """Cast from a lunar date and an hour (年月日时起卦), as in 《梅花易数》卷一 年月日时起例.

        With Y the year branch number (子 is 1), M the month, D the day and H the hour branch number, the upper
        trigram is (Y + M + D) mod 8, the lower trigram is (Y + M + D + H) mod 8 and the moving line is
        (Y + M + D + H) mod 6, with a remainder of 0 counted as 8 or 6.

        Args:
            year_branch (EarthlyBranch): The branch of the year.
            month (int): The lunar month, 1 to 12.
            day (int): The lunar day, 1 to 30.
            hour_branch (EarthlyBranch): The branch of the hour.
            is_leap_month (bool): Whether the month is a leap month (闰月). Its number is given by
                `PlumBlossomRules.leap_month`.
        """
        if not 1 <= month <= 12:
            raise ValueError(f"The lunar month must be from 1 to 12, not {month}")
        if not 1 <= day <= 30:
            raise ValueError(f"The lunar day must be from 1 to 30, not {day}")
        if is_leap_month and self.rules.leap_month is LeapMonth.NEXT_NUMBER:
            month = month % 12 + 1
        ymd = year_branch.value + month + day
        ymdh = ymd + hour_branch.value
        return PlumBlossomCast(
            method=CastMethod.TIME,
            numbers=(year_branch.value, month, day, hour_branch.value),
            upper=_remainder(ymd, 8),
            lower=_remainder(ymdh, 8),
            moving_line=_remainder(ymdh, 6),
            is_leap_month=is_leap_month,
        )

    def from_numbers(self, *numbers: int, hour: EarthlyBranch | None = None) -> PlumBlossomCast:
        """Cast from two or three positive whole numbers (报数起卦).

        The first number mod 8 gives the upper trigram and the second number mod 8 the lower trigram, with a
        remainder of 0 counted as 8. Two numbers take the moving line from their sum mod 6. Three numbers take it
        from the sum of all three or from the third alone (`PlumBlossomRules.three_number_line`), mod 6, with a
        remainder of 0 counted as 6. With `PlumBlossomRules.numbers_add_hour`, the hour branch number (子 is 1) is
        added before dividing by 6.

        Args:
            *numbers (int): Two or three positive whole numbers.
            hour (EarthlyBranch | None): The hour branch. It is required with `PlumBlossomRules.numbers_add_hour`,
                and not allowed without it.
        """
        if len(numbers) not in (2, 3):
            raise ValueError(f"A number cast takes two or three numbers, not {len(numbers)}")
        if any(isinstance(number, bool) or not isinstance(number, int) or number < 1 for number in numbers):
            raise ValueError(f"The numbers must be positive whole numbers, not {numbers}")
        if self.rules.numbers_add_hour and hour is None:
            raise ValueError("The hour is required when PlumBlossomRules.numbers_add_hour is True")
        if not self.rules.numbers_add_hour and hour is not None:
            raise ValueError("The hour is only used when PlumBlossomRules.numbers_add_hour is True")

        if len(numbers) == 3 and self.rules.three_number_line is ThreeNumberLine.THIRD:
            line_total = numbers[2]
        else:
            line_total = sum(numbers)
        if hour is not None:
            line_total += hour.value
        return PlumBlossomCast(
            method=CastMethod.TWO_NUMBERS if len(numbers) == 2 else CastMethod.THREE_NUMBERS,
            numbers=numbers,
            upper=_remainder(numbers[0], 8),
            lower=_remainder(numbers[1], 8),
            moving_line=_remainder(line_total, 6),
            added_hour=hour,
        )
