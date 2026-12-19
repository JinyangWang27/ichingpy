from ichingpy.divination import (
    AbsentUseful,
    EarthGrowth,
    IChingDivinationEngine,
    IChingReading,
    ScatterRule,
    SixLinesChart,
    SixLinesDivinationEngine,
    SixLinesGodState,
    SixLinesLoneLine,
    SixLinesRules,
    SixLinesThreeHarmony,
    SixLinesUsefulGod,
    SixLinesUsefulLine,
    TrigramReversal,
    UsefulChoice,
    VoidDayClash,
)
from ichingpy.enum import (
    ChangeRelation,
    Combination,
    DayClash,
    EarthlyBranch,
    FlyingRelation,
    GodCondition,
    GodRole,
    GrowthStage,
    HeavenlyStem,
    HexagramHarmony,
    HexagramRole,
    HiddenEmergence,
    HiddenObstruction,
    LineStatus,
    LoneLine,
    Progression,
    Recitation,
    RuleOutcome,
    RuleResolution,
    SeasonalStrength,
    SixRelative,
    SixSpirit,
    UsefulOrigin,
    UsefulSource,
    VoidKind,
)
from ichingpy.model import FourPillars, Hexagram, Line, SexagenaryCycle, Trigram
from ichingpy.model.interpretation.line.six_line_line import SixLineLineInterp


def set_language(language: str) -> None:
    """Set the display language: "zh" (the default) or "en".

    It applies to the stems and branches, the lines of Six Lines charts and the texts of I-Ching readings. An
    `IChingDivinationEngine` created with its own language keeps it.
    """
    SexagenaryCycle.set_language(language)
    SixLineLineInterp.set_language(language)
    IChingDivinationEngine.set_language(language)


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
    "SixLinesUsefulGod",
    "SixLinesGodState",
    "SixLinesUsefulLine",
    "UsefulChoice",
    "AbsentUseful",
    "GodRole",
    "GodCondition",
    "RuleOutcome",
    "RuleResolution",
    "UsefulOrigin",
    "UsefulSource",
    "FlyingRelation",
    "HiddenEmergence",
    "HiddenObstruction",
    "SixRelative",
    "HexagramRole",
    "IChingReading",
    "FourPillars",
    "SeasonalStrength",
    "SixSpirit",
    "set_language",
]
