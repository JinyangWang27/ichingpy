from pydantic import BaseModel, ConfigDict

from ichingpy.enum.seasonal_strength import SeasonalStrength


class SixLinesRules(BaseModel):
    """The conventions for the effects of the month and the day on the lines, where schools differ.

    The defaults follow 增删卜易: a static line that the day clashes moves (暗动) if it is strong (旺相) in the month,
    and is broken (日破) if it is weak (休囚死).
    """

    model_config = ConfigDict(frozen=True)

    strong: frozenset[SeasonalStrength] = frozenset({SeasonalStrength.PROSPEROUS, SeasonalStrength.STRONG})
    """The strengths in the month that count as strong (旺相) for 暗动. The others give 日破."""
    month_break_is_weak: bool = True
    """Whether a line broken by the month (月破) is weak even if its phase is strong in the month.

    Only the earth branches can be both: 辰 and 戌, or 丑 and 未, clash but have the same phase. 增删卜易 counts a
    月破 line as weak, so the day clash breaks it (日破). With False, its phase decides, so the clash moves it (暗动).
    """
    void_lines_can_be_clashed: bool = True
    """Whether the day clash applies to a void line (旬空).

    With True, the void line is treated like any other line (冲空则实). With False, a void line has no day clash
    effect. The day can clash a void branch only on the days with stem 戊 or 己.
    """
