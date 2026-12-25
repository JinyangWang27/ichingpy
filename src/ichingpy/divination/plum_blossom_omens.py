from typing import Any, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ichingpy.enum.body_use_relation import BodyUseRelation
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.omen import OmenBearing, OmenForce, OmenKind
from ichingpy.enum.palace import Palace
from ichingpy.model.trigram import Trigram


def _palace(name: str) -> Palace:
    palace = next((p for p in Palace if p.label == name), None)
    if palace is None:
        raise ValueError(f"{name!r} is not the name of a trigram")
    return palace


class PlumBlossomOmen(BaseModel):
    """An outside omen (外应) met during a Plum Blossom (梅花易数) cast, as the one who casts reads it.

    《梅花易数》卷三 占卜十应诀: "外应者，外卦之应也。占卜之际，偶见外物之来者，即看其物属何卦。如火得离、水得坎之类……
    并看其卦与体卦生克比和之理，以决吉凶". Which trigram or phase a thing belongs to is the reader's call: the book's
    lists of images (`TrigramImage`) help, but the library does not choose. A colour has a phase only ("五色不论卦象").

    The bearing (向背), whether the omen moves (动静) and its force (真生真克) are recorded as observed. The book reads
    them so: what an approaching omen brings is still to come, and what a leaving one brings has passed (向背);
    "动而吉者，应吉之速；动而凶者，应凶之速；不动而应者，吉凶之末见也" (体用动静之诀; the Wikisource transcription has
    末, likely 未); a real thing acts in full, its form or colour only lightly, and a slight one a little
    (体用生克之诀). The library makes no judgment from them.

    With no omen, the chart is read from the hexagrams alone, as 静占 says:
    "凡占在静室，无所闻见，则无外卦，即不论外卦".
    """

    model_config = ConfigDict(frozen=True)

    phase: FivePhase
    """The phase of the omen."""
    trigram: str | None = None
    """The name of the trigram of the omen, such as 乾, if it has one. Its phase must be `phase`."""
    kind: OmenKind = OmenKind.OUTSIDE
    """What kind of omen it is."""
    thing: str = ""
    """What was met, such as 老人 or 炉火, for the record."""
    bearing: OmenBearing | None = None
    """Whether the omen comes toward the one who casts or goes away, or None if not observed."""
    moving: bool | None = None
    """Whether the omen moves (动), as a person carrying a thing or a horse, or is still (静), as a well or a rock, or
    None if not observed. 体用动静之诀: "器物本静，人持其器物而来，则动矣". It also says that the omens of a direction,
    the sky and the place are still ("方应之卦，天地地理之卦，应皆静"), but the library records what is given."""
    force: OmenForce | None = None
    """Whether the omen is the real thing, only its form or colour, or slight, or None if not assessed."""

    @model_validator(mode="after")
    def _check_phase(self) -> Self:
        if self.trigram is not None and (palace := _palace(self.trigram)).phase is not self.phase:
            raise ValueError(f"The phase of {self.trigram} is {palace.phase.label}, not {self.phase.label}")
        return self

    @classmethod
    def of(
        cls,
        trigram: Trigram | str,
        *,
        kind: OmenKind = OmenKind.OUTSIDE,
        thing: str = "",
        bearing: OmenBearing | None = None,
        moving: bool | None = None,
        force: OmenForce | None = None,
    ) -> Self:
        """Return an omen of a trigram, with the trigram's phase.

        Args:
            trigram (Trigram | str): The trigram, or its name such as "乾".
            kind (OmenKind): What kind of omen it is.
            thing (str): What was met.
            bearing (OmenBearing | None): Whether it approaches or leaves.
            moving (bool | None): Whether it moves.
            force (OmenForce | None): How strongly it acts.

        Raises:
            ValueError: If the name is not that of a trigram.
        """
        name = trigram.name if isinstance(trigram, Trigram) else trigram
        return cls(
            phase=_palace(name).phase,
            trigram=name,
            kind=kind,
            thing=thing,
            bearing=bearing,
            moving=moving,
            force=force,
        )

    def to_dict(self) -> dict[str, Any]:
        """Return the omen, ready for JSON."""
        return {
            "kind": self.kind.to_dict(),
            "thing": self.thing,
            "trigram": None if self.trigram is None else _palace(self.trigram).to_dict(),
            "phase": self.phase.to_dict(),
            "bearing": None if self.bearing is None else self.bearing.to_dict(),
            "moving": self.moving,
            "force": None if self.force is None else self.force.to_dict(),
        }


class PlumBlossomOmenReading(BaseModel):
    """An outside omen (外应) of a Plum Blossom chart and how its phase relates to the body (体卦).

    The book takes the omens as further use trigrams (卷二 体用: "又次看应卦，亦用也。此合内外之体用也"), so the
    relation has the same names as for the use trigram: 生体, 克体 and so on. 内外论 gives examples where the omen turns
    the plain reading round: gold and silver overcome a body of 震 or 巽 ("若震、巽为体，则金克木，反为不吉"), and a
    blade generates a body of 坎 ("若坎为体，则金生水，反为不凶"). The library gives the relation and makes no judgment.
    """

    model_config = ConfigDict(frozen=True)

    omen: PlumBlossomOmen
    """The omen as given."""
    relation: BodyUseRelation
    """How the omen's phase relates to the body: `GENERATES` (生体) means the omen generates the body."""

    def to_dict(self) -> dict[str, Any]:
        """Return the omen and its relation to the body, ready for JSON."""
        return {
            **self.omen.to_dict(),
            "relation": self.relation.to_dict(),
            "phase_relation": self.relation.phase_relation.to_dict(),
        }
