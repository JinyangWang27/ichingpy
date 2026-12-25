from ichingpy.enum.mixed_enum import MixEnum


class CastMethod(MixEnum):
    """How a Plum Blossom (梅花易数) hexagram was cast."""

    TIME = 1, "年月日时起卦"
    """From the lunar year branch, month, day and the hour branch (《梅花易数》卷一 年月日时起例)."""
    TWO_NUMBERS = 2, "两数起卦"
    """From two numbers: the first gives the upper trigram and the second the lower trigram."""
    THREE_NUMBERS = 3, "三数起卦"
    """From three numbers: the first gives the upper trigram and the second the lower trigram."""
    THING_DIRECTION = 4, "物卦方卦起卦"
    """From the trigram of a thing seen and the trigram of its direction, with the hour (后天端法, 《梅花易数》卷一
    物卦起例): "以物为上卦，方位为下卦，合物卦之数与方卦之数加时数以取动爻". The trigrams come first, so this is a 后天
    cast: "有后天之数未得数先得卦，以卦起数，故曰：「后天。」"."""
