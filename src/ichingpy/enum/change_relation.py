from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.mixed_enum import MixEnum


class ChangeRelation(MixEnum):
    """How the phase of a changed line (变爻) relates to the phase of its changing line (动爻).

    《增删卜易》动变生克冲合章: "夫变出之爻，能生克冲合本位之动爻，不能生克他爻，而他爻与本位之动爻，亦不能生克变爻。"
    The example there: "变爻之巳火能回头克本位之酉金。"
    """

    GENERATES = 1, "回头生"
    """The changed line generates the changing line (化生)."""
    OVERCOMES = 2, "回头克"
    """The changed line overcomes the changing line (化克)."""
    SAME = 3, "比和"
    """The two have the same phase."""
    GENERATED = 4, "我生"
    """The changing line generates the changed line."""
    OVERCOME = 5, "我克"
    """The changing line overcomes the changed line."""

    @classmethod
    def of(cls, phase: FivePhase, changed: FivePhase) -> "ChangeRelation":
        """Return the relation of a changed phase to the phase of its changing line."""
        if changed == phase:
            return cls.SAME
        if changed.generates == phase:
            return cls.GENERATES
        if changed.overcomes == phase:
            return cls.OVERCOMES
        if phase.generates == changed:
            return cls.GENERATED
        return cls.OVERCOME
