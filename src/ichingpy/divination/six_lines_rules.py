from pydantic import BaseModel, ConfigDict

from ichingpy.enum.mixed_enum import MixEnum
from ichingpy.enum.seasonal_strength import SeasonalStrength


class VoidDayClash(MixEnum):
    """What the day clash does to a void static line (旬空逢日冲)."""

    FILLED = 1, "冲实"
    """The clash fills the void: 冲实, whatever the line's strength.

    《增删卜易》日辰章: "爻遇旬空，日辰冲起而有用，谓之冲空则实。" 《易冒》日冲章: "空爻遇冲谓之实。"
    """
    BY_STRENGTH = 2, "论旺衰"
    """The void line is treated like any other static line: 暗动 if strong, 日破 if weak."""
    IGNORED = 3, "不论"
    """A void line has no day clash."""


class ScatterRule(MixEnum):
    """Which changing lines the day clash scatters (冲散)."""

    WEAK = 1, "休囚者散"
    """Only a weak line is scattered, with weak decided as for 日破 (`SixLinesRules.strong` and
    `SixLinesRules.month_break_is_weak`).

    《增删卜易》动散章: "旺相者冲之不散，有气者冲之不散，休囚者间有冲散，亦千百中之一二也。" 野鹤 found that even a weak
    line is rarely scattered, so the mark means the line can be scattered. Use `NEVER` to follow that strictly.
    """
    EXCEPT_MONTH_BRANCH = 2, "非月建者散"
    """Every changing line is scattered unless its branch is the month branch.

    《易冒》日冲章: "动爻遇日辰相冲，苟非月建，则谓之散。"
    """
    NEVER = 3, "不散"
    """No changing line is scattered."""


class SixLinesRules(BaseModel):
    """The conventions for the effects of the month and the day on the lines, where schools differ.

    The defaults follow 增删卜易. A static line that the day clashes moves (暗动) if it is strong (旺相) in the month,
    is broken (日破) if it is weak (休囚死), and is filled (冲实) if it is void. A weak changing line that the day
    clashes is scattered (冲散).
    """

    model_config = ConfigDict(frozen=True)

    strong: frozenset[SeasonalStrength] = frozenset({SeasonalStrength.PROSPEROUS, SeasonalStrength.STRONG})
    """The strengths in the month that count as strong (旺相) for 暗动, 冲散 and hidden void lines. The others are
    weak, which gives 日破 or 冲散."""
    month_break_is_weak: bool = True
    """Whether a line broken by the month (月破) is weak even if its phase is strong in the month.

    Only the earth branches can be both: 辰 and 戌, or 丑 and 未, clash but have the same phase. 增删卜易 counts a
    月破 line as weak, so the day clash breaks it (日破). With False, its phase decides, so the clash moves it (暗动).
    """
    void_day_clash: VoidDayClash = VoidDayClash.FILLED
    """What the day clash does to a void static line (旬空). The day can clash a void branch only on the days with
    stem 戊 or 己.

    The default, `VoidDayClash.FILLED`, follows 《增删卜易》日辰章: "爻遇旬空，日辰冲起而有用，谓之冲空则实。"
    """
    scatter: ScatterRule = ScatterRule.WEAK
    """Which changing lines the day clash scatters (冲散). The default, `ScatterRule.WEAK`, follows
    《增删卜易》动散章."""
    void_strong: frozenset[SeasonalStrength] = frozenset({SeasonalStrength.PROSPEROUS})
    """The strengths in the month that make a static void line void in name only (假空).

    《增删卜易》旬空章: "旺不为空……有气不动亦为空。" Only 旺 is named, and a static line that merely has some strength
    (有气) is still void, so the default is 旺 alone. Add 相 to read 旺 as 旺相.
    """
