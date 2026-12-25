from fractions import Fraction
from typing import Any

from pydantic import BaseModel, ConfigDict

from ichingpy.divination.plum_blossom_rules import TimingBranches
from ichingpy.enum.body_use_relation import BodyUseRelation
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.posture import Posture
from ichingpy.enum.timing_stage import TimingStage
from ichingpy.enum.trigram_role import TrigramRole
from ichingpy.model.trigram import Trigram

_B = EarthlyBranch
PHASE_BRANCHES: dict[FivePhase, tuple[EarthlyBranch, ...]] = {
    FivePhase.WOOD: (_B.Yin, _B.Mao),
    FivePhase.FIRE: (_B.Si, _B.Wu),
    FivePhase.METAL: (_B.Shen, _B.You),
    FivePhase.WATER: (_B.Hai, _B.Zi),
    FivePhase.EARTH: (_B.Chen, _B.Xu, _B.Chou, _B.Wei),
}
"""The branches of each phase, in the book's order: "寅卯木、巳午火、申酉金、亥子水、辰戌丑未土"."""
TRIGRAM_BRANCHES: dict[str, tuple[EarthlyBranch, ...]] = {
    "乾": (_B.Xu, _B.Hai),
    "兑": (_B.You,),
    "离": (_B.Wu,),
    "震": (_B.Mao,),
    "巽": (_B.Chen, _B.Si),
    "坎": (_B.Zi,),
    "艮": (_B.Chou, _B.Yin),
    "坤": (_B.Wei, _B.Shen),
}
"""The branches of each trigram's direction (后天方位), as 时序 in 八卦万物属类 lists them: 乾 "戌亥年月日时", 兑
"酉年月日时", 离 "午火年月日时", 震 "卯年月日时", 巽 "辰巳月日时", 坎 "子年月日时", 艮 "十二月丑寅年月日时", 坤
"未申年月日时"."""
TIMING_STAGES: dict[TrigramRole, TimingStage] = {
    TrigramRole.USE: TimingStage.IMMEDIATE,
    TrigramRole.BODY_NUCLEAR: TimingStage.MIDDLE,
    TrigramRole.USE_NUCLEAR: TimingStage.MIDDLE,
    TrigramRole.TRANSFORMED_USE: TimingStage.FINAL,
}


def qi_branches(trigram: Trigram, basis: TimingBranches) -> tuple[EarthlyBranch, ...]:
    """Return the branches of the days, months and years of a trigram's qi (卦气之日) by `TimingBranches`."""
    if basis is TimingBranches.BY_PHASE:
        return PHASE_BRANCHES[trigram.phase]
    return TRIGRAM_BRANCHES[trigram.name]


class PlumBlossomTimingQi(BaseModel):
    """A trigram of a Plum Blossom chart and the times of its qi (卦气之日), for the timing of the outcome (应期).

    《梅花易数》 reads the time of an outcome by the qi of the trigram that brings it. 占卦诀:
    "看卦中有生体之卦，则事应于生体卦气之日；有克体之卦，则事败于克体卦气之日". 占卜克应之诀:
    "若吉凶之期，但以生体及比和之年月为吉期，克体之年月为不吉之期也". The other relations have times too: 屋宅之占诀
    reads the use 离 that the body 震 generates (体生用) as "用火泄体之气，破耗资财。每遇火年月日，主见此事", and the
    body's own qi as a good time: "寅卯年当大快意，比和之气也", "亦逢寅、卯，为体卦得局之时也".

    `number` is the trigram's 先天 number, which 占卦诀 uses for the days a trigram that overcomes the body holds a good
    matter back: "便看克体卦气阻于几日，若乾克体，阻一日，兑克体，阻二日之类推之".
    """

    model_config = ConfigDict(frozen=True)

    role: TrigramRole
    """Which trigram of the chart it is."""
    trigram: str
    """The name of the trigram, such as 坎."""
    phase: FivePhase
    """The phase of the trigram."""
    number: int
    """The 先天 number of the trigram (乾1 兑2 离3 震4 巽5 坎6 艮7 坤8)."""
    relation: BodyUseRelation | None
    """How the trigram relates to the body, or None for the body itself."""
    stage: TimingStage | None
    """When in the course of the matter the trigram comes into effect, or None for the body."""
    branches: tuple[EarthlyBranch, ...]
    """The branches of the days, months and years of the trigram's qi, by `PlumBlossomRules.timing_branches`."""

    def to_dict(self) -> dict[str, Any]:
        """Return the trigram and the times of its qi, ready for JSON."""
        return {
            "role": self.role.to_dict(),
            "trigram": self.trigram,
            "phase": self.phase.to_dict(),
            "number": self.number,
            "relation": None if self.relation is None else self.relation.to_dict(),
            "stage": None if self.stage is None else self.stage.to_dict(),
            "branches": [branch.to_dict() for branch in self.branches],
        }


class PlumBlossomTiming(BaseModel):
    """The timing of the outcome (应期) of a Plum Blossom chart: the counts and the times the book reads it from.

    These are candidates, each with its rule, not a verdict. The book has four ways:

    - The cast total (成卦之数) by what the one who casts is doing (端法, 老人有忧色占):
      "行则应速，以逐成卦之数，中分而取其半也。坐则事应迟，当倍其成卦之数而定之也。立则半迟半速，止以成卦之数定之可也".
      `cast_count` applies `Posture.factor`. In 老人有忧色占 the total is 10 and the old man is met on the road, so
      "汝于五日内谨慎出入". The other examples give the total itself: 少年有喜色占 17 ("子于十七日内"), 牛哀鸣占 21
      ("此牛二十一日内"), 鸡悲鸣占 10 ("此鸡十日当烹") and 枯枝坠地占 10 ("此树十日当伐"), although in 枯枝坠地占 the
      one who casts was walking ("偶行至中途"). The book does not say how to halve an odd total, so `cast_count` can be
      a fraction.
    - The whole chart total (全卦之数), for lasting things (占卜克应之诀):
      "远者，以全卦之数为年期；近者，以全卦之数为月期。又近者，以全卦为日期也". The book does not define it, but its
      three houses (屋宅之占诀) fit the sum of the 先天 numbers of the six trigrams of the original, nuclear and
      transformed hexagrams: 井之升 29 ("盖二十九年者，全卦之成数也"), 丰之震 22 ("二十二年复为火所焚") and 益之中孚 31
      ("三十一年之后").
    - The qi of each trigram (卦气之日), in `qi`: the branches of the days, months and years of the trigram that
      generates, overcomes or matches the body.
    - The stage of each trigram (`TimingStage`): the use at once, the nuclear trigrams in the middle, the transformed
      use at the end.

    The counts have no unit. The book counts days for what passes soon, months or years for what lasts:
    "老少、鸡牛之占，亦只可以日计也", "若永远之占，则以日为月，以月为年矣". For 观梅占 and 牡丹占, both "旦夕之事", it
    reads the time from the trigrams ("午时者，离明之象") and not from a count: "故以卦理推，则不必决其远日也". Choosing
    the unit and the reading is left to the reader, and the library makes no judgment of good or bad fortune.
    """

    model_config = ConfigDict(frozen=True)

    cast_total: int | None
    """The cast total (成卦之数), `PlumBlossomCast.total`, or None for a chart made from a hexagram."""
    posture: Posture | None
    """What the one who casts was doing, or None if not given."""
    cast_count: Fraction | None
    """The cast total times `Posture.factor`, or None without a cast total, without a posture, or for a posture with
    no number in the book (走, 卧)."""
    whole_chart_total: int
    """The whole chart total (全卦之数): the sum of the 先天 numbers of the upper and lower trigrams of the original,
    nuclear and transformed hexagrams."""
    branch_basis: TimingBranches
    """How the branches of `qi` were chosen."""
    qi: tuple[PlumBlossomTimingQi, ...]
    """The body, the use, the body nuclear, the use nuclear and the transformed use, in this order, with the times of
    their qi."""

    def with_relation(self, relation: BodyUseRelation) -> tuple[PlumBlossomTimingQi, ...]:
        """Return the trigrams other than the body that have a relation to the body, such as `GENERATES` (生体), in
        the order of `qi`."""
        return tuple(item for item in self.qi if item.relation is relation)

    def to_dict(self) -> dict[str, Any]:
        """Return the timing, ready for JSON. A fractional count is given as a string such as "17/2"."""
        count = self.cast_count
        return {
            "cast_total": self.cast_total,
            "posture": None if self.posture is None else self.posture.to_dict(),
            "cast_count": None if count is None else (int(count) if count.denominator == 1 else str(count)),
            "whole_chart_total": self.whole_chart_total,
            "branch_basis": self.branch_basis.to_dict(),
            "qi": [item.to_dict() for item in self.qi],
        }
