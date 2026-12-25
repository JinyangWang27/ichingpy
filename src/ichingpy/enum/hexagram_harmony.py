from ichingpy.enum.mixed_enum import MixEnum


class HexagramHarmony(MixEnum):
    """Whether the corresponding lines (初四, 二五, 三上) of a hexagram all clash or all combine.

    《增删卜易》八宫图章: "此八宫第一卦，皆是六冲卦，再者天雷无妄、雷天大壮，亦是六冲卦，一共十卦。"
    六合章: "卦逢六合者……如占得天地否卦，内外六爻自相和合者是也，不动亦是。"
    """

    CLASH = 1, "六冲"
    COMBINATION = 2, "六合"
