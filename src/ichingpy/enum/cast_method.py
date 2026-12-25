from ichingpy.enum.mixed_enum import MixEnum


class CastMethod(MixEnum):
    """How a Plum Blossom (梅花易数) hexagram was cast."""

    TIME = 1, "年月日时起卦"
    """From the lunar year branch, month, day and the hour branch (《梅花易数》卷一 年月日时起例)."""
    TWO_NUMBERS = 2, "两数起卦"
    """From two numbers: the first gives the upper trigram and the second the lower trigram."""
    THREE_NUMBERS = 3, "三数起卦"
    """From three numbers: the first gives the upper trigram and the second the lower trigram."""
