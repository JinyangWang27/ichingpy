from ichingpy.enum.mixed_enum import MixEnum


class PhaseRelation(MixEnum):
    """How one FivePhase (五行) relates to another: 比和, 我生, 生我, 我克 or 克我.

    Read `a.relation_to(b)` as "a ... b". For example, `FivePhase.WOOD.relation_to(FivePhase.FIRE)` is `GENERATES`
    (木生火), and `FivePhase.FIRE.relation_to(FivePhase.WOOD)` is `GENERATED_BY`.
    """

    SAME = 1, "比和"
    """The two have the same phase."""
    GENERATES = 2, "我生"
    """This phase generates the other."""
    GENERATED_BY = 3, "生我"
    """The other phase generates this one."""
    OVERCOMES = 4, "我克"
    """This phase overcomes the other."""
    OVERCOME_BY = 5, "克我"
    """The other phase overcomes this one."""
