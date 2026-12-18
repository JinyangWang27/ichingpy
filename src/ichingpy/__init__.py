from ichingpy.divination import (
    EarthGrowth,
    IChingDivinationEngine,
    IChingReading,
    ScatterRule,
    SixLinesChart,
    SixLinesDivinationEngine,
    SixLinesLoneLine,
    SixLinesRules,
    SixLinesThreeHarmony,
    TrigramReversal,
    VoidDayClash,
)
from ichingpy.enum import (
    ChangeRelation,
    Combination,
    DayClash,
    EarthlyBranch,
    GrowthStage,
    HeavenlyStem,
    HexagramHarmony,
    LineStatus,
    LoneLine,
    Progression,
    Recitation,
    SeasonalStrength,
    SixSpirit,
    VoidKind,
)
from ichingpy.model import FourPillars, Hexagram, Line, SexagenaryCycle, Trigram
from ichingpy.model.interpretation.line.six_line_line import SixLineLineInterp


def set_language(language: str) -> None:
    """Set the display language for the Line and SexagenaryCycle classes."""
    SexagenaryCycle.set_language(language)
    SixLineLineInterp.set_language(language)


__all__ = [
    "Line",
    "LineStatus",
    "HeavenlyStem",
    "EarthlyBranch",
    "Hexagram",
    "Trigram",
    "SexagenaryCycle",
    "SixLinesDivinationEngine",
    "IChingDivinationEngine",
    "SixLinesChart",
    "SixLinesRules",
    "VoidDayClash",
    "ScatterRule",
    "DayClash",
    "VoidKind",
    "GrowthStage",
    "ChangeRelation",
    "Progression",
    "Recitation",
    "Combination",
    "HexagramHarmony",
    "LoneLine",
    "EarthGrowth",
    "TrigramReversal",
    "SixLinesThreeHarmony",
    "SixLinesLoneLine",
    "IChingReading",
    "FourPillars",
    "SeasonalStrength",
    "SixSpirit",
    "set_language",
]
