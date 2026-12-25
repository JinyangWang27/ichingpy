from ichingpy.enum.mixed_enum import MixEnum


class DayClash(MixEnum):
    """What happens to a line whose branch the day branch clashes (日冲).

    《易冒》日冲章 sums up the four cases: "日冲安旺之爻为暗动，日冲静衰之爻谓暗破，空爻遇冲谓之实，动爻遇冲谓之散。"
    (not checked against a source text). Which case applies is decided by `SixLinesRules`.
    """

    HIDDEN_MOVEMENT = 1, "暗动"
    """《增删卜易》暗动章: "静爻旺相，日辰冲之，为暗动。" A strong static line: the clash moves it."""
    DAY_BREAK = 2, "日破"
    """《增删卜易》暗动章: "静爻休囚，日辰冲之，为日破。" A weak static line: the clash breaks it."""
    CLASH_FILLED = 3, "冲实"
    """《增删卜易》日辰章: "爻遇旬空，日辰冲起而为用，谓之冲空则实。" A void static line: the clash fills the void."""
    SCATTERED = 4, "冲散"
    """《增删卜易》动散章: "古以日辰冲动爻，谓之冲散。" (another online copy reads 占以日辰而冲动爻). A weak changing
    line: the clash scatters it."""
