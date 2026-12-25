from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.mixed_enum import MixEnum
from ichingpy.enum.phase_relation import PhaseRelation


class BodyUseRelation(MixEnum):
    """How the phase of a trigram relates to the phase of the body trigram (体卦) in Plum Blossom (梅花易数).

    These are the Plum Blossom names of the five PhaseRelation values, read from the other trigram: 用卦 生体 is the
    use trigram's phase generating the body's. `phase_relation` gives the general relation of the other phase to the
    body phase.

    In 《梅花易数》 the body trigram stands for the one who asks and the use trigram for the matter. The usual
    reading is that 用生体 and 体用比和 are good, 体克用 is good with effort, 体生用 is a loss and 用克体 is bad.
    This library gives the relation only and makes no such judgment.
    """

    SAME = 1, "比和"
    """The trigram has the same phase as the body (体用比和)."""
    GENERATES = 2, "生体"
    """The trigram generates the body (用生体)."""
    GENERATED_BY = 3, "体生"
    """The body generates the trigram (体生用)."""
    OVERCOMES = 4, "克体"
    """The trigram overcomes the body (用克体)."""
    OVERCOME_BY = 5, "体克"
    """The body overcomes the trigram (体克用)."""

    @property
    def phase_relation(self) -> PhaseRelation:
        """The relation of the other phase to the body phase."""
        return PhaseRelation[self.name]

    @classmethod
    def of(cls, body: FivePhase, other: FivePhase) -> "BodyUseRelation":
        """Return the relation of a phase to the phase of the body trigram.

        Args:
            body (FivePhase): The phase of the body trigram (体卦).
            other (FivePhase): The phase of the other trigram, such as the use trigram (用卦).
        """
        return cls[other.relation_to(body).name]
