from ichingpy.enum.mixed_enum import MixEnum


class HiddenEmergence(MixEnum):
    """A case where a hidden line (伏神) is of use (伏神有用).

    《增删卜易》飞伏神章 lists six: "伏神得日月生者，一也。伏神旺相者，二也。伏神得飞神生者，三也。伏神得动爻生者，
    四也。伏神得遇日月动爻冲克飞神者，五也。伏神得遇飞神空破休囚墓绝者，六也。"
    """

    GENERATED_BY_DAY_OR_MONTH = 1, "得日月生"
    """The day or month branch generates the hidden line."""
    STRONG = 2, "旺相"
    """The hidden line is strong in the month (`SixLinesRules.strong`)."""
    GENERATED_BY_FLYING = 3, "得飞神生"
    """The flying line (飞神) above it generates it."""
    GENERATED_BY_MOVING = 4, "得动爻生"
    """A changing line other than the flying line generates it."""
    FLYING_ATTACKED = 5, "日月动爻冲克飞神"
    """The day, the month, or a changing line other than the flying line clashes or overcomes the flying line."""
    FLYING_WEAK = 6, "飞神空破休囚墓绝"
    """The flying line is void, broken by the month, weak, or at its tomb (墓) or extinction (绝) on the day."""


class HiddenObstruction(MixEnum):
    """A case where a hidden line (伏神) cannot come out (伏神终不得出).

    《增删卜易》飞伏神章 lists five: "伏神休囚无气者，一也。伏神被日月冲克者，二也。伏神被旺相之飞神克害者，三也。
    伏神墓绝于日月飞爻者，四也。伏神休囚，值旬空月破者，五也。"
    """

    WEAK_WITHOUT_SUPPORT = 1, "休囚无气"
    """The hidden line has no strength (无气): it is weak in the month and nothing gives it strength. See
    `SixLinesDivinationEngine.has_qi`; the flying line counts as a supporter."""
    ATTACKED_BY_DAY_OR_MONTH = 2, "被日月冲克"
    """The day or month branch clashes or overcomes the hidden line."""
    OVERCOME_BY_STRONG_FLYING = 3, "被旺相飞神克"
    """The flying line is strong in the month and overcomes the hidden line."""
    TOMB_OR_EXTINCTION = 4, "墓绝于日月飞爻"
    """The hidden line's phase is at its tomb (墓) or extinction (绝) at the day, month or flying branch."""
    WEAK_VOID_OR_BROKEN = 5, "休囚值空破"
    """The hidden line is weak in the month and void or broken by the month."""
