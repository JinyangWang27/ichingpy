from ichingpy.enum.mixed_enum import MixEnum


class LoneLine(MixEnum):
    """A line alone among the others (独发, 独静).

    《增删卜易》独发章: "五爻俱动，一爻不动，谓之独静；五爻不动，一爻独动，谓之独发。"
    """

    MOVING = 1, "独发"
    """The only changing line."""
    STATIC = 2, "独静"
    """The only static line."""
