from ichingpy.enum.mixed_enum import MixEnum


class SupportSide(MixEnum):
    """Which side a nuclear or transformed trigram generates in Plum Blossom (梅花易数): the body (生体), the use
    (生用), both or neither.

    Support here is generation only (生体, 生用), not 生扶 in the wider sense that also counts the same phase
    (比扶): a trigram of the same phase is a party member (党), given by `PartySide`. 《梅花易数》体用总诀 counts only
    a trigram of the same phase in a party ("如卦体是金，而互变皆金，则是体之党多"), and its examples speak of a
    generating trigram separately: 观梅占 has "互中巽木，复生离火，则克体之卦气盛" (复三起离火 in the Wikisource
    transcription) and "变为艮土，兑金得生", and 西林寺牌额占 has "用互俱生体" though the use nuclear 坤 is also of
    the use's phase.
    """

    BODY = 1, "生体"
    """The trigram's phase generates the body's."""
    USE = 2, "生用"
    """The trigram's phase generates the use's, which strengthens the use (卦气盛), as 巽木 does 离火 in 观梅占."""
    BOTH = 3, "兼生体用"
    """The trigram's phase generates both, as when the body and the use have the same phase."""
    NEITHER = 4, "不生体用"
    """The trigram's phase generates neither."""
