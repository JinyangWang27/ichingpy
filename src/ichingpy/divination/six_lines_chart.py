from dataclasses import dataclass
from typing import Any, Self

from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.change_relation import ChangeRelation
from ichingpy.enum.clash_combination import ClashCombination, RelationSource
from ichingpy.enum.combination import Combination
from ichingpy.enum.day_clash import DayClash
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.flying_relation import FlyingRelation
from ichingpy.enum.god_condition import GodCondition
from ichingpy.enum.god_role import GodRole
from ichingpy.enum.growth_stage import GrowthStage
from ichingpy.enum.hexagram_harmony import HexagramHarmony
from ichingpy.enum.hidden_emergence import HiddenEmergence, HiddenObstruction
from ichingpy.enum.language import Language
from ichingpy.enum.line_status import LineStatus
from ichingpy.enum.lone_line import LoneLine
from ichingpy.enum.mixed_enum import MixEnum
from ichingpy.enum.palace import Palace
from ichingpy.enum.progression import Progression
from ichingpy.enum.recitation import Recitation
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.rule_outcome import RuleOutcome, RuleResolution
from ichingpy.enum.seasonal_strength import SeasonalStrength
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.enum.stem import HeavenlyStem
from ichingpy.enum.useful_source import UsefulOrigin, UsefulSource
from ichingpy.enum.void_kind import VoidKind
from ichingpy.model.interpretation.line.six_line_line import format_six_line
from ichingpy.model.sexagenary_cycle import SexagenaryCycle


def _to_dict(value: MixEnum | None) -> dict[str, Any] | None:
    return value.to_dict() if value is not None else None


def _to_dicts(values: tuple[MixEnum, ...]) -> list[dict[str, Any]]:
    return [value.to_dict() for value in values]


@dataclass(frozen=True)
class SixLinesGodState:
    """Whether a source (元神) can generate the useful god, or a taboo (忌神) can overcome it.

    The cases are those of 《增删卜易》元神忌神衰旺章; see `GodCondition`.
    """

    able: tuple[GodCondition, ...]
    """The cases that make the line able: 元神能生用神者, 忌神能克用神者."""
    unable: tuple[GodCondition, ...]
    """The cases that make the line unable: 元神不能生用神者, 忌神不能克用神者, and for a source with no case of 能生,
    `GodCondition.NOT_STRONG`."""
    outcome: RuleOutcome
    """What the cases come to: 有效, 无效, 规则冲突 (cases on both sides, and the text gives no order) or 依据不足 (no
    case applies, which only a taboo can have)."""
    resolution: RuleResolution | None = None
    """The rule from the text that settled a conflict, or None."""

    @property
    def is_able(self) -> bool | None:
        """Whether the line can act on the useful god: True, False, or None (不确定) for a conflict or no case."""
        return self.outcome.is_able

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "able": _to_dicts(self.able),
            "unable": _to_dicts(self.unable),
            "outcome": self.outcome.to_dict(),
            "resolution": _to_dict(self.resolution),
            "is_able": self.is_able,
        }


@dataclass(frozen=True)
class SixLinesClashCombination:
    """A line that is both clashed (冲) and combined (合): 冲中逢合, 合处逢冲, or neither name (冲合并见).

    The sources are the facts; `kind` is the judgment drawn from them (see `ClashCombination`).
    """

    clashes: tuple[RelationSource, ...]
    """What clashes the line, in the order of `RelationSource`: its changed line (回头冲), another changing line, the
    day (日冲) or the month (月破)."""
    combinations: tuple[RelationSource, ...]
    """What combines the line, in the same order: its changed line (化合), another changing line, the day (日合) or
    the month (月合)."""
    kind: ClashCombination
    """冲中逢合 if the nearest clash is nearer the line than the nearest combination, 合处逢冲 if it is the other way,
    and 冲合并见 if they are equally far."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "clashes": _to_dicts(self.clashes),
            "combinations": _to_dicts(self.combinations),
            "kind": self.kind.to_dict(),
        }


@dataclass(frozen=True)
class SixLinesHiddenLine:
    """A hidden line (伏神).

    It is a line of the first hexagram of the palace (本宫首卦) whose relative (六亲) is missing from the chart.
    """

    stem: HeavenlyStem
    branch: EarthlyBranch
    relative: SixRelative
    is_void: bool | None = None
    """Whether the branch is void (空亡) on the day, or None without a day pillar."""
    strength: SeasonalStrength | None = None
    """The strength of the branch's phase in the month (旺相休囚死), or None without a month pillar."""
    is_month_broken: bool | None = None
    """Whether the month branch clashes the branch (月破), or None without a month pillar."""
    void_kind: VoidKind | None = None
    """真空 or 假空 if the hidden line is void, otherwise None. It is also None without both pillars.

    《增删卜易》旬空章: "伏而旺相……不为空……伏而被克亦为空。" A void hidden line is 假空 if it is strong
    (`SixLinesRules.strong`), and 真空 otherwise. Some editions read 伏而休囚 for 伏而被克; this follows that reading,
    by strength, not by whether the line above (飞神) overcomes it.
    """
    day_stage: GrowthStage | None = None
    """The stage of growth (十二长生) of the branch's phase at the day branch, or None. See
    `SixLinesChartLine.day_stage`."""
    flying_relation: FlyingRelation | None = None
    """How the line above it (飞神) relates to it: 飞生伏, 飞克伏, 伏生飞, 伏克飞 or 比和. It is set in every chart.

    《增删卜易》飞伏神章: "飞来生伏得长生……飞来克伏遭克害……伏去生飞，名泄气。"
    """
    emergence: tuple[HiddenEmergence, ...] = ()
    """The cases of 伏神有用 that apply, in the order of 《增删卜易》飞伏神章. Empty without both pillars."""
    obstruction: tuple[HiddenObstruction, ...] = ()
    """The cases of 伏神终不得出 that apply, in the order of 《增删卜易》飞伏神章. Empty without both pillars."""
    outcome: RuleOutcome | None = None
    """What the cases come to: 有效, 无效, 规则冲突 or 依据不足 (see `RuleOutcome`). None without both pillars.

    A case of 终不得出 does not outweigh a case of 有用 by itself: the chapter does not rank them, and in its example
    酉月丙辰日得地风升 the hidden 午火 is 休囚无气 yet comes out (`RuleResolution.VOID_FLYING`).
    """
    resolution: RuleResolution | None = None
    """The rule from the text that settled a conflict, or None."""
    can_emerge: bool | None = None
    """Whether the hidden line can come out (伏神得出): True for 有效, False for 无效, otherwise None (不确定)."""
    god: GodRole | None = None
    """The role of the hidden line with respect to the useful god (用神, 元神, 忌神, 仇神), or None. It is None without
    a useful god. It is `GodRole.USEFUL` only when the useful god is taken from this hidden line."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "stem": self.stem.to_dict(),
            "branch": self.branch.to_dict(),
            "phase": self.branch.phase.to_dict(),
            "relative": self.relative.to_dict(),
            "is_void": self.is_void,
            "strength": self.strength.to_dict() if self.strength else None,
            "is_month_broken": self.is_month_broken,
            "void_kind": self.void_kind.to_dict() if self.void_kind else None,
            "day_stage": _to_dict(self.day_stage),
            "flying_relation": _to_dict(self.flying_relation),
            "emergence": _to_dicts(self.emergence),
            "obstruction": _to_dicts(self.obstruction),
            "outcome": _to_dict(self.outcome),
            "resolution": _to_dict(self.resolution),
            "can_emerge": self.can_emerge,
            "god": _to_dict(self.god),
        }

    def render(self, language: Language) -> str:
        """Return the hidden line as text."""
        match language:
            case Language.ENGLISH:
                return f"({self.relative.name} {self.stem.name} {self.branch.name})"
            case Language.CHINESE:
                return f"伏{self.relative.label}{self.stem.label}{self.branch.label_with_phase}"


@dataclass(frozen=True)
class SixLinesChartLine:
    """A line (爻) of a Six Lines chart."""

    status: LineStatus
    stem: HeavenlyStem
    branch: EarthlyBranch
    relative: SixRelative
    """The relative (六亲), with respect to the palace of the original hexagram."""
    role: HexagramRole | None
    """The role (世应), or None for the other four lines and for a transformed chart."""
    spirit: SixSpirit | None
    """The spirit (六神), or None without a day pillar and for a transformed chart."""
    is_void: bool | None
    """Whether the branch is void (空亡) on the day, or None without a day pillar."""
    hidden: SixLinesHiddenLine | None = None
    """The hidden line (伏神) under this line, or None. A transformed chart has no hidden lines."""
    strength: SeasonalStrength | None = None
    """The strength of the branch's phase in the month (旺相休囚死), or None without a month pillar."""
    is_month_broken: bool | None = None
    """Whether the month branch clashes the branch (月破), or None without a month pillar."""
    day_clash: DayClash | None = None
    """What the day clash does to this line, or None.

    For a static line: 暗动, 日破, or 冲实 if it is void. For a changing line: 冲散 if it is scattered. It is None if
    the day does not clash the line, without a day pillar or a month pillar, and for a transformed chart.
    """
    void_kind: VoidKind | None = None
    """真空 or 假空 if the line is void, otherwise None. It is also None without both pillars.

    《增删卜易》旬空章: "旺不为空，动不为空，动而化空……皆不为空，有日建动爻生扶者，亦不为空。月破为空，有气不动亦为空……
    真空为空。" A void line of the cast is 假空 if, in this order:

    1. it is changing (动不为空), otherwise
    2. the day clash fills it (冲实, 冲空则实), otherwise
    3. it is 真空 if the month breaks it (月破为空), otherwise
    4. it is 假空 if its strength is in `SixLinesRules.void_strong` (旺不为空), otherwise
    5. it is 假空 if the day or another changing line generates it or has its phase (有日建动爻生扶者，亦不为空),
       otherwise
    6. it is 真空 (有气不动亦为空, 真空为空).

    The text gives no order between the cases. Here a changing line or 冲实 outweighs 月破, and 月破 outweighs support.

    In a transformed chart, a void line at a changing position is 假空 (动而化空), and the other lines have None.
    """
    day_stage: GrowthStage | None = None
    """The stage of growth (十二长生) of the branch's phase at the day branch, or None.

    《增删卜易》生旺墓绝章: "若在未日占卦，木墓于未……生旺墓绝主看日建，亦看动变。" It is None without a day pillar
    and for a stage that is not in `SixLinesRules.growth_stages` (by default only 长生, 帝旺, 墓 and 绝). Where 土
    starts is set by `SixLinesRules.earth_growth`.
    """
    day_combination: Combination | None = None
    """合起 or 合绊 if the day branch combines the branch (日合), otherwise None.

    《增删卜易》六合章: "日月合爻者一也……静而逢合，谓之合起；动而逢合，谓之合绊。" A static line is 合起, and a
    changing line is 合绊. It is None without a day pillar and for a transformed chart.
    """
    month_combination: Combination | None = None
    """合起 or 合绊 if the month branch combines the branch (月合), otherwise None. See `day_combination`. It is None
    without a month pillar and for a transformed chart."""
    combined_by: tuple[int, ...] = ()
    """The positions (1 for the bottom line, 初爻) of the other changing lines whose branch combines this branch.

    《增删卜易》六合章: "爻与爻合者二也……爻动与动爻相合，乃得他来合我，与我和好相助之意。" Only a changing line acts on
    other lines (动静生克章: "卦有动爻，能克静爻，即使静爻旺相，亦不能克动爻"), so a static line combines nothing. It is
    empty for a transformed chart: a changed line acts only on its own changing line.
    """
    clashed_by: tuple[int, ...] = ()
    """The positions of the other changing lines whose branch clashes this branch (爻与爻冲).

    《增删卜易》六冲章 lists "爻与爻冲" among the clashes. As for `combined_by`, only a changing line acts, and it is
    empty for a transformed chart.
    """
    change_relation: ChangeRelation | None = None
    """For a changing line, how the phase of its changed line (变爻) relates to its phase: 回头生, 回头克, 比和, 我生
    or 我克. None for a static line and for a transformed chart."""
    progression: Progression | None = None
    """For a changing line, 化进神 or 化退神 if its changed line advances or retreats, otherwise None.

    《增删卜易》进神退神章: "进神：亥化子，寅化卯，巳化午，申化酉，丑化辰，辰化未，未化戌，戌化丑。" The 退神 are the
    reverse changes.
    """
    change_stage: GrowthStage | None = None
    """For a changing line, the stage of growth of its phase at the branch of its changed line, or None.

    《增删卜易》生旺墓绝章: "动而变出未土者，谓之化墓。" 墓 is 化墓, 绝 is 化绝, and 长生 and 帝旺 are 化长生 and
    化帝旺. The stages reported are those in `SixLinesRules.growth_stages`.
    """
    recitation: Recitation | None = None
    """For a changing line, 反吟 if its changed branch clashes its branch (爻之反吟, 回头冲), 伏吟 if the changed branch
    is the same, otherwise None.

    《卜筮正宗》反吟卦定例: "子变午，午变子……亦以此变出相冲，乃爻之反吟也。"
    """
    changes_into_combination: bool | None = None
    """For a changing line, whether its changed branch combines its branch (化合, 化扶). None for a static line and
    for a transformed chart.

    《增删卜易》六合章: "爻动化合者三也……爻动化合，谓之化扶。"
    """
    change_day_clash: bool | None = None
    """For a changing line, whether the day branch clashes its changed line (变爻逢日冲). None for a static line,
    without a day pillar, and for a transformed chart.

    This is the plain fact. Whether the clash scatters the changed line (化散) is a judgment; see
    `GodCondition.CHANGES_INTO_SCATTER`. Whether the month breaks it (化破) is `is_month_broken` of the transformed
    line.
    """
    clash_combination: SixLinesClashCombination | None = None
    """冲中逢合, 合处逢冲 or 冲合并见 if the line is both clashed and combined, otherwise None.

    A clash comes from the line's own change (回头冲, `recitation` 反吟), another changing line (`clashed_by`), the
    day, or the month (`is_month_broken`). A combination comes from its own change (`changes_into_combination`),
    another changing line (`combined_by`), the day (`day_combination`) or the month (`month_combination`). The day
    and the month count only when the chart has them. None for a transformed chart. See `ClashCombination`.
    """
    god: GodRole | None = None
    """The role of the line with respect to the useful god: 用神, 元神, 忌神 or 仇神, or None.

    It is None without a useful god (`SixLinesChart.useful_god`), for a line with none of these roles, and for a
    transformed chart. Every line whose relative is the useful god is `GodRole.USEFUL` (两现); a line with the useful
    god's phase is not if the useful god is the line of 世 or 应. The others go by phase (用神元神忌神仇神章).
    """
    god_state: SixLinesGodState | None = None
    """For a source (元神) or a taboo (忌神), whether it can generate or overcome the useful god, by
    《增删卜易》元神忌神衰旺章. None for the other lines and without both pillars."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "status": self.status.to_dict(),
            "stem": self.stem.to_dict(),
            "branch": self.branch.to_dict(),
            "phase": self.branch.phase.to_dict(),
            "relative": self.relative.to_dict(),
            "role": self.role.to_dict() if self.role else None,
            "spirit": self.spirit.to_dict() if self.spirit else None,
            "is_void": self.is_void,
            "hidden": self.hidden.to_dict() if self.hidden else None,
            "strength": self.strength.to_dict() if self.strength else None,
            "is_month_broken": self.is_month_broken,
            "day_clash": self.day_clash.to_dict() if self.day_clash else None,
            "void_kind": self.void_kind.to_dict() if self.void_kind else None,
            "day_stage": _to_dict(self.day_stage),
            "day_combination": _to_dict(self.day_combination),
            "month_combination": _to_dict(self.month_combination),
            "combined_by": list(self.combined_by),
            "clashed_by": list(self.clashed_by),
            "change_relation": _to_dict(self.change_relation),
            "progression": _to_dict(self.progression),
            "change_stage": _to_dict(self.change_stage),
            "recitation": _to_dict(self.recitation),
            "changes_into_combination": self.changes_into_combination,
            "change_day_clash": self.change_day_clash,
            "clash_combination": self.clash_combination.to_dict() if self.clash_combination else None,
            "god": _to_dict(self.god),
            "god_state": self.god_state.to_dict() if self.god_state else None,
        }

    def render_change_marks(self, language: Language) -> list[str]:
        """Return the marks of a changing line: 回头生 or 回头克, 化进神 or 化退神, the stage of the change (化长生,
        化帝旺, 化墓, 化绝), 反吟 or 伏吟, and 化扶."""
        english = language is Language.ENGLISH
        marks: list[str] = []
        if self.change_relation in (ChangeRelation.GENERATES, ChangeRelation.OVERCOMES):
            marks.append(self.change_relation.name if english else self.change_relation.label)
        if self.progression is not None:
            marks.append(self.progression.name if english else self.progression.label)
        if self.change_stage is not None:
            marks.append(f"CHANGES_TO_{self.change_stage.name}" if english else f"化{self.change_stage.label}")
        if self.recitation is not None:
            marks.append(self.recitation.name if english else self.recitation.label)
        if self.changes_into_combination:
            marks.append("CHANGES_INTO_COMBINATION" if english else "化扶")
        return marks

    def render_marks(self, language: Language) -> str:
        """Return the role with respect to the useful god (用神, 元神, 忌神, 仇神), the marks of the change, 月破,
        真空 or 假空, the day clash, and 冲中逢合 or 合处逢冲 as text, or an empty string."""
        marks = [self.god.name if language is Language.ENGLISH else self.god.label] if self.god is not None else []
        marks += self.render_change_marks(language)
        if self.is_month_broken:
            marks.append("MONTH_BREAK" if language is Language.ENGLISH else "月破")
        if self.void_kind is not None:
            marks.append(self.void_kind.name if language is Language.ENGLISH else self.void_kind.label)
        if self.day_clash is not None:
            marks.append(self.day_clash.name if language is Language.ENGLISH else self.day_clash.label)
        kind = self.clash_combination.kind if self.clash_combination is not None else None
        if kind is not None and kind is not ClashCombination.UNORDERED:
            marks.append(kind.name if language is Language.ENGLISH else kind.label)
        return " ".join(marks)


@dataclass(frozen=True)
class SixLinesThreeHarmony:
    """A three harmony (三合局) formed with changing lines.

    《增删卜易》三合章: "一卦之内，有三爻动而合局者，一也。两爻动，一爻不动，亦成合局者，二也。有内卦初爻、三爻动，动而
    变出之爻成三合者，三也。有外卦四爻、六爻动，动而变出之爻成三合者，四也。"
    """

    phase: FivePhase
    """The phase of the harmony: 申子辰 水, 亥卯未 木, 寅午戌 火, 巳酉丑 金."""
    positions: tuple[int, ...]
    """The positions (1 for the bottom line) of the lines whose own branch is in the harmony."""
    changed_positions: tuple[int, ...] = ()
    """The positions of the changing lines whose changed branch (变爻) is in the harmony (the third and fourth
    cases)."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "phase": self.phase.to_dict(),
            "positions": list(self.positions),
            "changed_positions": list(self.changed_positions),
        }


@dataclass(frozen=True)
class SixLinesLoneLine:
    """The only changing line (独发) or the only static line (独静) of a chart."""

    kind: LoneLine
    position: int
    """The position of the line, 1 for the bottom line."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {"kind": self.kind.to_dict(), "position": self.position}


@dataclass(frozen=True)
class SixLinesUsefulLine:
    """A line that has the useful god (用神): a line of the cast, a changed line, or a hidden line."""

    position: int
    """The position of the line (1 for the bottom line). For a changed line, the position of its changing line; for a
    hidden line, the position of the line it is under."""
    origin: UsefulOrigin
    """本卦, 变出 or 伏藏."""
    branch: EarthlyBranch
    """The branch of the line."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {"position": self.position, "origin": self.origin.to_dict(), "branch": self.branch.to_dict()}


@dataclass(frozen=True)
class SixLinesUsefulGod:
    """The useful god (用神) of a chart: the line, day, month or hidden line that stands for the matter asked about.

    《增删卜易》用神章 gives the relative (六亲) for each kind of matter, for example
    "占父母，即以卦中之父母爻为用神" and "占功名、官府……妻占夫，皆以官鬼爻为用神". It also takes 世 for some matters
    ("占姐丈、妹夫，以世爻为用神") and 应 for others ("占表兄弟……还以应为用神"). Which matter needs which is for the
    caller to decide.
    """

    target: SixRelative | HexagramRole
    """The relative (六亲) asked for, or 世 or 应."""
    phase: FivePhase
    """The phase of the useful god. The source (元神), taboo (忌神) and enemy (仇神) follow from it."""
    source: UsefulSource
    """Where the useful god is: on the lines (上卦), the day, the month, or a hidden line (伏神). See
    `SixLinesRules.absent_useful`."""
    candidates: tuple[SixLinesUsefulLine, ...]
    """The lines that have it. On the lines, these are the lines of the cast with the relative, then the changed lines
    (变爻) with it, each marked with its origin; more than one is 两现 (or 多现). The hidden line for 伏神, and none
    for the day and the month."""
    chosen: SixLinesUsefulLine | None
    """The line to take, by `SixLinesRules.useful_choice` if there is more than one. None for the day and the month,
    and if the rule cannot tell the lines apart."""

    @property
    def positions(self) -> tuple[int, ...]:
        """The positions of the lines of the cast (本卦) that have the useful god, or of the line the hidden line is
        under."""
        return tuple(c.position for c in self.candidates if c.origin is not UsefulOrigin.CHANGED)

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "target": self.target.to_dict(),
            "phase": self.phase.to_dict(),
            "source": self.source.to_dict(),
            "candidates": [candidate.to_dict() for candidate in self.candidates],
            "chosen": self.chosen.to_dict() if self.chosen else None,
        }


@dataclass(frozen=True)
class SixLinesChart:
    """A Six Lines chart (六爻排盘)."""

    palace: Palace
    """The palace (卦宫) of this hexagram."""
    lines: tuple[SixLinesChartLine, ...]
    """The six lines, starting from the bottom."""
    day_pillar: SexagenaryCycle | None
    transformed: Self | None
    """The chart of the transformed hexagram (变卦), or None if no line changes."""
    month_pillar: SexagenaryCycle | None = None
    harmony: HexagramHarmony | None = None
    """六冲 or 六合 if the corresponding lines (初四, 二五, 三上) all clash or all combine, otherwise None.

    The 六冲卦 are the eight first hexagrams of the palaces (八纯卦), 无妄 and 大壮. The 六合卦 are 否, 泰, 豫, 复, 节,
    困, 旅 and 贲. A transformed chart has its own harmony, so 六冲变六合 is `harmony` 六冲 with `transformed.harmony`
    六合 (《增删卜易》六合章: "六冲卦变六合者五也……六合卦变六合者六也"; 六冲章: "六合卦变六冲……六冲卦变六冲").
    """
    inner_recitation: Recitation | None = None
    """反吟 or 伏吟 if the inner trigram changes into one, otherwise None. None for a transformed chart.

    《增删卜易》反伏章: "又有内卦反吟，而外卦不动者……伏吟卦者，有内外伏吟，如无妄变大壮。" 伏吟 is 乾 changing into 震
    or 震 into 乾, which keeps the branches. Which changes are 反吟 is set by `SixLinesRules.trigram_reversal`; with
    both trigrams 反吟 the hexagram is 内外反吟.
    """
    outer_recitation: Recitation | None = None
    """反吟 or 伏吟 if the outer trigram changes into one, otherwise None. See `inner_recitation`."""
    three_harmonies: tuple[SixLinesThreeHarmony, ...] = ()
    """The three harmonies (三合局) formed with changing lines. Empty for a transformed chart.

    A harmony with only two of its branches in the chart is not formed (不为成局). Waiting for the month or the day to
    fill the third branch is a prediction of when, so it is not included.
    """
    lone_line: SixLinesLoneLine | None = None
    """独发 or 独静, or None. None for a transformed chart."""
    inner_outer_moving: bool | None = None
    """Whether both the inner and the outer trigram have a changing line (内外竞发). None for a transformed chart.

    增删黄金策千金赋: "内外竞发，事必翻腾。" (not checked against a source text).
    """
    chaotic_moving: bool | None = None
    """Whether the lines move in confusion (乱动). None for a transformed chart.

    增删黄金策千金赋, on "内外竞发": "卦中动爻少者，吉凶自有条理，容易剖断。若内卦外卦纷纷乱动，则吉凶不定……须再占一卦，
    合而决之。" (not checked against a source text). The book gives no number of lines, so 乱动 is a chart where both
    trigrams have a changing line and at least `SixLinesRules.chaotic_moving_lines` lines change (by default 4, the
    fewest with which both trigrams always move).
    """
    useful_god: SixLinesUsefulGod | None = None
    """The useful god (用神), if one was asked for. None for a transformed chart."""

    def render(self, lang: str = "zh") -> str:
        """Return the chart as text, with the top line first. The transformed chart is not included.

        The hidden lines (伏神) are shown in a column after the spirits. At the end of a line come its role with
        respect to the useful god (用神, 元神, 忌神, 仇神), the marks of its change (回头生 or 回头克, 化进神 or
        化退神, 化墓 and the other stages, 反吟 or 伏吟, 化扶), then 月破, 真空 or 假空, the day clash (暗动,
        日破, 冲实, 冲散), and 冲中逢合 or 合处逢冲. The marks of the chart as a whole (六冲, 六合, the 反吟 or 伏吟
        of a trigram, 三合局, 独发, 独静, 内外竞发, 乱动), 冲合并见, the combinations, whether a source or taboo
        can act, and whether a hidden line can come out are not shown; they are in the fields and `to_dict()`.

        Args:
            lang (str): "zh" or "en". The global display language is not used.
        """
        language = Language(lang)
        hidden = [line.hidden.render(language) if line.hidden else "" for line in self.lines[::-1]]
        width = max(len(text) for text in hidden)
        padding = "\u3000" if language is Language.CHINESE else " "  # CJK text needs ideographic spaces
        texts = []
        for line, hidden_text in zip(self.lines[::-1], hidden):
            column = hidden_text + padding * (width - len(hidden_text)) + " " if width else ""
            text = format_six_line(
                language, line.status, line.stem, line.branch, line.relative, line.role, line.spirit, column
            )
            if marks := line.render_marks(language):
                text = f"{text.rstrip()} {marks}"
            texts.append(text)
        return "\n".join(texts)

    def __str__(self) -> str:
        return self.render()

    def to_dict(self) -> dict[str, Any]:
        """Return the chart, ready for JSON."""
        return {
            "palace": self.palace.to_dict(),
            "lines": [line.to_dict() for line in self.lines],
            "day_pillar": self.day_pillar.to_dict() if self.day_pillar else None,
            "month_pillar": self.month_pillar.to_dict() if self.month_pillar else None,
            "harmony": _to_dict(self.harmony),
            "inner_recitation": _to_dict(self.inner_recitation),
            "outer_recitation": _to_dict(self.outer_recitation),
            "three_harmonies": [harmony.to_dict() for harmony in self.three_harmonies],
            "lone_line": self.lone_line.to_dict() if self.lone_line else None,
            "inner_outer_moving": self.inner_outer_moving,
            "chaotic_moving": self.chaotic_moving,
            "useful_god": self.useful_god.to_dict() if self.useful_god else None,
            "transformed": self.transformed.to_dict() if self.transformed else None,
        }
