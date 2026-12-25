from ichingpy.enum.mixed_enum import MixEnum


class TrigramRole(MixEnum):
    """The five trigrams of a Plum Blossom chart (梅花易数): the body, the use, the two nuclear trigrams and the
    transformed use."""

    BODY = 1, "体卦"
    """The trigram of the original hexagram without the moving line."""
    USE = 2, "用卦"
    """The trigram of the original hexagram with the moving line."""
    BODY_NUCLEAR = 3, "体互"
    """The trigram of the nuclear hexagram on the body's side."""
    USE_NUCLEAR = 4, "用互"
    """The trigram of the nuclear hexagram on the use's side."""
    TRANSFORMED_USE = 5, "变卦"
    """The trigram of the transformed hexagram on the use's side."""
