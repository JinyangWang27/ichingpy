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
    which take the moving line from the total: 一字占至十一字占 "又合二卦总数取爻". Other online copies also have
    "姓为上卦，名为下卦，总数取动爻" for names, which is not in the Wikisource transcription.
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
    """Which seasonal strength counts as declining (衰). Copies of the book differ: the Wikisource transcription
    defines 衰 as overcome by the month in 卷一 卦气衰, 体用总诀 and 衰旺论, while other online copies also have a list
    八卦旺衰 where 衰 is the trigram that generates the month."""

    OVERCOME_BY_SEASON = 1, "受克为衰"
    """衰 is 死, the month's phase overcoming the trigram's, as in 体用总诀:
    "衰者，春坤、艮，秋震、巽，夏乾兑，冬离，四季之月坎是也"."""
    GENERATES_SEASON = 2, "泄气为衰"
    """衰 is 休, the trigram's phase generating the month's, as in the list 八卦旺衰 in other online copies:
    "乾、兑旺于秋，衰于冬；震、巽旺于春，衰于夏；坤、艮旺于四季，衰于秋", and so on for 离 and 坎. The list is not in
    the Wikisource transcription."""


class TimingBranches(MixEnum):
    """Which branches give the days, months and years of a trigram's qi (卦气之日) for the timing of the outcome
    (应期).

    《梅花易数》 reads the timing by the qi of a trigram, as in 占卦诀:
    "事应于生体卦气之日；有克体之卦，则事败于克体卦气之日", but it names the branches in two ways. Its definitions
    point to the trigram's own list, 时序 (生产占: "所谓卦之气数者，即看何为用卦，于八卦时序之类次之"; 求名占:
    "于八卦所属时序类中断之"), though 时序 also has entries by phase for 艮 and 坤 ("土年月日时", "辰戌丑未月"). Most
    of its worked readings go by phase: both examples of 占卜克应之诀, and in 屋宅之占诀 "亥子水年月日" for 坎,
    "每遇火年月日" for 离 and "申酉年" for 兑, though also "酉年月日" for 兑. 先天后天论 gives both:
    "如乾、兑则应如庚、辛及申金之日，或坤为戌、亥之日时，兑为酉日时……或震取卯，巽取辰之类". It has 辰 only for 巽,
    and 戌亥, the branches of 乾, for 坤, which is probably an error of the text for 乾. The default follows the
    worked readings.
    """

    BY_PHASE = 1, "五行取支"
    """The branches of the trigram's phase: 木 寅卯, 火 巳午, 金 申酉, 水 亥子, 土 辰戌丑未, as the book lists the qi of
    a day in 日应 ("本日所属卦气如寅卯木、巳午火、申酉金、亥子水、辰戌丑未土也") and reads in 占卜克应之诀: "如问求名则
    乾为体，看卦中有坤、艮，则断其辰、戌、丑、未之土月日", and "若问病而乾卦为体，则看卦中有离……则其体死于巳午火日"."""
    BY_TRIGRAM = 2, "卦位取支"
    """The branches of the trigram's own direction (后天方位): 乾 戌亥, 坎 子, 艮 丑寅, 震 卯, 巽 辰巳, 离 午, 坤 未申,
    兑 酉, as 时序 in 八卦万物属类 lists them ("戌亥年月日时" for 乾) and as 占卦诀 says: "于八卦时序类决其日时".
    屋宅之占诀 reads 兑 as "酉年月日". 时序 also has other entries, such as "辰戌丑未月" for 坤 and "土年月日时" for
    艮, which are not used."""


class PlumBlossomRules(BaseModel):
    """The conventions of a Plum Blossom (梅花易数) cast where schools differ.

    By default the year is the lunar year, which begins at the lunar new year as in 《梅花易数》卷一 年月日时起例, a
    leap month counts as the month it repeats, and the day changes at 23:00 as for `FourPillars`. A number cast does
    not add the hour, and the three-number cast takes the moving line from the sum of the three numbers. A chart of
    乾为天 or 坤为地 uses the nuclear hexagram of its transformed hexagram.

    For the strength by season (卦气), the month is the lunar month of the cast, and a trigram is declining (衰) when
    the month overcomes it, as in 体用总诀. For the timing of the outcome (应期), the qi of a trigram falls on the
    branches of its phase.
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
    timing_branches: TimingBranches = TimingBranches.BY_PHASE
    """Which branches give the days, months and years of a trigram's qi for the timing of the outcome (应期)."""
