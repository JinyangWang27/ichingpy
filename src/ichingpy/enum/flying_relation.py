from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.mixed_enum import MixEnum


class FlyingRelation(MixEnum):
    """How the line above a hidden line (飞神) relates to the hidden line (伏神), by phase.

    《增删卜易》飞伏神章: "飞来生伏得长生……飞来克伏遭克害……伏去生飞，名泄气。"
    """

    FLYING_GENERATES = 1, "飞生伏"
    """The flying line generates the hidden line (飞来生伏得长生)."""
    FLYING_OVERCOMES = 2, "飞克伏"
    """The flying line overcomes the hidden line (飞来克伏遭克害)."""
    HIDDEN_GENERATES = 3, "伏生飞"
    """The hidden line generates the flying line: it is drained (伏去生飞，名泄气)."""
    HIDDEN_OVERCOMES = 4, "伏克飞"
    """The hidden line overcomes the flying line."""
    SAME = 5, "比和"
    """The two have the same phase."""

    @classmethod
    def of(cls, hidden: FivePhase, flying: FivePhase) -> "FlyingRelation":
        """Return the relation of a flying line's phase to the phase of the hidden line under it."""
        if hidden == flying:
            return cls.SAME
        if flying.generates == hidden:
            return cls.FLYING_GENERATES
        if flying.overcomes == hidden:
            return cls.FLYING_OVERCOMES
        if hidden.generates == flying:
            return cls.HIDDEN_GENERATES
        return cls.HIDDEN_OVERCOMES
