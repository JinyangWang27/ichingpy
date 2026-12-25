from dataclasses import dataclass, field
from typing import Any

from ichingpy.divination.iching import load_iching_texts
from ichingpy.divination.plum_blossom_cast import PlumBlossomCast
from ichingpy.divination.plum_blossom_rules import PlumBlossomRules, PureNuclear
from ichingpy.enum.body_use_relation import BodyUseRelation
from ichingpy.enum.language import Language
from ichingpy.enum.line_status import LineStatus
from ichingpy.enum.trigram_position import TrigramPosition
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.line import Line
from ichingpy.model.trigram import Trigram

CHANGING = frozenset({LineStatus.CHANGING_YANG, LineStatus.CHANGING_YIN})


def hexagram_name(hexagram: Hexagram) -> str:
    """Return the Chinese name of a hexagram, such as 革."""
    name: str = load_iching_texts(Language.CHINESE)[str(tuple(line.value % 2 for line in hexagram.lines))]["name"]
    return name


def _trigram_at(hexagram: Hexagram, position: TrigramPosition) -> Trigram:
    return hexagram.outer if position is TrigramPosition.UPPER else hexagram.inner


def _hexagram_to_dict(hexagram: Hexagram) -> dict[str, Any]:
    return {
        "name": hexagram_name(hexagram),
        "lines": [line.status.to_dict() for line in hexagram.lines],
        "upper": hexagram.outer.to_dict(),
        "lower": hexagram.inner.to_dict(),
    }


def _trigram_to_dict(
    trigram: Trigram, position: TrigramPosition, relation: BodyUseRelation | None = None
) -> dict[str, Any]:
    result = {"position": position.to_dict(), "trigram": trigram.to_dict(), "phase": trigram.phase.to_dict()}
    if relation is not None:
        result["relation"] = relation.to_dict()
        result["phase_relation"] = relation.phase_relation.to_dict()
    return result


@dataclass(frozen=True)
class PlumBlossomChart:
    """A Plum Blossom chart (梅花易数排卦): the original, nuclear and transformed hexagrams (本互变), the body and use
    trigrams (体用), and how each of the other trigrams relates to the body (生克).

    The chart has exactly one moving line (动爻). The trigram with the moving line is the use trigram (用卦) and the
    other is the body trigram (体卦). The nuclear trigram on the body's side is the body nuclear (体互), the one on
    the use's side is the use nuclear (用互), and the trigram of the transformed hexagram on the use's side is the
    transformed use (变卦). The body does not change, so the transformed hexagram has the body on its other side.

    Only the line statuses and the rules are stored. The hexagrams and trigrams are derived from them, and each
    access creates new objects, so changing one does not change the chart. The strength of the trigrams by season
    (卦气), the trigrams that help each side (体党, 用党), the images (类象), outside omens (外应) and timing (应期)
    are not included.
    """

    statuses: tuple[LineStatus, ...]
    """The six lines of the original hexagram (本卦), starting from the bottom. Exactly one of them changes."""
    rules: PlumBlossomRules = field(default_factory=PlumBlossomRules)
    """The conventions where schools differ. Only `PlumBlossomRules.pure_nuclear` is used by the chart."""
    cast: PlumBlossomCast | None = None
    """The cast the chart was made from, or None for a chart made from a hexagram."""

    def __post_init__(self) -> None:
        if len(self.statuses) != 6:
            raise ValueError(f"A chart has six lines, not {len(self.statuses)}")
        moving = sum(status in CHANGING for status in self.statuses)
        if moving != 1:
            raise ValueError(f"Body and use (体用) need exactly one moving line, not {moving}")
        if self.cast is not None and tuple(line.status for line in self.cast.hexagram.lines) != self.statuses:
            raise ValueError("The lines of the chart are not those of its cast")

    @property
    def moving_line(self) -> int:
        """The moving line (动爻), from 1 at the bottom to 6 at the top."""
        return next(i for i, status in enumerate(self.statuses, start=1) if status in CHANGING)

    @property
    def use_position(self) -> TrigramPosition:
        """The position of the use trigram (用卦): the trigram with the moving line."""
        return TrigramPosition.of_line(self.moving_line)

    @property
    def body_position(self) -> TrigramPosition:
        """The position of the body trigram (体卦): the trigram without the moving line."""
        return self.use_position.other

    @property
    def original(self) -> Hexagram:
        """The original hexagram (本卦), with the moving line changing. Interpretations are not included."""
        lines = [Line(status=status) for status in self.statuses]
        return Hexagram(inner=Trigram(lines=lines[:3]), outer=Trigram(lines=lines[3:]))

    @property
    def transformed(self) -> Hexagram:
        """The transformed hexagram (变卦), with static lines."""
        return self.original.get_transformed()

    @property
    def nuclear_of_transformed(self) -> bool:
        """Whether the nuclear hexagram is that of the transformed hexagram: True for 乾为天 and 坤为地 under
        `PureNuclear.TRANSFORMED`."""
        pure = len({status.value % 2 for status in self.statuses}) == 1
        return pure and self.rules.pure_nuclear is PureNuclear.TRANSFORMED

    @property
    def nuclear(self) -> Hexagram:
        """The nuclear hexagram (互卦), with static lines: lines 2 to 4 below and 3 to 5 above.

        For 乾为天 and 坤为地 it is set by `PlumBlossomRules.pure_nuclear`, and by default it is the nuclear hexagram
        of the transformed hexagram (乾坤无互，互其变卦).
        """
        source = self.transformed if self.nuclear_of_transformed else self.original
        return source.get_nuclear()

    @property
    def body(self) -> Trigram:
        """The body trigram (体卦), the trigram of the original hexagram without the moving line."""
        return _trigram_at(self.original, self.body_position)

    @property
    def use(self) -> Trigram:
        """The use trigram (用卦), the trigram of the original hexagram with the moving line."""
        return _trigram_at(self.original, self.use_position)

    @property
    def body_nuclear(self) -> Trigram:
        """The body nuclear (体互), the trigram of the nuclear hexagram on the body's side."""
        return _trigram_at(self.nuclear, self.body_position)

    @property
    def use_nuclear(self) -> Trigram:
        """The use nuclear (用互), the trigram of the nuclear hexagram on the use's side."""
        return _trigram_at(self.nuclear, self.use_position)

    @property
    def transformed_use(self) -> Trigram:
        """The transformed use (变卦), the trigram of the transformed hexagram on the use's side."""
        return _trigram_at(self.transformed, self.use_position)

    @property
    def use_relation(self) -> BodyUseRelation:
        """How the use trigram relates to the body (用卦与体卦生克)."""
        return BodyUseRelation.of(self.body.phase, self.use.phase)

    @property
    def body_nuclear_relation(self) -> BodyUseRelation:
        """How the body nuclear relates to the body (体互与体卦生克)."""
        return BodyUseRelation.of(self.body.phase, self.body_nuclear.phase)

    @property
    def use_nuclear_relation(self) -> BodyUseRelation:
        """How the use nuclear relates to the body (用互与体卦生克)."""
        return BodyUseRelation.of(self.body.phase, self.use_nuclear.phase)

    @property
    def transformed_use_relation(self) -> BodyUseRelation:
        """How the transformed use relates to the body (变卦与体卦生克)."""
        return BodyUseRelation.of(self.body.phase, self.transformed_use.phase)

    def to_dict(self) -> dict[str, Any]:
        """Return the chart, ready for JSON.

        Returns:
            dict[str, Any]: The hexagrams have their name, lines from the bottom and trigrams. Each trigram after
                "body" has its "relation" to the body (比和, 生体, 体生, 克体 or 体克) and the "phase_relation" of its
                phase to the body's.
        """
        body_position, use_position = self.body_position, self.use_position
        return {
            "cast": None if self.cast is None else self.cast.to_dict(),
            "moving_line": self.moving_line,
            "original": _hexagram_to_dict(self.original),
            "nuclear": _hexagram_to_dict(self.nuclear),
            "nuclear_of_transformed": self.nuclear_of_transformed,
            "transformed": _hexagram_to_dict(self.transformed),
            "body": _trigram_to_dict(self.body, body_position),
            "use": _trigram_to_dict(self.use, use_position, self.use_relation),
            "body_nuclear": _trigram_to_dict(self.body_nuclear, body_position, self.body_nuclear_relation),
            "use_nuclear": _trigram_to_dict(self.use_nuclear, use_position, self.use_nuclear_relation),
            "transformed_use": _trigram_to_dict(self.transformed_use, use_position, self.transformed_use_relation),
        }
