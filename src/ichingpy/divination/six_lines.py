# %%
from collections.abc import Sequence
from dataclasses import replace

from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.six_lines_chart import (
    SixLinesChart,
    SixLinesChartLine,
    SixLinesHiddenLine,
    SixLinesLoneLine,
    SixLinesThreeHarmony,
)
from ichingpy.divination.six_lines_rules import (
    EarthGrowth,
    ScatterRule,
    SixLinesRules,
    TrigramReversal,
    VoidDayClash,
)
from ichingpy.enum import HeavenlyStem
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.change_relation import ChangeRelation
from ichingpy.enum.combination import Combination
from ichingpy.enum.day_clash import DayClash
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.growth_stage import GrowthStage
from ichingpy.enum.hexagram_harmony import HexagramHarmony
from ichingpy.enum.lone_line import LoneLine
from ichingpy.enum.palace import Palace
from ichingpy.enum.progression import Progression
from ichingpy.enum.recitation import Recitation
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.enum.void_kind import VoidKind
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.interpretation.hexagram.six_line_hexagram import SixLineHexagramInterp
from ichingpy.model.interpretation.line.six_line_line import SixLineLineInterp
from ichingpy.model.interpretation.trigram.six_line_trigram import SixLineTrigramInterp
from ichingpy.model.sexagenary_cycle import SexagenaryCycle
from ichingpy.model.trigram import Trigram

# 三合局: each group of three branches and its phase
THREE_HARMONIES: tuple[tuple[frozenset[EarthlyBranch], FivePhase], ...] = tuple(
    (frozenset({branch, *branch.three_harmony[:2]}), branch.three_harmony[2])
    for branch in (EarthlyBranch.Shen, EarthlyBranch.Hai, EarthlyBranch.Yin, EarthlyBranch.Si)
)
# The trigrams opposite each other in the 后天 arrangement, for `TrigramReversal.DIRECTION`
OPPOSITE_TRIGRAMS: frozenset[frozenset[str]] = frozenset(frozenset(pair) for pair in ("乾巽", "坎离", "艮坤", "震兑"))


class SixLinesDivinationEngine(DivinationEngineBase):
    """Class to assign stems and branches to a hexagram.
    京房六爻 装卦器
    """

    STARTING_SPIRIT_MAPPING = {
        HeavenlyStem.Jia: SixSpirit.AZURE_DRAGON,
        HeavenlyStem.Yi: SixSpirit.AZURE_DRAGON,
        HeavenlyStem.Bing: SixSpirit.VERMILION_BIRD,
        HeavenlyStem.Ding: SixSpirit.VERMILION_BIRD,
        HeavenlyStem.Wu: SixSpirit.HOOK_KIRIN,
        HeavenlyStem.Ji: SixSpirit.FLYING_SNAKE,
        HeavenlyStem.Geng: SixSpirit.WHITE_TIGER,
        HeavenlyStem.Xin: SixSpirit.WHITE_TIGER,
        HeavenlyStem.Ren: SixSpirit.BLACK_TORTOISE,
        HeavenlyStem.Gui: SixSpirit.BLACK_TORTOISE,
    }

    FIRST_BRANCH_MAPPING = {
        (1, 1, 1): EarthlyBranch.Zi,  # 乾 1 (remainder of sum modulo 2)
        (0, 1, 0): EarthlyBranch.Yin,  # 坎 1
        (0, 0, 1): EarthlyBranch.Chen,  # 艮 1
        (1, 0, 0): EarthlyBranch.Zi,  # 震 1
        (0, 1, 1): EarthlyBranch.Chou,  # 巽 0
        (1, 0, 1): EarthlyBranch.Mao,  # 離 0
        (0, 0, 0): EarthlyBranch.Wei,  # 坤 0
        (1, 1, 0): EarthlyBranch.Si,  # 兌 0
    }

    def __init__(self, rules: SixLinesRules | None = None) -> None:
        """Create an engine.

        Args:
            rules (SixLinesRules | None): The conventions for the day clash and void lines. The default follows
                增删卜易.
        """
        self.rules = rules if rules is not None else SixLinesRules()

    def assign_interpretations(self, hexagram: Hexagram) -> tuple[SixLineTrigramInterp, SixLineTrigramInterp]:
        lines = [SixLineLineInterp(status=line.status) for line in hexagram.lines]
        return SixLineTrigramInterp(lines=lines[:3]), SixLineTrigramInterp(lines=lines[3:])

    def interpret(
        self,
        hexagram: Hexagram,
        day_pillar: SexagenaryCycle | None = None,
        *,
        month_pillar: SexagenaryCycle | None = None,
    ) -> SixLinesChart:
        """Return the chart of a hexagram. The hexagram is not changed.

        Args:
            hexagram (Hexagram): The hexagram.
            day_pillar (SexagenaryCycle | None): The day pillar, needed for the spirits (六神), void lines (空亡)
                and the day clash (暗动, 日破, 冲实, 冲散).
            month_pillar (SexagenaryCycle | None): The month pillar, needed for the strengths (旺相休囚死),
                month breaks (月破), 真空 and 假空, and the day clash.
        """
        interp = self._create_interpretation(hexagram, hexagram.get_transformed())
        if day_pillar is not None:
            self.assign_spirits(interp, day_pillar.stem)
        changing = [line.status.is_changing for line in interp.lines]
        transformed = (
            self._create_chart(interp.transformed, day_pillar, month_pillar, None, changing, is_original=False)
            if any(changing)
            else None
        )
        chart = self._create_chart(interp, day_pillar, month_pillar, transformed, changing, is_original=True)
        if not any(changing):
            return replace(chart, lone_line=self.get_lone_line(changing))
        return replace(
            chart,
            lines=tuple(
                self._with_change(line, changed) if is_changing else line
                for line, changed, is_changing in zip(chart.lines, interp.transformed.lines, changing)
            ),
            inner_recitation=self.get_trigram_recitation(interp.lines[:3], interp.transformed.lines[:3]),
            outer_recitation=self.get_trigram_recitation(interp.lines[3:], interp.transformed.lines[3:]),
            three_harmonies=self.get_three_harmonies(interp.lines, interp.transformed.lines, changing),
            lone_line=self.get_lone_line(changing),
        )

    def _create_chart(
        self,
        interp: SixLineHexagramInterp,
        day_pillar: SexagenaryCycle | None,
        month_pillar: SexagenaryCycle | None,
        transformed: SixLinesChart | None,
        changing: list[bool],
        is_original: bool,
    ) -> SixLinesChart:
        # A transformed chart has no hidden lines and no day clash: its lines are not lines of the cast
        hidden = self.get_hidden_lines(interp) if is_original else [None] * 6
        moving = [line.branch for line, is_changing in zip(interp.lines, changing) if is_changing]
        lines = []
        for line, hidden_line, is_changing in zip(interp.lines, hidden, changing):
            is_void = line.is_kong_wang(day_pillar) if day_pillar is not None else None
            strength = line.branch.phase.seasonal_strength(month_pillar.branch.phase) if month_pillar else None
            is_month_broken = line.branch.clashes(month_pillar.branch) if month_pillar else None
            day_clash = None
            void_kind = None
            if day_pillar is not None and month_pillar is not None:
                if is_original:
                    day_clash = self.get_day_clash(
                        line.branch,
                        day_pillar.branch,
                        month_pillar.branch,
                        is_void=bool(is_void),
                        is_changing=is_changing,
                    )
                    if is_void:
                        void_kind = self.get_void_kind(
                            line.branch,
                            day_pillar.branch,
                            month_pillar.branch,
                            is_changing=is_changing,
                            day_clash=day_clash,
                            moving=moving,  # a static line is not among them, and a changing one is 假空 anyway
                        )
                elif is_void and is_changing:
                    void_kind = VoidKind.FALSE_VOID  # 动而化空
            if hidden_line is not None:
                hidden_line = self._with_month_and_day(hidden_line, day_pillar, month_pillar)
            day_stage = self.get_stage(line.branch.phase, day_pillar.branch) if day_pillar is not None else None
            day_combination = month_combination = None
            combined_by: tuple[int, ...] = ()
            if is_original:
                kind = Combination.BOUND if is_changing else Combination.RAISED  # 动而逢合 合绊; 静而逢合 合起
                if day_pillar is not None and line.branch.combines(day_pillar.branch):
                    day_combination = kind
                if month_pillar is not None and line.branch.combines(month_pillar.branch):
                    month_combination = kind
                combined_by = tuple(
                    position
                    for position, (other, other_changing) in enumerate(zip(interp.lines, changing), start=1)
                    if other_changing and other is not line and other.branch.combines(line.branch)
                )
            lines.append(
                SixLinesChartLine(
                    status=line.status,
                    stem=line.stem,
                    branch=line.branch,
                    relative=line.relative,
                    role=line.role,
                    spirit=line.spirit,
                    is_void=is_void,
                    hidden=hidden_line,
                    strength=strength,
                    is_month_broken=is_month_broken,
                    day_clash=day_clash,
                    void_kind=void_kind,
                    day_stage=day_stage,
                    day_combination=day_combination,
                    month_combination=month_combination,
                    combined_by=combined_by,
                )
            )
        return SixLinesChart(
            palace=interp.palace,
            lines=tuple(lines),
            day_pillar=day_pillar,
            transformed=transformed,
            month_pillar=month_pillar,
            harmony=self.get_harmony([line.branch for line in interp.lines]),
        )

    def get_stage(self, phase: FivePhase, branch: EarthlyBranch) -> GrowthStage | None:
        """Return the stage of growth (十二长生) of a phase at a branch, or None if the stage is not in
        `SixLinesRules.growth_stages`."""
        stage = GrowthStage.of(phase, branch, earth_with_water=self.rules.earth_growth is EarthGrowth.WITH_WATER)
        return stage if stage in self.rules.growth_stages else None

    def _with_change(self, line: SixLinesChartLine, changed: SixLineLineInterp) -> SixLinesChartLine:
        """Return a changing line with the relations to its changed line (动变) filled in."""
        branch, changed_branch = line.branch, changed.branch
        recitation = None
        if changed_branch.clashes(branch):
            recitation = Recitation.REVERSE  # 爻之反吟
        elif changed_branch == branch:
            recitation = Recitation.REPEAT  # 伏吟
        return replace(
            line,
            change_relation=ChangeRelation.of(branch.phase, changed_branch.phase),
            progression=Progression.of(branch, changed_branch),
            change_stage=self.get_stage(branch.phase, changed_branch),
            recitation=recitation,
            changes_into_combination=changed_branch.combines(branch),
        )

    @staticmethod
    def get_harmony(branches: Sequence[EarthlyBranch]) -> HexagramHarmony | None:
        """Return 六冲 or 六合 if the corresponding lines (初四, 二五, 三上) all clash or all combine, otherwise None.

        Args:
            branches (Sequence[EarthlyBranch]): The six branches, starting from the bottom.
        """
        pairs = list(zip(branches[:3], branches[3:]))
        if all(a.clashes(b) for a, b in pairs):
            return HexagramHarmony.CLASH
        if all(a.combines(b) for a, b in pairs):
            return HexagramHarmony.COMBINATION
        return None

    def get_trigram_recitation(
        self, lines: Sequence[SixLineLineInterp], changed: Sequence[SixLineLineInterp]
    ) -> Recitation | None:
        """Return 反吟 or 伏吟 if a trigram changes into one, otherwise None.

        伏吟 is a change of the trigram that keeps all three branches: 乾 into 震 or 震 into 乾. 反吟 is set by
        `SixLinesRules.trigram_reversal`.

        Args:
            lines (Sequence[SixLineLineInterp]): The three lines of the trigram, starting from the bottom.
            changed (Sequence[SixLineLineInterp]): The three lines it changes into.
        """
        if not any(line.status.is_changing for line in lines):
            return None
        if all(a.branch == b.branch for a, b in zip(lines, changed)):
            return Recitation.REPEAT
        match self.rules.trigram_reversal:
            case TrigramReversal.BRANCH_CLASH:
                is_reversed = all(a.branch.clashes(b.branch) for a, b in zip(lines, changed))
            case TrigramReversal.DIRECTION:
                names = {
                    Trigram.NAME_MAP[tuple(line.status.value % 2 for line in part)]  # type: ignore[index]
                    for part in (lines, changed)
                }
                is_reversed = names in OPPOSITE_TRIGRAMS
        return Recitation.REVERSE if is_reversed else None

    @staticmethod
    def get_three_harmonies(
        lines: Sequence[SixLineLineInterp], changed: Sequence[SixLineLineInterp], changing: Sequence[bool]
    ) -> tuple[SixLinesThreeHarmony, ...]:
        """Return the three harmonies (三合局) formed with changing lines.

        《增删卜易》三合章 gives four cases:

        1. three changing lines (三爻动而合局)
        2. two changing lines and one static line (两爻动，一爻不动)
        3. the first and third lines changing, with their changed lines (内卦初爻、三爻动，动而变出之爻成三合)
        4. the fourth and sixth lines changing, with their changed lines (外卦四爻、六爻动，动而变出之爻成三合)

        Args:
            lines (Sequence[SixLineLineInterp]): The six lines, starting from the bottom.
            changed (Sequence[SixLineLineInterp]): The six lines of the transformed hexagram.
            changing (Sequence[bool]): Whether each line is changing.
        """
        harmonies: list[SixLinesThreeHarmony] = []
        for group, phase in THREE_HARMONIES:
            moving = {line.branch for line, is_changing in zip(lines, changing) if is_changing} & group
            static = {line.branch for line, is_changing in zip(lines, changing) if not is_changing} & group
            if len(moving) == 3 or (len(moving) == 2 and group - moving <= static):  # the first and second cases
                positions = tuple(i for i, line in enumerate(lines, start=1) if line.branch in group)
                if len(moving) == 3:
                    positions = tuple(i for i in positions if changing[i - 1])
                harmonies.append(SixLinesThreeHarmony(phase=phase, positions=positions))
                continue
            for first, third in ((1, 3), (4, 6)):  # the third and fourth cases
                if not (changing[first - 1] and changing[third - 1]):
                    continue
                own = [i for i in (first, third) if lines[i - 1].branch in group]
                new = [i for i in (first, third) if changed[i - 1].branch in group]
                found = {lines[i - 1].branch for i in own} | {changed[i - 1].branch for i in new}
                if found == group:
                    harmonies.append(
                        SixLinesThreeHarmony(phase=phase, positions=tuple(own), changed_positions=tuple(new))
                    )
                    break
        return tuple(harmonies)

    @staticmethod
    def get_lone_line(changing: Sequence[bool]) -> SixLinesLoneLine | None:
        """Return 独发 if exactly one line changes, 独静 if exactly five do, otherwise None.

        《增删卜易》独发章: "五爻俱动，一爻不动，谓之独静；五爻不动，一爻独动，谓之独发。"
        """
        match sum(changing):
            case 1:
                return SixLinesLoneLine(kind=LoneLine.MOVING, position=list(changing).index(True) + 1)
            case 5:
                return SixLinesLoneLine(kind=LoneLine.STATIC, position=list(changing).index(False) + 1)
            case _:
                return None

    def _with_month_and_day(
        self,
        hidden: SixLinesHiddenLine,
        day_pillar: SexagenaryCycle | None,
        month_pillar: SexagenaryCycle | None,
    ) -> SixLinesHiddenLine:
        """Return the hidden line with its void, strength, month break and 真空 or 假空 filled in."""
        is_void = hidden.branch in day_pillar.kong_wang() if day_pillar is not None else None
        strength = hidden.branch.phase.seasonal_strength(month_pillar.branch.phase) if month_pillar else None
        is_month_broken = hidden.branch.clashes(month_pillar.branch) if month_pillar else None
        void_kind = None
        if is_void and month_pillar is not None:
            strong = not self._is_weak(hidden.branch, month_pillar.branch)
            void_kind = VoidKind.FALSE_VOID if strong else VoidKind.TRUE_VOID  # 伏而旺相不为空，伏而被克亦为空
        day_stage = self.get_stage(hidden.branch.phase, day_pillar.branch) if day_pillar is not None else None
        return replace(
            hidden,
            is_void=is_void,
            strength=strength,
            is_month_broken=is_month_broken,
            void_kind=void_kind,
            day_stage=day_stage,
        )

    def get_hidden_lines(self, interp: SixLineHexagramInterp) -> list[SixLinesHiddenLine | None]:
        """Return the hidden line (伏神) under each line, starting from the bottom.

        A relative missing from the hexagram is taken from the first hexagram of its palace (本宫首卦), and hides
        under the line at the same position. Every hexagram has an earth line in its outer trigram, and the other
        four phases appear once in each first hexagram, so each missing relative has exactly one position.
        """
        trigram = Trigram.from_pre_trigram_number(interp.palace.value)
        first = self._create_stem_branch(Hexagram(inner=trigram, outer=trigram.model_copy(deep=True)))
        self._assign_six_relatives(first, self_palace=interp.palace)
        present = {line.relative for line in interp.lines}
        return [
            SixLinesHiddenLine(stem=line.stem, branch=line.branch, relative=line.relative)
            if line.relative not in present
            else None
            for line in first.lines
        ]

    def _is_weak(self, branch: EarthlyBranch, month_branch: EarthlyBranch) -> bool:
        """Return True if the line is weak in the month (休囚), as for 日破 and 冲散."""
        strength = branch.phase.seasonal_strength(month_branch.phase)
        is_month_broken = branch.clashes(month_branch)
        return strength not in self.rules.strong or (is_month_broken and self.rules.month_break_is_weak)

    def get_day_clash(
        self,
        branch: EarthlyBranch,
        day_branch: EarthlyBranch,
        month_branch: EarthlyBranch,
        *,
        is_void: bool,
        is_changing: bool,
    ) -> DayClash | None:
        """Return what the day clash does to a line of the cast, or None.

        With the default `SixLinesRules`, from 增删卜易:

        - a static line that is void is filled (冲实). 日辰章: "爻遇旬空，日辰冲起而有用，谓之冲空则实。"
        - a static line that is strong moves (暗动), and one that is weak is broken (日破). 暗动章:
          "静爻旺相，日辰冲之，为暗动……静爻休囚，日辰冲之，为日破。"
        - a changing line that is weak is scattered (冲散). 动散章: "旺相者冲之不散，有气者冲之不散，休囚者间有冲散。"
          A changing line is never void (动不为空), so a void changing line follows the same rule.

        Args:
            branch (EarthlyBranch): The branch of the line.
            day_branch (EarthlyBranch): The branch of the day pillar.
            month_branch (EarthlyBranch): The branch of the month pillar.
            is_void (bool): Whether the line is void (旬空).
            is_changing (bool): Whether the line is changing (动爻).
        """
        if not branch.clashes(day_branch):
            return None
        is_weak = self._is_weak(branch, month_branch)
        if is_changing:
            match self.rules.scatter:
                case ScatterRule.WEAK:
                    return DayClash.SCATTERED if is_weak else None
                case ScatterRule.EXCEPT_MONTH_BRANCH:
                    return None if branch == month_branch else DayClash.SCATTERED
                case ScatterRule.NEVER:
                    return None
        if is_void:
            match self.rules.void_day_clash:
                case VoidDayClash.FILLED:
                    return DayClash.CLASH_FILLED
                case VoidDayClash.IGNORED:
                    return None
                case VoidDayClash.BY_STRENGTH:
                    pass
        return DayClash.DAY_BREAK if is_weak else DayClash.HIDDEN_MOVEMENT

    def get_void_kind(
        self,
        branch: EarthlyBranch,
        day_branch: EarthlyBranch,
        month_branch: EarthlyBranch,
        *,
        is_changing: bool,
        day_clash: DayClash | None,
        moving: Sequence[EarthlyBranch] = (),
    ) -> VoidKind:
        """Return whether a void line of the cast is 真空 or 假空. The line must be void.

        《增删卜易》旬空章: "旺不为空，动不为空，有日建动爻生扶者不为空……月破为空，有气不动亦为空……真空为空。"
        See `SixLinesChartLine.void_kind` for the order of the cases.

        Args:
            branch (EarthlyBranch): The branch of the void line.
            day_branch (EarthlyBranch): The branch of the day pillar.
            month_branch (EarthlyBranch): The branch of the month pillar.
            is_changing (bool): Whether the line is changing (动爻).
            day_clash (DayClash | None): What the day clash does to the line.
            moving (Sequence[EarthlyBranch]): The branches of the changing lines.
        """
        if is_changing or day_clash is DayClash.CLASH_FILLED:  # 动不为空; 冲空则实
            return VoidKind.FALSE_VOID
        if branch.clashes(month_branch):  # 月破为空
            return VoidKind.TRUE_VOID
        if branch.phase.seasonal_strength(month_branch.phase) in self.rules.void_strong:  # 旺不为空
            return VoidKind.FALSE_VOID
        supporting = (branch.phase, branch.phase.generated_by)
        if any(other.phase in supporting for other in (day_branch, *moving)):  # 有日建动爻生扶者不为空
            return VoidKind.FALSE_VOID
        return VoidKind.TRUE_VOID  # 有气不动亦为空; 真空为空

    def execute(self, hexagram: Hexagram) -> None:
        """Set the interpretation of a hexagram, replacing any other interpretation."""
        interp = self._create_interpretation(hexagram, hexagram.transformed)
        for target, source in ((hexagram, interp), (hexagram.transformed, interp.transformed)):
            target.inner.interpretation = source.inner
            target.outer.interpretation = source.outer
        hexagram.interpretation = interp

    def _create_interpretation(self, hexagram: Hexagram, transformed: Hexagram) -> SixLineHexagramInterp:
        interp = self._create_stem_branch(hexagram)
        interp_transformed = self._create_stem_branch(transformed)
        self._assign_role(interp)
        self._assign_six_relatives(interp)
        self._assign_six_relatives(interp_transformed, self_palace=interp.palace)
        interp.transformed = interp_transformed
        return interp

    def _create_stem_branch(self, hexagram: Hexagram) -> SixLineHexagramInterp:
        inner_interp, outer_interp = self.assign_interpretations(hexagram)
        self._assign_stems(inner_interp, outer_interp)
        self._assign_branches(inner_interp, outer_interp)
        return SixLineHexagramInterp(inner=inner_interp, outer=outer_interp)

    def _assign_stems(self, inner_interp: SixLineTrigramInterp, outer_interp: SixLineTrigramInterp) -> None:
        """Assign stems to the both inner and outer trigrams of the hexagram."""
        self._assign_stems_for_trigram(inner_interp, inner=True)
        self._assign_stems_for_trigram(outer_interp, inner=False)

    def _assign_branches(self, inner_interp: SixLineTrigramInterp, outer_interp: SixLineTrigramInterp) -> None:
        """Assign branches to the both inner and outer trigrams of the hexagram."""
        self._assign_branches_for_trigram(inner_interp, inner=True)
        self._assign_branches_for_trigram(outer_interp, inner=False)

    def _assign_stems_for_trigram(self, trigram: SixLineTrigramInterp, inner: bool) -> None:
        """Assign stems to the trigram based on the trigram's value."""
        # 乾内甲外壬，艮丙坎戊震庚；
        # 坤内乙外癸，兑丁离己巽辛
        match tuple(v % 2 for v in trigram.value):
            case (1, 1, 1):  # 乾内甲外壬
                trigram.stem = HeavenlyStem.Jia if inner else HeavenlyStem.Ren
            case (1, 1, 0):  # 兑丁
                trigram.stem = HeavenlyStem.Ding
            case (1, 0, 1):  # 离己
                trigram.stem = HeavenlyStem.Ji
            case (1, 0, 0):  # 震庚
                trigram.stem = HeavenlyStem.Geng
            case (0, 1, 0):  # 坎戊
                trigram.stem = HeavenlyStem.Wu
            case (0, 1, 1):  # 巽辛
                trigram.stem = HeavenlyStem.Xin
            case (0, 0, 1):  # 艮丙
                trigram.stem = HeavenlyStem.Bing
            case (0, 0, 0):  # 坤内乙外癸
                trigram.stem = HeavenlyStem.Yi if inner else HeavenlyStem.Gui
            case _:  # pragma: no cover
                raise ValueError(f"Invalid trigram {trigram.value}")

    def _assign_branches_for_trigram(self, trigram: SixLineTrigramInterp, inner: bool) -> None:
        """Assign branches to the trigram based on the trigram's value."""
        v1, v2, v3 = trigram.value
        trigram_values = (v1 % 2, v2 % 2, v3 % 2)

        first_branch = (
            self.FIRST_BRANCH_MAPPING[trigram_values] if inner else self.FIRST_BRANCH_MAPPING[trigram_values] + 6
        )

        if sum(trigram_values) % 2 == 1:  # remainder is 1
            # 阳顺
            trigram.branch = [first_branch, first_branch + 2, first_branch + 4]
        else:  # remainder is 0
            # 阴逆
            trigram.branch = [first_branch, first_branch - 2, first_branch - 4]

    def _assign_six_relatives(self, hexagram: SixLineHexagramInterp, self_palace: Palace | None = None) -> None:
        if self_palace is None:
            self_palace = hexagram.palace
        for line in hexagram.lines:
            line.relative = self._get_relative_for_line(line, self_palace)

    def _assign_role(self, hexagram: SixLineHexagramInterp) -> None:
        transform_order = [0, 1, 2, 3, 4, 3, 2]
        hexagram_values = [line.status.value % 2 for line in hexagram.lines]
        self_palace = hexagram.palace
        self_palace_trigram_value = Trigram.from_pre_trigram_number(self_palace.value).value
        self_palace_hex_values = [v % 2 for v in self_palace_trigram_value] * 2

        idx = 0
        while not all(hv == pv for hv, pv in zip(hexagram_values, self_palace_hex_values)):
            if idx > 7:  # pragma: no cover  # unreachable: every hexagram is in one of the eight palaces
                raise ValueError("Cannot find the correct subject/object for the hexagram")

            if idx == 6:  # 归魂卦
                for i in range(3):
                    self_palace_hex_values[i] = 1 - self_palace_hex_values[i]
            else:
                self_palace_hex_values[transform_order[idx]] = 1 - self_palace_hex_values[transform_order[idx]]
            idx += 1

        subject_line_idx = transform_order[idx - 1] if idx > 0 else 5
        if subject_line_idx > 2:
            hexagram.outer.lines[subject_line_idx - 3].role = HexagramRole.SUBJECT
            hexagram.inner.lines[subject_line_idx - 3].role = HexagramRole.OBJECT
        else:
            hexagram.inner.lines[subject_line_idx].role = HexagramRole.SUBJECT
            hexagram.outer.lines[subject_line_idx].role = HexagramRole.OBJECT

    def assign_spirits(self, hexagram: SixLineHexagramInterp, day_stem: HeavenlyStem) -> None:
        """Assign six spirits (六神) to all 6 lines based on the day's Heavenly Stem.
        装六神"""
        starting_spirit = self.STARTING_SPIRIT_MAPPING[day_stem]
        for i, line in enumerate(hexagram.lines):
            line.spirit = SixSpirit((starting_spirit.value + i - 1) % 6 + 1)

    def _get_relative_for_line(self, line: SixLineLineInterp, self_palace: Palace) -> SixRelative:
        match line.branch.phase:
            case self_palace.phase.generated_by:  # 生我者为父母
                return SixRelative.PARENTS
            case self_palace.phase.generates:  # 我生者为子孙
                return SixRelative.CHILDREN
            case self_palace.phase.overcomes:  # 我克者为妻财
                return SixRelative.WEALTH
            case self_palace.phase.overcome_by:  # 克我者为官鬼
                return SixRelative.OFFICIALS
            case self_palace.phase:  # 比和者为兄弟
                return SixRelative.SIBLINGS
            case _:  # pragma: no cover
                raise NotImplementedError  # should never enter here
