from ichingpy.enum.mixed_enum import MixEnum


class GodCondition(MixEnum):
    """A case of 《增删卜易》元神忌神衰旺章 that decides whether a source (元神) can generate the useful god, or a taboo
    (忌神) can overcome it.

    The chapter opens: "元神虽生用神，须要旺相，方能生得用神。" Its four lists:

    - 元神能生用神者: "元神旺相，或临日月，或得日月动爻生扶者，一也。元神动，化回头生，及化进神者，二也。元神长生、
      帝旺于日辰，三也。元神与忌神同动，四也。元神旺动，临空、化空，五也。"
    - 元神不能生用神者: "元神休囚不动，或动而休囚，又被伤克，一也。元神休囚，又逢旬空、月破，二也。元神休囚，动化退神，
      三也。元神衰而又绝，四也。元神入三墓，五也。元神休囚，动而化绝、化克、化破、化散，六也。"
    - 忌神能克用神者: "忌神旺相，或遇日月动爻生扶，或临日月，一也。忌神动，化回头生、化进神，二也。忌神旺动，临空、
      化空，三也。忌神长生帝旺于日辰，四也。忌神与仇神同动，五也。"
    - 忌神不能克用神者: "忌神休囚不动，动而休囚，被日月动爻克，一也。忌神静，临空破，二也。忌神入三墓，三也。忌神衰，
      动化退神，四也。忌神衰而又绝，五也。忌神动，化绝、化克、化破、化散，六也。忌神与元神同动，七也。"

    Weak (休囚, 衰) is decided as for 日破 (`SixLinesRules.strong` and `SixLinesRules.month_break_is_weak`). 无气 (no
    strength at all) is narrower; see `SixLinesDivinationEngine.has_qi`. The members with `enables` True make the line
    able to act, the others make it unable. When both kinds apply the text gives no order, so the result is a conflict
    (`RuleOutcome.CONFLICT`) unless a `RuleResolution` settles it.
    """

    STRONG = 1, "旺相或得生扶"
    """The line is strong in the month, has the day or month branch (临日月), or the day, the month or another changing
    line generates it or has its phase (生扶)."""
    CHANGES_INTO_SUPPORT = 2, "化回头生或化进神"
    """The line changes into a line that generates it (回头生) or into an advance (化进神)."""
    LONG_LIFE_OR_PEAK = 3, "长生帝旺于日辰"
    """The line's phase is at 长生 or 帝旺 on the day branch."""
    MOVES_WITH_TABOO = 4, "与忌神同动"
    """A source line changes together with a taboo line: the taboo generates the source (贪生忘克)."""
    MOVES_WITH_ENEMY = 5, "与仇神同动"
    """A taboo line changes together with an enemy (仇神) line, which generates it."""
    STRONG_MOVING_VOID = 6, "旺动临空化空"
    """The line is strong, changing, and void or changing into a void branch: it acts when the void ends."""
    WEAK_AND_HURT = 11, "休囚被伤克"
    """The line is weak, and the day, the month or another changing line overcomes it."""
    WEAK_VOID_OR_BROKEN = 12, "休囚逢空破"
    """A source line is weak, and void or broken by the month."""
    STATIC_VOID_OR_BROKEN = 13, "静临空破"
    """A taboo line is static, and void or broken by the month."""
    WEAK_CHANGES_INTO_RETREAT = 14, "衰动化退神"
    """The line is weak and changes into a retreat (化退神)."""
    WEAK_AND_EXTINCT = 15, "衰而又绝"
    """The line has no strength (无气, `SixLinesDivinationEngine.has_qi`) and its phase is at 绝 on the day branch.
    生旺墓绝章: "土爻虽绝于巳，必须休囚无气，又逢巳者，方谓之绝。\""""
    IN_TOMB = 16, "入三墓"
    """The line enters one of the three tombs: its phase is at 墓 on the day branch (日墓), at the branch of another
    changing line (动墓), or at the branch it changes into (化墓)."""
    CHANGES_INTO_RUIN = 17, "化绝化克化破"
    """The line changes into its 绝, into a line that overcomes it (回头克), or into a branch the month clashes (化破).
    A source line must also be weak."""
    MOVES_WITH_SOURCE = 18, "与元神同动"
    """A taboo line changes together with a source line: it generates the source instead (贪生忘克)."""
    CHANGES_INTO_SCATTER = 19, "化散"
    """The line changes into a branch that the day clashes (`SixLinesChartLine.change_day_clash`), and the clash
    scatters it. A source line must also be weak.

    The clash itself is a plain fact; whether it scatters is a judgment. 动散章: "旺相者，冲之不散；有气者，冲之不散；
    休囚者，间有冲散，亦千百中之一二耳。" So with `ScatterRule.WEAK` the changed line must have no strength (无气,
    `SixLinesDivinationEngine.has_qi`); `ScatterRule.EXCEPT_MONTH_BRANCH` scatters it unless it is the month branch, and
    `ScatterRule.NEVER` never does.
    """
    NOT_STRONG = 20, "元神不旺相"
    """A source line to which no case of 能生 applies: it is not strong and nothing supports it. 元神忌神衰旺章 opens:
    "元神虽生用神，须要旺相，方能生得用神。"
    """

    @property
    def enables(self) -> bool:
        """Whether the case makes the line able to act."""
        return self.value < 10
