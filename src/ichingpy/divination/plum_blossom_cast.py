from datetime import datetime, timedelta
from typing import Any, Self

from lunar_lite import solar_to_lunar
from pydantic import BaseModel, ConfigDict, Field, model_validator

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
from ichingpy.enum.palace import Palace
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.trigram import Trigram


def _remainder(total: int, divisor: int) -> int:
    """Return the remainder of total divided by divisor, with 0 counted as the divisor (余数0作8, 余数0作6)."""
    remainder = total % divisor
    return divisor if remainder == 0 else remainder


def _trigram_number(trigram: Trigram | int | str) -> int:
    """Return the 先天 number of a trigram given as a trigram, its number or its name."""
    if isinstance(trigram, Trigram):
        return trigram.pre_trigram_number
    if isinstance(trigram, str):
        palace = next((p for p in Palace if p.label == trigram), None)
        if palace is None:
            raise ValueError(f"{trigram!r} is not the name of a trigram")
        return palace.value
    if isinstance(trigram, bool) or not isinstance(trigram, int) or not 1 <= trigram <= 8:
        raise ValueError(f"A trigram number is from 1 to 8, not {trigram!r}")
    return trigram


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
    (子 is 1). A number cast has the two or three numbers given. A cast from a thing and its direction has the 先天
    numbers of the two trigrams."""
    upper: int = Field(ge=1, le=8)
    """The 先天 number of the upper trigram (上卦)."""
    lower: int = Field(ge=1, le=8)
    """The 先天 number of the lower trigram (下卦)."""
    moving_line: int = Field(ge=1, le=6)
    """The moving line (动爻), from 1 at the bottom to 6 at the top."""
    added_hour: EarthlyBranch | None = None
    """The hour branch whose number was added to the moving line of a number cast, if any, or of a cast from a thing and
    its direction, which always adds it."""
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

    @model_validator(mode="after")
    def _check_thing_direction(self) -> Self:
        if self.method is CastMethod.THING_DIRECTION:
            if self.added_hour is None:
                raise ValueError("A cast from a thing and its direction adds the hour")
            line = _remainder(self.upper + self.lower + self.added_hour.value, 6)
            if self.numbers != (self.upper, self.lower) or self.moving_line != line:
                raise ValueError("The numbers and the moving line do not match a cast from a thing and its direction")
        return self

    @property
    def is_posterior(self) -> bool:
        """Whether the trigrams came before the numbers (后天): True for a cast from a thing and its direction
        (`CastMethod.THING_DIRECTION`). The other casts start from numbers (先天)."""
        return self.method is CastMethod.THING_DIRECTION

    @property
    def total(self) -> int:
        """The cast total (成卦之数): the sum of the numbers of the cast and of the added hour, if any.

        For a time cast it is the year, the month, the day and the hour, the total that 观梅占 divides by 6 for the
        moving line ("又上下总四十三数，以六除"). For a cast from a thing and its direction it is the number of the
        timing in 老人有忧色占 ("以乾一巽五之数，加卯时四数，总十数"). With `ThreeNumberLine.THIRD` the moving line
        comes from the third number alone, but the total is still the sum.
        """
        return sum(self.numbers) + (0 if self.added_hour is None else self.added_hour.value)

    def to_dict(self) -> dict[str, Any]:
        """Return the cast and its hexagram, ready for JSON."""
        return {
            "method": self.method.to_dict(),
            "numbers": list(self.numbers),
            "total": self.total,
            "is_posterior": self.is_posterior,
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

    The time cast (年月日时起卦), the casts from two or three numbers and the cast from a thing and its direction
    (后天端法) are supported. The other casts of 《梅花易数》, such as from characters (字占), sounds (声音占) or the
    number of things seen (物数占), are not.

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

    def from_thing(
        self, thing: Trigram | int | str, direction: Trigram | int | str, hour: EarthlyBranch
    ) -> PlumBlossomCast:
        """Cast from the trigram of a thing seen and the trigram of its direction, with the hour (后天端法).

        《梅花易数》卷一 物卦起例: "以物为上卦，方位为下卦，合物卦之数与方卦之数加时数以取动爻", as in 老人有忧色占:
        "以老人属乾为上卦，巽方为下卦……又以乾一巽五之数，加卯时四数，总十数，除六得四为动爻". Which trigram a thing or a
        direction belongs to is the caller's choice; `TrigramImage.cast_things` lists the book's things.

        The hour is required: 卷二 先天后天论 says "故后天起卦定爻必加时而后可". The trigrams are counted by their 先天
        numbers, as the same passage chooses over the numbers of the 洛书 ("今人多以坎一、坤二、震三、巽四、中五、乾六、
        兑七、艮八、离九之数为用……故占卜起卦，合以此数为用"); the 洛书 numbering is not supported.

        Args:
            thing (Trigram | int | str): The trigram of the thing, by its 先天 number (乾1 兑2 离3 震4 巽5 坎6 艮7 坤8),
                its name such as "乾", or a `Trigram`. It is the upper trigram.
            direction (Trigram | int | str): The trigram of the direction where it is seen, the same way. It is the
                lower trigram.
            hour (EarthlyBranch): The hour branch, whose number (子 is 1) is added for the moving line.

        Raises:
            ValueError: If a trigram is not a number from 1 to 8 or the name of a trigram, or the hour is not a
                branch.
        """
        if not isinstance(hour, EarthlyBranch):
            raise ValueError(f"The hour must be an EarthlyBranch, not {hour!r}")
        upper, lower = _trigram_number(thing), _trigram_number(direction)
        return PlumBlossomCast(
            method=CastMethod.THING_DIRECTION,
            numbers=(upper, lower),
            upper=upper,
            lower=lower,
            moving_line=_remainder(upper + lower + hour.value, 6),
            added_hour=hour,
        )
