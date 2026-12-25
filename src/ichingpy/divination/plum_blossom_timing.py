from fractions import Fraction
from typing import Any

from pydantic import BaseModel, ConfigDict

from ichingpy.divination.plum_blossom_rules import TimingBranches
from ichingpy.enum.body_use_relation import BodyUseRelation
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.posture import Posture
from ichingpy.enum.stem import HeavenlyStem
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
_S = HeavenlyStem
PHASE_STEMS: dict[FivePhase, tuple[HeavenlyStem, HeavenlyStem]] = {
    FivePhase.WOOD: (_S.Jia, _S.Yi),
    FivePhase.FIRE: (_S.Bing, _S.Ding),
    FivePhase.EARTH: (_S.Wu, _S.Ji),
    FivePhase.METAL: (_S.Geng, _S.Xin),
    FivePhase.WATER: (_S.Ren, _S.Gui),
}
"""The stems of each phase, as 卷一 十天干 lists them: "甲乙东方木，丙丁南方火，戊己中央土，庚辛西方金，壬癸北方水"."""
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
"未申年月日时". These are the entries of 时序 that name the branches of the direction; 时序 also has other entries,
such as "辰戌丑未月" for 坤 and "土年月日时" for 艮, which go by phase and are not used here."""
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

    `stems` are the stems of the trigram's phase. 卷二 先天后天论 reads the timing of a cast that starts from numbers
    (先天) by the qi of a trigram, by stem as well as branch, and by the trigram's own branch too: "又先天之卦，定事应
    之期，则取之卦气，如乾、兑则应如庚、辛及申金之日，或坤为戌、亥之日时，兑为酉日时。如震、巽当应于甲、乙及支木之日，或
    震取卯，巽取辰之类". Its "坤为戌、亥" gives 乾's branches to 坤 and is probably an error of the text for 乾.

    `number` is the trigram's 先天 number, which 占卦诀 uses for the days a trigram that overcomes the body holds a good
    matter back: "便看克体卦气阻于几日，若乾克体，阻一日，兑克体，阻二日之类推之", and 万物赋 for the days of an
    outcome: "欲知应在何日，须观爻象值数。巽五日而坤八日，离三朝而坎六朝".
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
    stems: tuple[HeavenlyStem, ...]
    """The stems of the trigram's phase."""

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
            "stems": [stem.to_dict() for stem in self.stems],
        }


class PlumBlossomTiming(BaseModel):
    """The timing of the outcome (应期) of a Plum Blossom chart: the counts and the times the book reads it from.

    These are candidates, each with its rule, not a verdict. The library gives four of the book's ways:

    - The cast total (成卦之数) by what the one who casts is doing (端法, 老人有忧色占):
      "行则应速，以逐成卦之数，中分而取其半也。坐则事应迟，当倍其成卦之数而定之也。立则半迟半速，止以成卦之数定之可也".
      `cast_count` applies `Posture.factor`. 卷二 先天后天论 keeps this to a cast from a thing and its direction
      (后天): "后天则以卦数加时数，总之而分行卧坐立之迟速，以为事应之期", while a cast from numbers or the time (先天)
      takes the time from the qi of the trigrams: "先天之卦，定事应之期，则取之卦气". So `cast_count` is given only for
      a cast made by `PlumBlossomCaster.from_thing()`. 先天 casts that add the hour, such as 邻夜扣门借物占, get none.
      In 老人有忧色占 the total is 10 and the old man is met on the road, so "汝于五日内谨慎出入". The other examples
      give the total itself: 少年有喜色占 17 ("子于十七日内"), 牛哀鸣占 21 ("此牛二十一日内"), 鸡悲鸣占 10
      ("此鸡十日当烹") and 枯枝坠地占 10 ("此树十日当伐"), although in 枯枝坠地占 the one who casts was walking
      ("偶行至中途"). The book does not say how to halve an odd total, so `cast_count` can be a fraction.
    - The whole chart total (全卦之数), for lasting things (占卜克应之诀):
      "卦成，则于体用互变之中，视全卦之数，以为约定之期", and
      "远者，以全卦之数为年期；近者，以全卦之数为月期。又近者，以全卦为日期也". The book does not say how to count it.
      Its three houses (屋宅之占诀) fit the sum of the 先天 numbers of the six trigrams of the original, nuclear and
      transformed hexagrams, which counts the body twice: 井之升 29 ("盖二十九年者，全卦之成数也"), 丰之震 22
      ("二十二年复为火所焚") and 益之中孚 31 ("三十一年之后"). The five trigrams of 体用互变 alone give 24, 18 and 26,
      and the cast totals are 29, 27 and 44. 万物赋 may read 全卦 another way, by the two trigrams of the original
      hexagram ("应远，则全卦相同……假如天地否卦，上天一而下地八"), which does not fit the houses. For 乾为天 and 坤为地
      the nuclear hexagram follows `PlumBlossomRules.pure_nuclear`.
    - The qi of each trigram (卦气之日), in `qi`: the branches and stems of the days, months and years of the trigram
      that generates, overcomes or matches the body.
    - The stage of each trigram (`TimingStage`): the use at once, the nuclear trigrams in the middle, the transformed
      use at the end.

    Not given: the numbers of 时序 in 八卦万物属类 ("一四九年月日时" for 乾); the years of a phase that no trigram of
    the chart has, as in 丰之震: "虽不见坎，终是利水年"; and the joining of the 先天 and 后天 numbers for a far outcome
    in 先天后天论: "卦数时类，应近而不能决诸远者，必合先后之卦数取诀可也".

    The counts have no unit. The book counts days for what passes soon, months or years for what lasts:
    "老少、鸡牛之占，亦只可以日计也", "若永远之占，则以日为月，以月为年矣". For 观梅占 and 牡丹占, both "旦夕之事", it
    reads the time from the trigrams ("午时者，离明之象") and not from a count: "故以卦理推，则不必决其远日也". Choosing
    the unit and the reading is left to the reader, and the library makes no judgment of good or bad fortune.
    """

    model_config = ConfigDict(frozen=True)

    cast_total: int | None
    """The cast total (成卦之数), `PlumBlossomCast.total`, or None for a chart made from a hexagram."""
    posterior: bool
    """Whether the cast is a 后天 cast, from a thing and its direction (`PlumBlossomCast.is_posterior`), the only cast
    `cast_count` is given for."""
    posture: Posture | None
    """What the one who casts was doing, or None if not given."""
    whole_chart_total: int
    """The whole chart total (全卦之数): the sum of the 先天 numbers of the upper and lower trigrams of the original,
    nuclear and transformed hexagrams."""
    branch_basis: TimingBranches
    """How the branches of `qi` were chosen."""
    qi: tuple[PlumBlossomTimingQi, ...]
    """The body, the use, the body nuclear, the use nuclear and the transformed use, in this order, with the times of
    their qi."""

    @property
    def cast_count(self) -> Fraction | None:
        """The cast total times `Posture.factor`, or None without a cast total, for a 先天 cast, without a posture, or
        for a posture with no number in the book (走, 卧)."""
        factor = None if self.posture is None else self.posture.factor
        if self.cast_total is None or not self.posterior or factor is None:
            return None
        return self.cast_total * factor

    def with_relation(self, relation: BodyUseRelation) -> tuple[PlumBlossomTimingQi, ...]:
        """Return the trigrams other than the body that have a relation to the body, such as `GENERATES` (生体), in
        the order of `qi`."""
        return tuple(item for item in self.qi if item.relation is relation)

    def to_dict(self) -> dict[str, Any]:
        """Return the timing, ready for JSON. "cast_count" is a string such as "5" or "17/2", or None."""
        count = self.cast_count
        return {
            "cast_total": self.cast_total,
            "posterior": self.posterior,
            "posture": None if self.posture is None else self.posture.to_dict(),
            "cast_count": None if count is None else str(count),
            "whole_chart_total": self.whole_chart_total,
            "branch_basis": self.branch_basis.to_dict(),
            "qi": [item.to_dict() for item in self.qi],
        }
