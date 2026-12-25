from pydantic import BaseModel, ConfigDict, Field

from ichingpy.enum.growth_stage import GrowthStage
from ichingpy.enum.mixed_enum import MixEnum
from ichingpy.enum.seasonal_strength import SeasonalStrength


class VoidDayClash(MixEnum):
    """What the day clash does to a void static line (旬空逢日冲)."""

    FILLED = 1, "冲实"
    """The clash fills the void: 冲实, whatever the line's strength.

    《增删卜易》日辰章: "爻遇旬空，日辰冲起而为用，谓之冲空则实。"
    《易冒》日冲章: "空爻遇冲谓之实。" (not checked against a source text).
    """
    BY_STRENGTH = 2, "论旺衰"
    """The void line is treated like any other static line: 暗动 if strong, 日破 if weak."""
    IGNORED = 3, "不论"
    """A void line has no day clash."""


class ScatterRule(MixEnum):
    """Which changing lines the day clash scatters (冲散)."""

    WEAK = 1, "休囚者散"
    """Only a weak line is scattered, with weak decided as for 日破 (`SixLinesRules.strong` and
    `SixLinesRules.month_break_is_weak`).

    《增删卜易》动散章: "旺相者，冲之不散；有气者，冲之不散；休囚者，间有冲散，亦千百中之一二耳。" 野鹤 found
    that even a weak line is rarely scattered, so the mark means the line can be scattered. Use `NEVER` to follow
    that strictly.
    """
    EXCEPT_MONTH_BRANCH = 2, "非月建者散"
    """Every changing line is scattered unless its branch is the month branch.

    《易冒》日冲章: "动爻遇日辰相冲，苟非月建，则谓之散。" (not checked against a source text).
    """
    NEVER = 3, "不散"
    """No changing line is scattered."""


class EarthGrowth(MixEnum):
    """Where the stages of growth (十二长生) of 土 start."""

    WITH_WATER = 1, "水土同宫"
    """土 follows 水: 长生在申, 旺在子, 墓在辰, 绝在巳.

    《增删卜易》生旺墓绝章: "水、土长生在申……古以土爻长生在申，又曰土长生在寅，无处考证……故知土长生于申，旺于子也。"
    """
    WITH_FIRE = 2, "火土同宫"
    """土 follows 火: 长生在寅, 旺在午, 墓在戌, 绝在亥, as in the verse "火土长生寅上排"."""


class TrigramReversal(MixEnum):
    """Which changes of a trigram are 反吟."""

    BRANCH_CLASH = 1, "爻支相冲"
    """Every line of the trigram changes into the branch that clashes it. Only 坤 and 巽 do so.

    All of the trigram examples in 《增删卜易》反伏章 are of this kind: 升变观 (内外反吟), 观变坤 (外卦反吟), 巽变观
    (内卦反吟), 比之井 (内卦反吟) and 临之中孚 (外卦反吟).
    """
    DIRECTION = 2, "方位相冲"
    """The trigram changes into the trigram opposite it in the 后天 arrangement: 乾巽, 坎离, 艮坤 or 震兑.

    《卜筮正宗》反吟卦定例: "卦有反吟，卦变相冲也……此乾巽二卦相冲反吟卦也。"
    """


class UsefulChoice(MixEnum):
    """Which line to take when the useful god (用神) appears on more than one line (两现)."""

    CLASSICAL = 1, "古法"
    """The old method: prefer, in this order, a strong line, a changing line, a line not broken by the month, a line
    that is not void, and a line that is not hurt.

    《增删卜易》两现章: "按古法，舍其休囚而用旺相，舍其静爻而用动爻，舍其月破而用不破，舍其旬空而用不空，
    舍其被伤而用不伤。" Strong is decided as for 日破 (`SixLinesRules.strong` and `SixLinesRules.month_break_is_weak`).
    A line is hurt if the day, the month or another changing line overcomes it, or it changes into a line that
    overcomes it (回头克).
    """
    VOID_OR_BROKEN = 2, "取空取破"
    """野鹤's experience: prefer a void line, then a line broken by the month, then follow `CLASSICAL`.

    《增删卜易》两现章: "然余得验者，多有应乎旬空月破，故常舍其不空而用旬空，舍其不破而用月破。" All three
    examples of the chapter take the void or broken line to tell when (出空, 实破), so this matters most for timing
    (应期).
    """


class AbsentUseful(MixEnum):
    """Where to find the useful god (用神) when no line of the hexagram has it (用神不上卦)."""

    DAY_MONTH_THEN_HIDDEN = 1, "先日月后伏神"
    """The day if its branch has the useful god's phase, then the month, then the hidden line (伏神).

    《增删卜易》飞伏神章: "凡卦，用神不现者，即以日月为用神。倘日月非用神，须于本宫首卦寻之。"
    """
    HIDDEN = 2, "伏神"
    """Always the hidden line (伏神) from the first hexagram of the palace."""


class SixLinesRules(BaseModel):
    """The conventions of a chart where schools differ.

    The defaults follow 增删卜易. A static line that the day clashes moves (暗动) if it is strong (旺相) in the month,
    is broken (日破) if it is weak (休囚死), and is filled (冲实) if it is void. A weak changing line that the day
    clashes is scattered (冲散). The stages of growth (十二长生) of 土 are those of 水, only 长生, 帝旺, 墓 and 绝 are
    reported, and a trigram is reversed (反吟) when its branches clash those of the trigram it changes into. Of a
    useful god that appears twice (两现) the strong, changing, unbroken, not void and unhurt line is taken, and a useful
    god that no line has is the day, the month, or else the hidden line. A chart moves in confusion (乱动) when both
    trigrams have a changing line and at least four lines change.

    Quotations of 《增删卜易》 in this library follow the online transcription of 劝学网 (quanxue.cn), whose base text
    is the 1941 Shanghai 锦章书局 edition 《考证增删卜易》. Online copies differ from each other in places and may
    differ from print; some docstrings give the reading of another online copy where it differs. Quotations of
    《卜筮正宗》 were checked against an online transcription of its 反吟卦定例. Quotations of 《易冒》 and of
    增删黄金策千金赋 are not checked against a source text.
    """

    model_config = ConfigDict(frozen=True)

    strong: frozenset[SeasonalStrength] = frozenset({SeasonalStrength.PROSPEROUS, SeasonalStrength.STRONG})
    """The strengths in the month that count as strong (旺相) for 暗动, 冲散 and hidden void lines. The others are
    weak, which gives 日破 or 冲散."""
    month_break_is_weak: bool = True
    """Whether a line broken by the month (月破) is weak even if its phase is strong in the month.

    Only the earth branches can be both: 辰 and 戌, or 丑 and 未, clash but have the same phase. 增删卜易 counts a
    月破 line as weak, so the day clash breaks it (日破). With False, its phase decides, so the clash moves it (暗动).
    """
    void_day_clash: VoidDayClash = VoidDayClash.FILLED
    """What the day clash does to a void static line (旬空). The day can clash a void branch only on the days with
    stem 戊 or 己.

    The default, `VoidDayClash.FILLED`, follows 《增删卜易》日辰章: "爻遇旬空，日辰冲起而为用，谓之冲空则实。"
    """
    scatter: ScatterRule = ScatterRule.WEAK
    """Which changing lines the day clash scatters (冲散). The default, `ScatterRule.WEAK`, follows
    《增删卜易》动散章."""
    void_strong: frozenset[SeasonalStrength] = frozenset({SeasonalStrength.PROSPEROUS})
    """The strengths in the month that make a static void line void in name only (假空).

    《增删卜易》旬空章: "旺不为空……有气不动亦为空。" Only 旺 is named, and a static line that merely has some strength
    (有气) is still void, so the default is 旺 alone. Add 相 to read 旺 as 旺相.
    """
    earth_growth: EarthGrowth = EarthGrowth.WITH_WATER
    """Where the stages of growth (十二长生) of 土 start. The default, `EarthGrowth.WITH_WATER`, follows
    《增删卜易》生旺墓绝章."""
    growth_stages: frozenset[GrowthStage] = frozenset(
        {GrowthStage.LONG_LIFE, GrowthStage.PEAK, GrowthStage.TOMB, GrowthStage.EXTINCTION}
    )
    """The stages of growth that a chart reports. The others are None.

    《增删卜易》生旺墓绝章: "余得验者，只验生旺墓绝，其余不验，不必用也。" Add the other stages to report all twelve.
    """
    trigram_reversal: TrigramReversal = TrigramReversal.BRANCH_CLASH
    """Which changes of a trigram are 反吟. The default, `TrigramReversal.BRANCH_CLASH`, fits the examples of
    《增删卜易》反伏章. `TrigramReversal.DIRECTION` follows 《卜筮正宗》."""
    useful_choice: UsefulChoice = UsefulChoice.CLASSICAL
    """Which line to take when the useful god appears on more than one line (两现). The default,
    `UsefulChoice.CLASSICAL`, is the old method that 《增删卜易》两现章 gives first; `UsefulChoice.VOID_OR_BROKEN` is
    野鹤's own experience in the same chapter."""
    absent_useful: AbsentUseful = AbsentUseful.DAY_MONTH_THEN_HIDDEN
    """Where to find the useful god when no line has it. The default, `AbsentUseful.DAY_MONTH_THEN_HIDDEN`, follows
    《增删卜易》飞伏神章."""
    chaotic_moving_lines: int = Field(default=4, ge=2, le=6)
    """The fewest changing lines that make a chart move in confusion (乱动), when both trigrams have one.

    增删黄金策千金赋: "卦中动爻少者，吉凶自有条理，容易剖断。若内卦外卦纷纷乱动，则吉凶不定。"
    (not checked against a source text). The book gives no number.
    The default, 4, is the fewest with which both trigrams always have a changing line, wherever the lines are. Use 2
    to count every chart where both trigrams move (内外竞发) as 乱动.
    """
