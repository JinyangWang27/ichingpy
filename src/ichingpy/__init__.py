from ichingpy.divination import (
    IChingDivinationEngine,
    IChingReading,
    SixLinesChart,
    SixLinesDivinationEngine,
    SixLinesRules,
)
from ichingpy.enum import DayClash, EarthlyBranch, HeavenlyStem, LineStatus, SeasonalStrength, SixSpirit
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
    "DayClash",
    "IChingReading",
    "FourPillars",
    "SeasonalStrength",
    "SixSpirit",
    "set_language",
]
