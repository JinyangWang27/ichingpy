from ichingpy.enum.mixed_enum import MixEnum


class UsefulSource(MixEnum):
    """Where the useful god (用神) is found.

    《增删卜易》飞伏神章: "凡卦，用神不现者，即以日月为用神。倘日月非用神，须于本宫首卦寻之。"
    """

    LINE = 1, "上卦"
    """A line of the hexagram has the useful god."""
    DAY = 2, "日辰"
    """No line has it, and the day branch has its phase: the day is the useful god."""
    MONTH = 3, "月建"
    """No line or day has it, and the month branch has its phase: the month is the useful god."""
    HIDDEN = 4, "伏神"
    """No line has it: the hidden line (伏神) from the first hexagram of the palace is the useful god."""
