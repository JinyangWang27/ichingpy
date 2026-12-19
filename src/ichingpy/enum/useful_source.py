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


class UsefulOrigin(MixEnum):
    """Where a line that has the useful god (用神) comes from."""

    LINE = 1, "本卦"
    """A line of the cast."""
    CHANGED = 2, "变出"
    """The changed line (变爻) of a changing line whose own relative is not the useful god.

    《增删卜易》两现章 counts it: of 亥月丙午日得豫之归妹 it says "卦中子孙三现，俱生世爻", and 豫 has only two 子孙
    lines, so the third is the 巳火 that 初爻 changes into.
    """
    HIDDEN = 3, "伏藏"
    """A hidden line (伏神)."""
