from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.mixed_enum import MixEnum

# 《增删卜易》进神退神章: "进神：亥化子，寅化卯，巳化午，申化酉，丑化辰，辰化未，未化戌，戌化丑。"
ADVANCES: frozenset[tuple[EarthlyBranch, EarthlyBranch]] = frozenset(
    (EarthlyBranch[a], EarthlyBranch[b])
    for a, b in (
        ("Hai", "Zi"),
        ("Yin", "Mao"),
        ("Si", "Wu"),
        ("Shen", "You"),
        ("Chou", "Chen"),
        ("Chen", "Wei"),
        ("Wei", "Xu"),
        ("Xu", "Chou"),
    )
)


class Progression(MixEnum):
    """Whether a changing line advances (化进神) or retreats (化退神).

    《增删卜易》进神退神章: "进退神者，爻之动而化也。进神：亥化子，寅化卯，巳化午，申化酉，丑化辰，辰化未，未化戌，
    戌化丑。退神：子化亥，卯化寅，午化巳，酉化申，辰化丑，未化辰，戌化未，丑化戌。"
    """

    ADVANCE = 1, "化进神"
    RETREAT = 2, "化退神"

    @classmethod
    def of(cls, branch: EarthlyBranch, changed: EarthlyBranch) -> "Progression | None":
        """Return the progression of a changing line into a changed line, or None."""
        if (branch, changed) in ADVANCES:
            return cls.ADVANCE
        if (changed, branch) in ADVANCES:
            return cls.RETREAT
        return None
