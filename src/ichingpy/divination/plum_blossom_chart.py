from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ConfigDict

from ichingpy.calendar import get_sexagenary_year_month
from ichingpy.divination.iching import load_iching_texts
from ichingpy.divination.plum_blossom_cast import PlumBlossomCast
from ichingpy.divination.plum_blossom_images import TrigramImage
from ichingpy.divination.plum_blossom_omens import PlumBlossomOmen, PlumBlossomOmenReading
from ichingpy.divination.plum_blossom_rules import (
    DecliningSeason,
    MonthBasis,
    PlumBlossomRules,
    PureNuclear,
)
from ichingpy.divination.plum_blossom_timing import (
    PHASE_STEMS,
    TIMING_STAGES,
    PlumBlossomTiming,
    PlumBlossomTimingQi,
    qi_branches,
)
from ichingpy.enum.body_use_relation import BodyUseRelation
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.cast_method import CastMethod
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.language import Language
from ichingpy.enum.line_status import LineStatus
from ichingpy.enum.party import PartyBalance, PartySide
from ichingpy.enum.phase_relation import PhaseRelation
from ichingpy.enum.posture import Posture
from ichingpy.enum.seasonal_strength import SeasonalStrength
from ichingpy.enum.seasonal_vigor import SeasonalVigor
from ichingpy.enum.support import SupportSide
from ichingpy.enum.trigram_position import TrigramPosition
from ichingpy.enum.trigram_role import TrigramRole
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


def season_month(cast: PlumBlossomCast | None, rules: PlumBlossomRules) -> EarthlyBranch | None:
    """Return the month branch that sets the strength of the trigrams by season (卦气) of a cast, by
    `PlumBlossomRules.month_basis`.

    Args:
        cast (PlumBlossomCast | None): The cast.
        rules (PlumBlossomRules): The conventions where schools differ.

    Returns:
        EarthlyBranch | None: For a time cast, the branch of its lunar month (正月 is 寅) or, with
            `MonthBasis.SOLAR_TERM`, the month branch of its moment. None for a cast that is not a time cast, for no
            cast, and for a cast from a lunar date with `MonthBasis.SOLAR_TERM`, since it has no moment.
    """
    if cast is None or cast.method is not CastMethod.TIME:
        return None
    if rules.month_basis is MonthBasis.LUNAR_MONTH:
        return EarthlyBranch((cast.numbers[1] + 1) % 12 + 1)
    if cast.moment is None:
        return None
    return EarthlyBranch(get_sexagenary_year_month(cast.moment)[1])


class PlumBlossomSeasonalQi(BaseModel):
    """The strength of one trigram of a Plum Blossom chart by the month of the cast (卦气旺衰)."""

    model_config = ConfigDict(frozen=True)

    role: TrigramRole
    """Which trigram of the chart it is."""
    trigram: str
    """The name of the trigram, such as 兑."""
    phase: FivePhase
    """The phase of the trigram."""
    strength: SeasonalStrength
    """The strength of the phase in the month (旺相休囚死), as for six lines."""
    vigor: SeasonalVigor
    """Whether the book calls the trigram flourishing (盛) or declining (衰) in the month."""

    def to_dict(self) -> dict[str, Any]:
        """Return the strength, ready for JSON."""
        return {
            "role": self.role.to_dict(),
            "trigram": self.trigram,
            "phase": self.phase.to_dict(),
            "strength": self.strength.to_dict(),
            "vigor": self.vigor.to_dict(),
        }


class PlumBlossomPartyMember(BaseModel):
    """A nuclear or transformed trigram of a Plum Blossom chart and the party it takes (体党, 用党)."""

    model_config = ConfigDict(frozen=True)

    role: TrigramRole
    """Which trigram of the chart it is: the body nuclear, the use nuclear or the transformed use."""
    trigram: str
    """The name of the trigram, such as 乾."""
    phase: FivePhase
    """The phase of the trigram."""
    body_relation: PhaseRelation
    """How the trigram's phase relates to the body's: `GENERATES` means the trigram generates the body."""
    use_relation: PhaseRelation
    """How the trigram's phase relates to the use's: `GENERATES` means the trigram generates the use."""
    side: PartySide
    """The party the trigram takes: the body's when it has the body's phase, the use's when it has the use's."""

    def to_dict(self) -> dict[str, Any]:
        """Return the member, ready for JSON."""
        return {
            "role": self.role.to_dict(),
            "trigram": self.trigram,
            "phase": self.phase.to_dict(),
            "body_relation": self.body_relation.to_dict(),
            "use_relation": self.use_relation.to_dict(),
            "side": self.side.to_dict(),
        }


class PlumBlossomParties(BaseModel):
    """The parties of the body and the use (体党, 用党) of a Plum Blossom chart.

    《梅花易数》体用总诀: "体党多而体势盛，用党多则体势衰。如卦体是金，而互变皆金，则是体之党多。
    如用卦是金，而互变皆金，则是用之党多". The members are the body nuclear, the use nuclear and the transformed use.

    Only a trigram of the same phase belongs to a party. A trigram that generates the body or the use is
    support (生体, 生用), given separately by `PlumBlossomChart.support`. Each member records its relations to the
    body and the use, so the result can be checked. A member of both parties counts for both. When the body and the
    use have the same phase, every member of one party is a member of the other, so the parties are always even or
    empty. The book gives no rule for even parties, and the library makes no judgment of good or bad fortune.
    """

    model_config = ConfigDict(frozen=True)

    members: tuple[PlumBlossomPartyMember, ...]
    """The body nuclear, the use nuclear and the transformed use, in this order."""

    @property
    def body_party(self) -> tuple[TrigramRole, ...]:
        """The trigrams in the body's party (体党)."""
        return tuple(m.role for m in self.members if m.side in (PartySide.BODY, PartySide.BOTH))

    @property
    def use_party(self) -> tuple[TrigramRole, ...]:
        """The trigrams in the use's party (用党)."""
        return tuple(m.role for m in self.members if m.side in (PartySide.USE, PartySide.BOTH))

    @property
    def balance(self) -> PartyBalance:
        """Which party has more members, `PartyBalance.EVEN` when both have the same number and `PartyBalance.NONE`
        when neither has any."""
        body, use = len(self.body_party), len(self.use_party)
        if body > use:
            return PartyBalance.BODY
        if use > body:
            return PartyBalance.USE
        return PartyBalance.EVEN if body else PartyBalance.NONE

    def to_dict(self) -> dict[str, Any]:
        """Return the parties, ready for JSON."""
        return {
            "members": [member.to_dict() for member in self.members],
            "body_party": [role.to_dict() for role in self.body_party],
            "use_party": [role.to_dict() for role in self.use_party],
            "balance": self.balance.to_dict(),
        }


class PlumBlossomSupportMember(BaseModel):
    """A nuclear or transformed trigram of a Plum Blossom chart and the side it generates (生体, 生用)."""

    model_config = ConfigDict(frozen=True)

    role: TrigramRole
    """Which trigram of the chart it is: the body nuclear, the use nuclear or the transformed use."""
    trigram: str
    """The name of the trigram, such as 巽."""
    phase: FivePhase
    """The phase of the trigram."""
    side: SupportSide
    """The side the trigram's phase generates: the body (生体), the use (生用), both or neither."""

    def to_dict(self) -> dict[str, Any]:
        """Return the member, ready for JSON."""
        return {
            "role": self.role.to_dict(),
            "trigram": self.trigram,
            "phase": self.phase.to_dict(),
            "side": self.side.to_dict(),
        }


class PlumBlossomSupport(BaseModel):
    """The support of the body and the use (生体, 生用) in a Plum Blossom chart: which nuclear or transformed trigrams
    generate the body (生体) and which generate the use (生用).

    Support is not a party (党), which 体用总诀 limits to the same phase, and a trigram can be both: in 西林寺牌额占 the
    use nuclear 坤 has the phase of the use 艮 and also generates the body 兑 ("用互俱生体"). The book reads support on
    its own. In 观梅占 the use nuclear 巽木 strengthens the use that overcomes the body
    ("互中巽木，复生离火，则克体之卦气盛"; the Wikisource transcription has 复三起离火) and the transformed use helps
    the body ("变为艮土，兑金得生"). In 少年有喜色占 it has "离为体，互变俱生之", and in 牡丹占 and 老人有忧色占,
    where nothing generates the body, "卦中无生意" and "并无生气".

    The use trigram itself is not a member: how it relates to the body is `PlumBlossomChart.use_relation`. The book
    gives no rule for weighing the support of the body against that of the use, so the result has no balance, and the
    library makes no judgment of good or bad fortune.
    """

    model_config = ConfigDict(frozen=True)

    members: tuple[PlumBlossomSupportMember, ...]
    """The body nuclear, the use nuclear and the transformed use, in this order."""

    @property
    def body_support(self) -> tuple[TrigramRole, ...]:
        """The trigrams that generate the body (生体)."""
        return tuple(m.role for m in self.members if m.side in (SupportSide.BODY, SupportSide.BOTH))

    @property
    def use_support(self) -> tuple[TrigramRole, ...]:
        """The trigrams that generate the use (生用)."""
        return tuple(m.role for m in self.members if m.side in (SupportSide.USE, SupportSide.BOTH))

    def to_dict(self) -> dict[str, Any]:
        """Return the support, ready for JSON."""
        return {
            "members": [member.to_dict() for member in self.members],
            "body_support": [role.to_dict() for role in self.body_support],
            "use_support": [role.to_dict() for role in self.use_support],
        }


_PARTY_SIDES = {
    (True, True): PartySide.BOTH,
    (True, False): PartySide.BODY,
    (False, True): PartySide.USE,
    (False, False): PartySide.NEITHER,
}
_SUPPORT_SIDES = {
    (True, True): SupportSide.BOTH,
    (True, False): SupportSide.BODY,
    (False, True): SupportSide.USE,
    (False, False): SupportSide.NEITHER,
}


def _vigor(strength: SeasonalStrength, declining: DecliningSeason) -> SeasonalVigor:
    if strength is SeasonalStrength.PROSPEROUS:
        return SeasonalVigor.FLOURISHING
    declining_strength = (
        SeasonalStrength.DEAD if declining is DecliningSeason.OVERCOME_BY_SEASON else SeasonalStrength.RESTING
    )
    return SeasonalVigor.DECLINING if strength is declining_strength else SeasonalVigor.NEITHER


@dataclass(frozen=True)
class PlumBlossomChart:
    """A Plum Blossom chart (梅花易数排卦): the original, nuclear and transformed hexagrams (本互变), the body and use
    trigrams (体用), and how each of the other trigrams relates to the body (生克).

    The chart has exactly one moving line (动爻). The trigram with the moving line is the use trigram (用卦) and the
    other is the body trigram (体卦). The nuclear trigram on the body's side is the body nuclear (体互), the one on
    the use's side is the use nuclear (用互), and the trigram of the transformed hexagram on the use's side is the
    transformed use (变卦). The body does not change, so the transformed hexagram has the body on its other side.

    With a month, the chart also gives the strength of each trigram by season (卦气旺衰). The parties of the body and
    the use (体党, 用党) and their support (生体, 生用) need no month. These are explainable facts: the chart makes no
    judgment of good or bad fortune.

    Outside omens (外应) met during the cast can be given: `omen_readings` gives how each relates to the body.
    `timing` gives the counts and the times the book reads the timing of the outcome (应期) from, with the posture of
    the one who casts if given.

    Only the line statuses, the rules, the month, the omens and the posture are stored. The hexagrams and trigrams are
    derived from them, and each access creates new objects, so changing one does not change the chart. `images` gives
    the images of the five trigrams (类象) as the book lists them, without choosing one.
    """

    statuses: tuple[LineStatus, ...]
    """The six lines of the original hexagram (本卦), starting from the bottom. Exactly one of them changes."""
    rules: PlumBlossomRules = field(default_factory=PlumBlossomRules)
    """The conventions where schools differ. The chart uses `PlumBlossomRules.pure_nuclear`,
    `PlumBlossomRules.declining_season` and `PlumBlossomRules.timing_branches`."""
    cast: PlumBlossomCast | None = None
    """The cast the chart was made from, or None for a chart made from a hexagram."""
    month: EarthlyBranch | None = None
    """The month branch that sets the strength by season (卦气), or None for no month. `PlumBlossomDivinationEngine`
    takes it from a time cast by `PlumBlossomRules.month_basis` unless a month is given."""
    omens: tuple[PlumBlossomOmen, ...] = ()
    """The outside omens (外应) met during the cast, in the order given."""
    posture: Posture | None = None
    """What the one who casts was doing (行, 立, 坐 and so on), for the timing of the outcome, or None if not given."""

    def __post_init__(self) -> None:
        if len(self.statuses) != 6:
            raise ValueError(f"A chart has six lines, not {len(self.statuses)}")
        moving = sum(status in CHANGING for status in self.statuses)
        if moving != 1:
            raise ValueError(f"Body and use (体用) need exactly one moving line, not {moving}")
        if self.cast is not None and tuple(line.status for line in self.cast.hexagram.lines) != self.statuses:
            raise ValueError("The lines of the chart are not those of its cast")
        omens = tuple(self.omens)
        if not all(isinstance(omen, PlumBlossomOmen) for omen in omens):
            raise TypeError("The omens must be PlumBlossomOmen objects")
        object.__setattr__(self, "omens", omens)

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

    def _trigrams(self) -> tuple[tuple[TrigramRole, Trigram], ...]:
        return (
            (TrigramRole.BODY, self.body),
            (TrigramRole.USE, self.use),
            (TrigramRole.BODY_NUCLEAR, self.body_nuclear),
            (TrigramRole.USE_NUCLEAR, self.use_nuclear),
            (TrigramRole.TRANSFORMED_USE, self.transformed_use),
        )

    @property
    def seasonal_qi(self) -> tuple[PlumBlossomSeasonalQi, ...] | None:
        """The strength by season (卦气旺衰) of the body, the use, the body nuclear, the use nuclear and the transformed
        use, in this order, or None without a month.

        《梅花易数》体用总诀: "体之卦气，宜盛不宜衰". The month's phase is that of its branch, so 辰, 未, 戌 and 丑 are
        the earth months (四季之月). Each trigram has its strength (旺相休囚死) and whether the book calls it 盛 or 衰,
        by `PlumBlossomRules.declining_season`.
        """
        if self.month is None:
            return None
        month_phase = self.month.phase
        result = []
        for role, trigram in self._trigrams():
            strength = trigram.phase.seasonal_strength(month_phase)
            qi = PlumBlossomSeasonalQi(
                role=role,
                trigram=trigram.name,
                phase=trigram.phase,
                strength=strength,
                vigor=_vigor(strength, self.rules.declining_season),
            )
            result.append(qi)
        return tuple(result)

    @property
    def parties(self) -> PlumBlossomParties:
        """The parties of the body and the use (体党, 用党): the nuclear and transformed trigrams of the same phase."""
        body, use = self.body.phase, self.use.phase
        members = []
        for role, trigram in self._trigrams()[2:]:
            phase = trigram.phase
            member = PlumBlossomPartyMember(
                role=role,
                trigram=trigram.name,
                phase=phase,
                body_relation=phase.relation_to(body),
                use_relation=phase.relation_to(use),
                side=_PARTY_SIDES[(phase is body, phase is use)],
            )
            members.append(member)
        return PlumBlossomParties(members=tuple(members))

    @property
    def support(self) -> PlumBlossomSupport:
        """The support of the body and the use: the nuclear and transformed trigrams whose phase generates the body
        (生体) or the use (生用)."""
        body, use = self.body.phase, self.use.phase
        members = []
        for role, trigram in self._trigrams()[2:]:
            phase = trigram.phase
            member = PlumBlossomSupportMember(
                role=role,
                trigram=trigram.name,
                phase=phase,
                side=_SUPPORT_SIDES[(phase.generates is body, phase.generates is use)],
            )
            members.append(member)
        return PlumBlossomSupport(members=tuple(members))

    @property
    def images(self) -> dict[TrigramRole, TrigramImage]:
        """The images (类象) of the body, the use, the body nuclear, the use nuclear and the transformed use, in this
        order, as 《梅花易数》 lists them for each trigram.

        In 观梅占 the book takes 兑为少女 from the body and 巽为股 from the use nuclear. Which image fits a question is
        not decided here: the chart lists them all.
        """
        return {role: TrigramImage.of(trigram) for role, trigram in self._trigrams()}

    @property
    def omen_readings(self) -> tuple[PlumBlossomOmenReading, ...]:
        """The outside omens (外应) and how the phase of each relates to the body, in the order given."""
        body = self.body.phase
        return tuple(
            PlumBlossomOmenReading(omen=omen, relation=BodyUseRelation.of(body, omen.phase)) for omen in self.omens
        )

    @property
    def whole_chart_total(self) -> int:
        """The whole chart total (全卦之数): the sum of the 先天 numbers of the upper and lower trigrams of the
        original, nuclear and transformed hexagrams. See `PlumBlossomTiming`."""
        hexagrams = (self.original, self.nuclear, self.transformed)
        return sum(h.outer.pre_trigram_number + h.inner.pre_trigram_number for h in hexagrams)

    @property
    def timing(self) -> PlumBlossomTiming:
        """The timing of the outcome (应期): the cast total by posture, the whole chart total and the times of the qi
        of each trigram, by `PlumBlossomRules.timing_branches`."""
        basis = self.rules.timing_branches
        qi = []
        for role, trigram in self._trigrams():
            is_body = role is TrigramRole.BODY
            item = PlumBlossomTimingQi(
                role=role,
                trigram=trigram.name,
                phase=trigram.phase,
                number=trigram.pre_trigram_number,
                relation=None if is_body else BodyUseRelation.of(self.body.phase, trigram.phase),
                stage=TIMING_STAGES.get(role),
                branches=qi_branches(trigram, basis),
                stems=PHASE_STEMS[trigram.phase],
            )
            qi.append(item)
        return PlumBlossomTiming(
            cast_total=None if self.cast is None else self.cast.total,
            posterior=self.cast is not None and self.cast.is_posterior,
            posture=self.posture,
            whole_chart_total=self.whole_chart_total,
            branch_basis=basis,
            qi=tuple(qi),
        )

    def to_dict(self, *, images: bool = False) -> dict[str, Any]:
        """Return the chart, ready for JSON.

        Args:
            images (bool): Whether to add "images", the images of the five trigrams by role. They are long, so they
                are left out by default.

        Returns:
            dict[str, Any]: The hexagrams have their name, lines from the bottom and trigrams. Each trigram after
                "body" has its "relation" to the body (比和, 生体, 体生, 克体 or 体克) and the "phase_relation" of its
                phase to the body's. "month" is the month branch or None, "seasonal_qi" the strength of each trigram by
                season or None without a month, "parties" the parties of the body and the use, and "support" the
                trigrams that generate the body or the use, "omens" the outside omens with their relation to the
                body, and "timing" the timing of the outcome. With `images`, "images" lists each role with the images
                of its trigram.
        """
        body_position, use_position = self.body_position, self.use_position
        result: dict[str, Any] = {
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
            "month": None if self.month is None else self.month.to_dict(),
            "seasonal_qi": None if (qi := self.seasonal_qi) is None else [item.to_dict() for item in qi],
            "parties": self.parties.to_dict(),
            "support": self.support.to_dict(),
            "omens": [reading.to_dict() for reading in self.omen_readings],
            "timing": self.timing.to_dict(),
        }
        if images:
            result["images"] = [{"role": role.to_dict(), **image.to_dict()} for role, image in self.images.items()]
        return result
