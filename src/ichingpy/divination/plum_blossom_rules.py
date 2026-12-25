from pydantic import BaseModel, ConfigDict

from ichingpy.enum.mixed_enum import MixEnum


class YearBoundary(MixEnum):
    """When the year of a time cast (年月日时起卦) changes."""

    LUNAR_NEW_YEAR = 1, "春节换年"
    """The year is the lunar year, which begins at the lunar new year (正月初一).

    《梅花易数》卷一 年月日时起例 counts the year, month and day of the lunar calendar, as in the example 观梅占
    ("辰年十二月十七日申时"). This is the year of `lunar_lite.lunar_year_stem_branch()`.
    """
    SPRING_BEGINS = 2, "立春换年"
    """The year is the sexagenary year, which begins at the moment of 立春, as for the year pillar of
    `FourPillars`. The month and the day are still those of the lunar calendar."""


class LeapMonth(MixEnum):
    """Which month number a leap month (闰月) counts as in a time cast."""

    SAME_NUMBER = 1, "闰月按本月"
    """A leap month counts as the month it repeats: 闰六月 is 6."""
    NEXT_NUMBER = 2, "闰月按下月"
    """A leap month counts as the month after the one it repeats: 闰六月 is 7, and 闰十二月 is 1."""


class DayBoundary(MixEnum):
    """When the day of a time cast changes."""

    ZI_HOUR_BEGINS = 1, "子初换日"
    """The day changes at 23:00, the start of 子时 (早子时), as for the day pillar of `FourPillars`."""
    MIDNIGHT = 2, "子正换日"
    """The day changes at midnight. From 23:00 to midnight the hour is still 子 (晚子时)."""


class ThreeNumberLine(MixEnum):
    """How the three-number cast (三数起卦) finds the moving line."""

    TOTAL = 1, "总数取爻"
    """The sum of the three numbers, divided by 6.

    《梅花易数》 has no rule for numbers that someone reports, so this follows its rule for characters and names,
    which take the moving line from the total: "又合二卦总数取爻", "姓为上卦，名为下卦，总数取动爻".
    """
    THIRD = 2, "第三数取爻"
    """The third number alone, divided by 6, as many modern practitioners do."""


class PureNuclear(MixEnum):
    """Which nuclear hexagram (互卦) a chart of 乾为天 or 坤为地 uses.

    The nuclear hexagram of 乾 is 乾 and that of 坤 is 坤, so it adds nothing to the original hexagram.
    """

    TRANSFORMED = 1, "互其变卦"
    """Use the nuclear hexagram of the transformed hexagram (变卦), as 《梅花易数》 says: "乾坤无互，互其变卦"."""
    ORIGINAL = 2, "乾坤自互"
    """Use the nuclear hexagram of the original hexagram, as for any other hexagram."""


class MonthBasis(MixEnum):
    """Which month sets the strength of the trigrams by season (卦气旺衰).

    《梅花易数》 names the seasons and "四季之月" (the months 辰, 未, 戌 and 丑) but not the calendar that starts them.
    """

    LUNAR_MONTH = 1, "农历月"
    """The lunar month of the cast, the one counted in the time cast: 正月 is 寅, 二月 is 卯, ... 十二月 is 丑. A leap
    month counts as set by `PlumBlossomRules.leap_month`."""
    SOLAR_TERM = 2, "节气月"
    """The month branch of the four pillars, which changes at each 节 (立春 begins 寅). It needs the moment of the
    cast, so a cast made by `PlumBlossomCaster.from_lunar()` has no month by this basis."""


class DecliningSeason(MixEnum):
    """Which seasonal strength counts as declining (衰). The book defines 衰 in two places, and they differ."""

    OVERCOME_BY_SEASON = 1, "受克为衰"
    """衰 is 死, the month's phase overcoming the trigram's, as in 体用总诀:
    "衰者，春坤艮、秋震巽、夏乾兑、冬离、四季之月坎是也"."""
    GENERATES_SEASON = 2, "泄气为衰"
    """衰 is 休, the trigram's phase generating the month's, as in the list 八卦旺衰:
    "乾、兑旺于秋，衰于冬；震、巽旺于春，衰于夏；坤、艮旺于四季，衰于秋", and so on for 离 and 坎."""


class PartyRelation(MixEnum):
    """Which relations make a nuclear or transformed trigram a member of the body's or the use's party (体党, 用党)."""

    SAME_PHASE = 1, "比和为党"
    """Only a trigram of the same phase, as in 体用总诀: "如卦体是金，而互变皆金，则是体之党多。如用卦是金，而互变皆金，
    则是用之党多"."""
    SAME_OR_GENERATING = 2, "比和生扶为党"
    """A trigram of the same phase, or one whose phase generates the side's phase. The reading of 观梅占 counts the
    generating use nuclear with the use: "互中巽木，复生离火，则克体之卦气盛"."""


class PlumBlossomRules(BaseModel):
    """The conventions of a Plum Blossom (梅花易数) cast where schools differ.

    By default the year is the lunar year, which begins at the lunar new year as in 《梅花易数》卷一 年月日时起例, a
    leap month counts as the month it repeats, and the day changes at 23:00 as for `FourPillars`. A number cast does
    not add the hour, and the three-number cast takes the moving line from the sum of the three numbers. A chart of
    乾为天 or 坤为地 uses the nuclear hexagram of its transformed hexagram.

    For the strength by season (卦气), the month is the lunar month of the cast, and a trigram is declining (衰) when
    the month overcomes it, as in 体用总诀. Only a nuclear or transformed trigram of the same phase as the body or the
    use belongs to its party (体党, 用党).
    """

    model_config = ConfigDict(frozen=True)

    year_boundary: YearBoundary = YearBoundary.LUNAR_NEW_YEAR
    """When the year of a time cast changes."""
    leap_month: LeapMonth = LeapMonth.SAME_NUMBER
    """Which month number a leap month counts as."""
    day_boundary: DayBoundary = DayBoundary.ZI_HOUR_BEGINS
    """When the day of a time cast changes."""
    three_number_line: ThreeNumberLine = ThreeNumberLine.TOTAL
    """How the three-number cast finds the moving line."""
    numbers_add_hour: bool = False
    """Whether a number cast adds the hour branch number to the moving line (加时取爻). With `True`, the hour branch
    must be given.

    《梅花易数》 adds the hour when a single number gives the upper trigram, for the lower trigram and the moving line
    (物数占: "以时数配作下卦。即以卦数并时数总除六取动爻"). It has no rule for numbers that someone reports, and two or
    three numbers already give both trigrams, so by default the hour is not added.
    """
    pure_nuclear: PureNuclear = PureNuclear.TRANSFORMED
    """Which nuclear hexagram (互卦) a chart of 乾为天 or 坤为地 uses."""
    month_basis: MonthBasis = MonthBasis.LUNAR_MONTH
    """Which month sets the strength of the trigrams by season (卦气旺衰)."""
    declining_season: DecliningSeason = DecliningSeason.OVERCOME_BY_SEASON
    """Which seasonal strength counts as declining (衰)."""
    party_relation: PartyRelation = PartyRelation.SAME_PHASE
    """Which relations make a nuclear or transformed trigram a member of the body's or the use's party."""
