from ichingpy.enum.mixed_enum import MixEnum


class PartySide(MixEnum):
    """Which side a nuclear or transformed trigram takes in Plum Blossom (梅花易数): the body's party (体党), the use's
    party (用党), both or neither.

    Which relations make a trigram a member of a party is set by `PlumBlossomRules.party_relation`.
    """

    BODY = 1, "体党"
    """The trigram sides with the body only."""
    USE = 2, "用党"
    """The trigram sides with the use only."""
    BOTH = 3, "两党"
    """The trigram sides with both, as when the body and the use have the same phase. It counts for both parties."""
    NEITHER = 4, "非党"
    """The trigram sides with neither."""


class PartyBalance(MixEnum):
    """Which party has more members (体党多 or 用党多).

    《梅花易数》体用总诀: "体党多而体势盛，用党多则体势衰". It says nothing of equal parties, so the library does not
    decide between them and makes no judgment of good or bad fortune.
    """

    BODY = 1, "体党多"
    """The body's party has more members."""
    USE = 2, "用党多"
    """The use's party has more members."""
    EVEN = 3, "党数相当"
    """Both parties have the same number of members, at least one each. The book does not say which side is stronger."""
    NONE = 4, "无党"
    """Neither party has a member."""
