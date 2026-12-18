from ichingpy.enum.mixed_enum import MixEnum


class Recitation(MixEnum):
    """反吟 or 伏吟, of a changing line or of a changing trigram.

    《增删卜易》反伏章: "内卦反吟，内则不安；外卦反吟，外则不宁……伏吟卦者，有内外伏吟，如无妄变大壮。"
    《卜筮正宗》反吟卦定例: "子变午，午变子……巳变亥，亥变巳，亦以此变出相冲，乃爻之反吟也。"
    """

    REVERSE = 1, "反吟"
    """The changed branch clashes the branch (爻之反吟), or the trigram changes to its opposite."""
    REPEAT = 2, "伏吟"
    """The changed branch is the same branch. Only 乾 and 震 change into each other with the same branches."""
