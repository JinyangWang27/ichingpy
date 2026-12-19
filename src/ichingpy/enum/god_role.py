from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.mixed_enum import MixEnum


class GodRole(MixEnum):
    """The role of a line with respect to the useful god (用神).

    《增删卜易》用神元神忌神仇神章: "元神者，生用神之爻，即为元神。忌神者，克用神之爻也，即为忌神。仇神者，克制元神不能
    生用神，反生忌神而克害用神，即为仇神。假令金为用神，生金者土也，土为元神；克金者火也，火为忌神；克土生火者木也，
    木为仇神。" 元神 is also written 原神.
    """

    USEFUL = 1, "用神"
    """The line that stands for the matter asked about."""
    SOURCE = 2, "元神"
    """Its phase generates the useful god's phase."""
    TABOO = 3, "忌神"
    """Its phase overcomes the useful god's phase."""
    ENEMY = 4, "仇神"
    """Its phase overcomes the source (元神) and generates the taboo (忌神): the phase the useful god overcomes."""

    @classmethod
    def of(cls, phase: FivePhase, useful: FivePhase) -> "GodRole | None":
        """Return the role of a phase with respect to the useful god's phase, or None for the useful god's own phase
        and for the phase it generates.

        A line with the useful god's own phase is not always the useful god (for example when the useful god is the
        line of 世), so the caller decides which lines are `USEFUL`.
        """
        if phase == useful.generated_by:
            return cls.SOURCE
        if phase == useful.overcome_by:
            return cls.TABOO
        if phase == useful.overcomes:
            return cls.ENEMY
        return None
