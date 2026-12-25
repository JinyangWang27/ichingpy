from fractions import Fraction

from ichingpy.enum.mixed_enum import MixEnum


class Posture(MixEnum):
    """What the one who casts is doing at the time of a Plum Blossom (梅花易数) cast, which sets how soon the outcome
    comes (应期).

    《梅花易数》卷一 老人有忧色占 (端法占例): "又凡占卜，克应之期看自己之动静，以决事之迟速，故行则应速，以逐成卦之数，
    中分而取其半也。坐则事应迟，当倍其成卦之数而定之也。立则半迟半速，止以成卦之数定之可也。" 卷二 动静 adds two more:
    "坐则应迟，行则应速，走则愈速，卧则愈迟", with no number for them. `factor` gives the multiple of the cast total
    (成卦之数) where the book gives one. 卷二 先天后天论 applies it to a cast from a thing and its direction (后天,
    `PlumBlossomCaster.from_thing()`): "后天则以卦数加时数，总之而分行卧坐立之迟速，以为事应之期".
    """

    WALKING = 1, "行"
    """Walking: the outcome comes soon, in half the cast total ("中分而取其半")."""
    STANDING = 2, "立"
    """Standing: neither soon nor late, in the cast total itself ("止以成卦之数定之")."""
    SITTING = 3, "坐"
    """Sitting: the outcome comes late, in twice the cast total ("当倍其成卦之数")."""
    RUNNING = 4, "走"
    """Running: sooner still than walking ("走则愈速"). The book gives no number."""
    LYING = 5, "卧"
    """Lying down: later still than sitting ("卧则愈迟"). The book gives no number."""

    @property
    def factor(self) -> Fraction | None:
        """The multiple of the cast total: 1/2 for walking, 1 for standing, 2 for sitting, and None for running and
        lying down, for which the book gives no number."""
        return _FACTORS.get(self)


_FACTORS = {Posture.WALKING: Fraction(1, 2), Posture.STANDING: Fraction(1), Posture.SITTING: Fraction(2)}
