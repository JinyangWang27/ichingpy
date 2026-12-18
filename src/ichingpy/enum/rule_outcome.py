from ichingpy.enum.mixed_enum import MixEnum


class RuleOutcome(MixEnum):
    """What the cases of a chapter that apply to a line come to.

    《增删卜易》 lists cases on both sides (元神能生、不能生; 忌神能克、不能克; 伏神有用、终不得出) but does not say
    which case wins when cases on both sides apply. So the engine reports a conflict, and keeps it apart from a line
    that no case speaks of, unless a `RuleResolution` from the text or one of its examples settles it.
    """

    EFFECTIVE = 1, "有效"
    """Only cases that make the line able apply, or a `RuleResolution` settles a conflict this way."""
    INEFFECTIVE = 2, "无效"
    """Only cases that make the line unable apply, or a `RuleResolution` settles a conflict this way."""
    CONFLICT = 3, "规则冲突"
    """Cases on both sides apply, and nothing in the text settles them."""
    INSUFFICIENT = 4, "依据不足"
    """No case applies."""

    @property
    def is_able(self) -> bool | None:
        """True for `EFFECTIVE`, False for `INEFFECTIVE`, and None (不确定) otherwise."""
        return {RuleOutcome.EFFECTIVE: True, RuleOutcome.INEFFECTIVE: False}.get(self)


class RuleResolution(MixEnum):
    """A conflict between cases that the text or one of its examples (卦例) settles."""

    CONTINUOUS_GENERATION = 1, "元忌同动，接续相生"
    """A source (元神) and a taboo (忌神) both change: the taboo generates the source, which generates the useful god.
    The source is able and the taboo is unable, whatever else applies.

    《增删卜易》元神忌神衰旺章 lists "元神与忌神同动" as 能生 and "忌神与元神同动" as 不能克. Its example 巳月乙未日
    自占病得大过之鼎: "被未土忌神动而克水，幸得元神酉金亦动，忌神未土反生元神之酉金，金生亥水，接续相生", and it calls
    the source 有力 although the month overcomes it.
    """
    VOID_FLYING = 2, "空下伏神，易于引拔"
    """The flying line (飞神) above a hidden line is void, and the only case against the hidden line is 休囚无气: the
    hidden line comes out.

    《增删卜易》飞伏神章 quotes 《黄金策》 "空下伏神，易于引拔" on its example 酉月丙辰日占子病得地风升: "此卦午火子孙
    伏于丑土之下，丑土旬空，伏神易出，许午日子孙出现必愈。果于午日起床。" There 午火 is 休囚 and nothing supports it.
    """
