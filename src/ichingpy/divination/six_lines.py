# %%
from collections.abc import Sequence
from dataclasses import replace

from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.six_lines_chart import (
    SixLinesChart,
    SixLinesChartLine,
    SixLinesClashCombination,
    SixLinesGodState,
    SixLinesHiddenLine,
    SixLinesLoneLine,
    SixLinesThreeHarmony,
    SixLinesUsefulGod,
    SixLinesUsefulLine,
)
from ichingpy.divination.six_lines_rules import (
    AbsentUseful,
    EarthGrowth,
    ScatterRule,
    SixLinesRules,
    TrigramReversal,
    UsefulChoice,
    VoidDayClash,
)
from ichingpy.enum import HeavenlyStem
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
from ichingpy.enum.lone_line import LoneLine
from ichingpy.enum.palace import Palace
from ichingpy.enum.progression import Progression
from ichingpy.enum.recitation import Recitation
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.rule_outcome import RuleOutcome, RuleResolution
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.enum.useful_source import UsefulOrigin, UsefulSource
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
        useful_god: SixRelative | HexagramRole | None = None,
    ) -> SixLinesChart:
        """Return the chart of a hexagram. The hexagram is not changed.

        Args:
            hexagram (Hexagram): The hexagram.
            day_pillar (SexagenaryCycle | None): The day pillar, needed for the spirits (六神), void lines (空亡)
                and the day clash (暗动, 日破, 冲实, 冲散).
            month_pillar (SexagenaryCycle | None): The month pillar, needed for the strengths (旺相休囚死),
                month breaks (月破), 真空 and 假空, and the day clash.
            useful_god (SixRelative | HexagramRole | None): The relative (六亲) that stands for the matter asked
                about, or 世 or 应 (用神). See `with_useful_god`.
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
            chart = replace(chart, lone_line=self.get_lone_line(changing))
        else:
            chart = replace(
                chart,
                lines=tuple(
                    self._with_change(line, changed, day_pillar) if is_changing else line
                    for line, changed, is_changing in zip(chart.lines, interp.transformed.lines, changing)
                ),
                inner_recitation=self.get_trigram_recitation(interp.lines[:3], interp.transformed.lines[:3]),
                outer_recitation=self.get_trigram_recitation(interp.lines[3:], interp.transformed.lines[3:]),
                three_harmonies=self.get_three_harmonies(interp.lines, interp.transformed.lines, changing),
                lone_line=self.get_lone_line(changing),
            )
        chart = replace(
            chart,
            lines=tuple(
                replace(line, clash_combination=self.get_clash_combination(line, day_pillar)) for line in chart.lines
            ),
            inner_outer_moving=any(changing[:3]) and any(changing[3:]),
            chaotic_moving=self.is_chaotic(changing),
        )
        chart = self._with_flying_and_hidden(chart)
        return self.with_useful_god(chart, useful_god) if useful_god is not None else chart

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
            clashed_by: tuple[int, ...] = ()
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
                clashed_by = tuple(
                    position
                    for position, (other, other_changing) in enumerate(zip(interp.lines, changing), start=1)
                    if other_changing and other is not line and other.branch.clashes(line.branch)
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
                    clashed_by=clashed_by,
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

    # 月令余气: the last month of a season keeps some of the season's phase (辰月之木, 未月之火, 戌月之金, 丑月之水)
    REMNANT_QI = {
        EarthlyBranch.Chen: FivePhase.WOOD,
        EarthlyBranch.Wei: FivePhase.FIRE,
        EarthlyBranch.Xu: FivePhase.METAL,
        EarthlyBranch.Chou: FivePhase.WATER,
    }

    def with_useful_god(self, chart: SixLinesChart, target: SixRelative | HexagramRole) -> SixLinesChart:
        """Return the chart with its useful god (用神), and the source (元神), taboo (忌神) and enemy (仇神) lines.

        《增删卜易》用神元神忌神仇神章: "不拘占何事，先看何爻为用神。" The useful god is every line with the relative
        (`GodRole.USEFUL`), or the line of 世 or 应. If no line of the cast has the relative (用神不上卦), it is
        found by `SixLinesRules.absent_useful`. The changed lines (变爻) with the relative are candidates too (see
        `UsefulOrigin.CHANGED`). If there is more than one candidate (两现), one is chosen by
        `SixLinesRules.useful_choice`. With both pillars, each source and taboo line gets `god_state`.

        Args:
            chart (SixLinesChart): A chart of a cast, as returned by `interpret`.
            target (SixRelative | HexagramRole): The relative (六亲) asked for, or 世 or 应.
        """
        day, month = chart.day_pillar, chart.month_pillar
        hidden_position = None
        if isinstance(target, HexagramRole):
            position = next(i for i, line in enumerate(chart.lines, start=1) if line.role is target)
            line = chart.lines[position - 1]
            candidate = SixLinesUsefulLine(position, UsefulOrigin.LINE, line.branch)
            useful = SixLinesUsefulGod(target, line.branch.phase, UsefulSource.LINE, (candidate,), candidate)
        elif positions := tuple(i for i, line in enumerate(chart.lines, start=1) if line.relative is target):
            phase = chart.lines[positions[0] - 1].branch.phase
            candidates = [SixLinesUsefulLine(i, UsefulOrigin.LINE, chart.lines[i - 1].branch) for i in positions]
            if chart.transformed is not None:
                candidates += [
                    SixLinesUsefulLine(i, UsefulOrigin.CHANGED, changed.branch)
                    for i, (line, changed) in enumerate(zip(chart.lines, chart.transformed.lines), start=1)
                    if line.status.is_changing and line.relative is not target and changed.relative is target
                ]
            chosen = self.choose_useful_line(chart, candidates)
            useful = SixLinesUsefulGod(target, phase, UsefulSource.LINE, tuple(candidates), chosen)
        else:  # 用神不上卦: a missing relative always has a hidden line
            hidden_position, hidden = next(
                (i, line.hidden)
                for i, line in enumerate(chart.lines, start=1)
                if line.hidden is not None and line.hidden.relative is target
            )
            phase = hidden.branch.phase
            source = UsefulSource.HIDDEN
            if self.rules.absent_useful is AbsentUseful.DAY_MONTH_THEN_HIDDEN:
                if day is not None and day.branch.phase == phase:
                    source = UsefulSource.DAY
                elif month is not None and month.branch.phase == phase:
                    source = UsefulSource.MONTH
            if source is UsefulSource.HIDDEN:
                candidate = SixLinesUsefulLine(hidden_position, UsefulOrigin.HIDDEN, hidden.branch)
                useful = SixLinesUsefulGod(target, phase, source, (candidate,), candidate)
            else:
                useful = SixLinesUsefulGod(target, phase, source, (), None)
        phase = useful.phase
        on_lines = useful.positions if useful.source is UsefulSource.LINE else ()
        lines = []
        for position, line in enumerate(chart.lines, start=1):
            god = GodRole.USEFUL if position in on_lines else GodRole.of(line.branch.phase, phase)
            hidden_line = line.hidden
            if hidden_line is not None:
                is_useful = useful.source is UsefulSource.HIDDEN and position == hidden_position
                hidden_god = GodRole.USEFUL if is_useful else GodRole.of(hidden_line.branch.phase, phase)
                hidden_line = replace(hidden_line, god=hidden_god)
            lines.append(replace(line, god=god, god_state=None, hidden=hidden_line))
        changed = [line.branch for line in (chart.transformed or chart).lines]
        if day is not None and month is not None:
            lines = [
                replace(line, god_state=self.get_god_state(lines, i, changed[i], day, month))
                if line.god in (GodRole.SOURCE, GodRole.TABOO)
                else line
                for i, line in enumerate(lines)
            ]
        return replace(chart, lines=tuple(lines), useful_god=useful)

    def _stage_at(self, phase: FivePhase, branch: EarthlyBranch) -> GrowthStage:
        """Return the stage of growth of a phase at a branch, whatever `SixLinesRules.growth_stages` reports."""
        return GrowthStage.of(phase, branch, earth_with_water=self.rules.earth_growth is EarthGrowth.WITH_WATER)

    @staticmethod
    def _is_overcome(branch: EarthlyBranch, attackers: Sequence[EarthlyBranch]) -> bool:
        return any(attacker.phase.overcomes == branch.phase for attacker in attackers)

    @staticmethod
    def _outcome(able: Sequence[object], unable: Sequence[object]) -> RuleOutcome:
        if able and unable:
            return RuleOutcome.CONFLICT
        if able:
            return RuleOutcome.EFFECTIVE
        return RuleOutcome.INEFFECTIVE if unable else RuleOutcome.INSUFFICIENT

    def has_qi(
        self,
        branch: EarthlyBranch,
        day: EarthlyBranch,
        month: EarthlyBranch,
        supporters: Sequence[EarthlyBranch] = (),
        changed: EarthlyBranch | None = None,
    ) -> bool:
        """Return whether a line has strength (有气), the opposite of 无气 in 休囚无气.

        The book uses 无气 without defining it, so this is an engineering approximation. A line has strength if any of
        these holds:

        - it is strong in the month (not 休囚, as for 日破)
        - the month keeps some of its phase (月令余气): 木 in 辰, 火 in 未, 金 in 戌, 水 in 丑
        - the day has its phase or generates it (日辰比扶、生扶)
        - the day or the month combines it (日月合扶)
        - its phase is at 长生 or 帝旺 on the day
        - an effective supporter has its phase or generates it: one that is strong in the month, or that the day has
          the phase of or generates. A supporter without strength does not count (有效生扶)
        - for a changing line, its changed line generates it (回头生)

        Args:
            branch (EarthlyBranch): The branch of the line.
            day (EarthlyBranch): The day branch.
            month (EarthlyBranch): The month branch.
            supporters (Sequence[EarthlyBranch]): The lines that can act on it: the other changing lines, and for a
                hidden line its flying line.
            changed (EarthlyBranch | None): For a changing line, the branch of its changed line.
        """
        phase = branch.phase

        def helps(other: FivePhase) -> bool:
            return other in (phase, phase.generated_by)

        def is_effective(supporter: EarthlyBranch) -> bool:
            return not self._is_weak(supporter, month) or day.phase in (supporter.phase, supporter.phase.generated_by)

        return (
            not self._is_weak(branch, month)
            or self.REMNANT_QI.get(month) == phase
            or helps(day.phase)
            or day.combines(branch)
            or month.combines(branch)
            or self._stage_at(phase, day) in (GrowthStage.LONG_LIFE, GrowthStage.PEAK)
            or any(helps(supporter.phase) and is_effective(supporter) for supporter in supporters)
            or (changed is not None and changed.phase.generates == phase)
        )

    def choose_useful_line(
        self, chart: SixLinesChart, candidates: Sequence[SixLinesUsefulLine]
    ) -> SixLinesUsefulLine | None:
        """Return the line to take as the useful god among `candidates` (两现), by `SixLinesRules.useful_choice`, or
        None if the rule cannot tell the best lines apart.

        A criterion that needs a pillar the chart does not have is left out. A changed line (变爻) is not a changing
        line, and only the day and the month can hurt it, since a changed line is acted on by nothing else.

        Args:
            chart (SixLinesChart): The chart.
            candidates (Sequence[SixLinesUsefulLine]): The lines with the useful god.
        """
        if len(candidates) == 1:
            return candidates[0]
        day, month = chart.day_pillar, chart.month_pillar
        moving = [line for line in chart.lines if line.status.is_changing]
        pillars = [pillar.branch for pillar in (day, month) if pillar is not None]

        def key(candidate: SixLinesUsefulLine) -> tuple[bool, ...]:
            branch = candidate.branch
            if candidate.origin is UsefulOrigin.CHANGED:
                is_changing = False
                hurt = self._is_overcome(branch, pillars)
                broken = month is not None and branch.clashes(month.branch)
                void = day is not None and branch in day.kong_wang()
            else:
                line = chart.lines[candidate.position - 1]
                is_changing = line.status.is_changing
                others = [other.branch for other in moving if other is not line]
                hurt = self._is_overcome(branch, [*pillars, *others])
                hurt |= line.change_relation is ChangeRelation.OVERCOMES  # 回头克
                broken, void = bool(line.is_month_broken), bool(line.is_void)
            strong = month is not None and not self._is_weak(branch, month.branch)
            classical = (strong, is_changing, not broken, not void, not hurt)
            match self.rules.useful_choice:
                case UsefulChoice.CLASSICAL:
                    return classical
                case UsefulChoice.VOID_OR_BROKEN:
                    return (void, broken, *classical)

        keys = [key(candidate) for candidate in candidates]
        best = [candidate for candidate, value in zip(candidates, keys) if value == max(keys)]
        return best[0] if len(best) == 1 else None

    def is_scattered(self, changed: EarthlyBranch, day: EarthlyBranch, month: EarthlyBranch) -> bool:
        """Return whether the day scatters a changed line (化散): the day clashes it, and by `SixLinesRules.scatter`
        the clash scatters it. With `ScatterRule.WEAK` the changed line must have no strength (`has_qi`), after
        动散章: "旺相者，冲之不散；有气者，冲之不散。"

        Args:
            changed (EarthlyBranch): The branch of the changed line.
            day (EarthlyBranch): The day branch.
            month (EarthlyBranch): The month branch.
        """
        if not changed.clashes(day):
            return False
        match self.rules.scatter:
            case ScatterRule.WEAK:
                return not self.has_qi(changed, day, month)
            case ScatterRule.EXCEPT_MONTH_BRANCH:
                return changed != month
            case ScatterRule.NEVER:
                return False

    def get_god_state(
        self,
        lines: Sequence[SixLinesChartLine],
        index: int,
        changed: EarthlyBranch,
        day_pillar: SexagenaryCycle,
        month_pillar: SexagenaryCycle,
    ) -> SixLinesGodState:
        """Return whether a source (元神) can generate the useful god, or a taboo (忌神) can overcome it.

        See `GodCondition` for the cases of 《增删卜易》元神忌神衰旺章 and how each is decided, and `RuleOutcome` for
        what they come to. The one conflict settled is `RuleResolution.CONTINUOUS_GENERATION`.

        Args:
            lines (Sequence[SixLinesChartLine]): The six lines of the cast, with `god` set.
            index (int): The index of the source or taboo line (0 for the bottom line).
            changed (EarthlyBranch): The branch of its changed line (变爻). Not used for a static line.
            day_pillar (SexagenaryCycle): The day pillar.
            month_pillar (SexagenaryCycle): The month pillar.
        """
        line = lines[index]
        branch, phase = line.branch, line.branch.phase
        day, month = day_pillar.branch, month_pillar.branch
        is_changing = line.status.is_changing
        others = [other for other in lines if other.status.is_changing and other is not line]
        moving = [other.branch for other in others]
        weak = self._is_weak(branch, month)
        supported = any(supporter.phase in (phase, phase.generated_by) for supporter in (day, month, *moving))
        hurt = self._is_overcome(branch, [day, month, *moving])
        has_qi = self.has_qi(branch, day, month, moving, changed if is_changing else None)
        day_stage = self._stage_at(phase, day)
        void_or_broken = bool(line.is_void) or bool(line.is_month_broken)
        changed_void = is_changing and changed in day_pillar.kong_wang()
        in_tomb = day_stage is GrowthStage.TOMB or any(self._stage_at(phase, b) is GrowthStage.TOMB for b in moving)
        ruin = scattered = False
        if is_changing:
            in_tomb |= self._stage_at(phase, changed) is GrowthStage.TOMB  # 化墓
            ruin = (
                self._stage_at(phase, changed) is GrowthStage.EXTINCTION  # 化绝
                or line.change_relation is ChangeRelation.OVERCOMES  # 化克
                or changed.clashes(month)  # 化破
            )
            scattered = self.is_scattered(changed, day, month)  # 化散
        moving_gods = {other.god for other in others}
        is_source = line.god is GodRole.SOURCE
        cases = {
            GodCondition.STRONG: not weak or branch in (day, month) or supported,
            GodCondition.CHANGES_INTO_SUPPORT: is_changing
            and (line.change_relation is ChangeRelation.GENERATES or line.progression is Progression.ADVANCE),
            GodCondition.LONG_LIFE_OR_PEAK: day_stage in (GrowthStage.LONG_LIFE, GrowthStage.PEAK),
            GodCondition.MOVES_WITH_TABOO: is_source and is_changing and GodRole.TABOO in moving_gods,
            GodCondition.MOVES_WITH_ENEMY: not is_source and is_changing and GodRole.ENEMY in moving_gods,
            GodCondition.STRONG_MOVING_VOID: not weak and is_changing and (bool(line.is_void) or changed_void),
            GodCondition.WEAK_AND_HURT: weak and hurt,
            GodCondition.WEAK_VOID_OR_BROKEN: is_source and weak and void_or_broken,
            GodCondition.STATIC_VOID_OR_BROKEN: not is_source and not is_changing and void_or_broken,
            GodCondition.WEAK_CHANGES_INTO_RETREAT: weak and line.progression is Progression.RETREAT,
            GodCondition.WEAK_AND_EXTINCT: not has_qi and day_stage is GrowthStage.EXTINCTION,
            GodCondition.IN_TOMB: in_tomb,
            GodCondition.CHANGES_INTO_RUIN: ruin and (weak or not is_source),
            GodCondition.MOVES_WITH_SOURCE: not is_source and is_changing and GodRole.SOURCE in moving_gods,
            GodCondition.CHANGES_INTO_SCATTER: scattered and (weak or not is_source),
        }
        able = tuple(case for case, applies in cases.items() if applies and case.enables)
        unable = tuple(case for case, applies in cases.items() if applies and not case.enables)
        if is_source and not able:
            unable += (GodCondition.NOT_STRONG,)  # 元神虽生用神，须要旺相，方能生得用神
        outcome, resolution = self._outcome(able, unable), None
        if outcome is RuleOutcome.CONFLICT:
            if GodCondition.MOVES_WITH_TABOO in able:
                outcome, resolution = RuleOutcome.EFFECTIVE, RuleResolution.CONTINUOUS_GENERATION
            elif GodCondition.MOVES_WITH_SOURCE in unable:
                outcome, resolution = RuleOutcome.INEFFECTIVE, RuleResolution.CONTINUOUS_GENERATION
        return SixLinesGodState(able=able, unable=unable, outcome=outcome, resolution=resolution)

    def _with_flying_and_hidden(self, chart: SixLinesChart) -> SixLinesChart:
        """Return the chart with the relation of each hidden line to its flying line (飞伏生克), and, with both
        pillars, whether it can come out."""
        lines = []
        moving = [line for line in chart.lines if line.status.is_changing]
        for line in chart.lines:
            hidden = line.hidden
            if hidden is not None:
                hidden = replace(hidden, flying_relation=FlyingRelation.of(hidden.branch.phase, line.branch.phase))
                if chart.day_pillar is not None and chart.month_pillar is not None:
                    others = [other.branch for other in moving if other is not line]
                    emergence, obstruction = self.get_hidden_cases(
                        hidden, line, others, chart.day_pillar.branch, chart.month_pillar.branch
                    )
                    outcome, resolution = self._outcome(emergence, obstruction), None
                    void_flying = obstruction == (HiddenObstruction.WEAK_WITHOUT_SUPPORT,) and bool(line.is_void)
                    if outcome is RuleOutcome.CONFLICT and void_flying:
                        outcome, resolution = RuleOutcome.EFFECTIVE, RuleResolution.VOID_FLYING
                    hidden = replace(
                        hidden,
                        emergence=emergence,
                        obstruction=obstruction,
                        outcome=outcome,
                        resolution=resolution,
                        can_emerge=outcome.is_able,
                    )
                line = replace(line, hidden=hidden)
            lines.append(line)
        return replace(chart, lines=tuple(lines))

    def get_hidden_cases(
        self,
        hidden: SixLinesHiddenLine,
        flying: SixLinesChartLine,
        moving: Sequence[EarthlyBranch],
        day: EarthlyBranch,
        month: EarthlyBranch,
    ) -> tuple[tuple[HiddenEmergence, ...], tuple[HiddenObstruction, ...]]:
        """Return the cases of 伏神有用 and of 伏神终不得出 that apply to a hidden line, from 《增删卜易》飞伏神章.

        See `HiddenEmergence` and `HiddenObstruction` for how each case is decided.

        Args:
            hidden (SixLinesHiddenLine): The hidden line, with its void and month break filled in.
            flying (SixLinesChartLine): The line above it (飞神).
            moving (Sequence[EarthlyBranch]): The branches of the changing lines other than the flying line.
            day (EarthlyBranch): The day branch.
            month (EarthlyBranch): The month branch.
        """
        phase, flying_phase = hidden.branch.phase, flying.branch.phase
        weak = self._is_weak(hidden.branch, month)
        by_day_or_month = phase.generated_by in (day.phase, month.phase)
        by_flying = flying_phase.generates == phase
        by_moving = any(branch.phase.generates == phase for branch in moving)
        flying_attacked = any(
            attacker.clashes(flying.branch) or attacker.phase.overcomes == flying_phase
            for attacker in (day, month, *moving)
        )
        flying_weak = (
            bool(flying.is_void)
            or bool(flying.is_month_broken)
            or self._is_weak(flying.branch, month)
            or self._stage_at(flying_phase, day) in (GrowthStage.TOMB, GrowthStage.EXTINCTION)
        )
        emergence = {
            HiddenEmergence.GENERATED_BY_DAY_OR_MONTH: by_day_or_month,
            HiddenEmergence.STRONG: not weak,
            HiddenEmergence.GENERATED_BY_FLYING: by_flying,
            HiddenEmergence.GENERATED_BY_MOVING: by_moving,
            HiddenEmergence.FLYING_ATTACKED: flying_attacked,
            HiddenEmergence.FLYING_WEAK: flying_weak,
        }
        obstruction = {
            HiddenObstruction.WEAK_WITHOUT_SUPPORT: not self.has_qi(
                hidden.branch, day, month, [*moving, flying.branch]
            ),
            HiddenObstruction.ATTACKED_BY_DAY_OR_MONTH: any(
                pillar.clashes(hidden.branch) or pillar.phase.overcomes == phase for pillar in (day, month)
            ),
            HiddenObstruction.OVERCOME_BY_STRONG_FLYING: not self._is_weak(flying.branch, month)
            and flying_phase.overcomes == phase,
            HiddenObstruction.TOMB_OR_EXTINCTION: any(
                self._stage_at(phase, branch) in (GrowthStage.TOMB, GrowthStage.EXTINCTION)
                for branch in (day, month, flying.branch)
            ),
            HiddenObstruction.WEAK_VOID_OR_BROKEN: weak and (bool(hidden.is_void) or bool(hidden.is_month_broken)),
        }
        return (
            tuple(case for case, applies in emergence.items() if applies),
            tuple(case for case, applies in obstruction.items() if applies),
        )

    def get_stage(self, phase: FivePhase, branch: EarthlyBranch) -> GrowthStage | None:
        """Return the stage of growth (十二长生) of a phase at a branch, or None if the stage is not in
        `SixLinesRules.growth_stages`."""
        stage = self._stage_at(phase, branch)
        return stage if stage in self.rules.growth_stages else None

    def _with_change(
        self, line: SixLinesChartLine, changed: SixLineLineInterp, day_pillar: SexagenaryCycle | None
    ) -> SixLinesChartLine:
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
            change_day_clash=changed_branch.clashes(day_pillar.branch) if day_pillar is not None else None,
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
    def get_clash_combination(
        line: SixLinesChartLine, day_pillar: SexagenaryCycle | None
    ) -> SixLinesClashCombination | None:
        """Return 冲中逢合, 合处逢冲 or 冲合并见 for a line of the cast that is both clashed and combined, otherwise
        None.

        The relations of the line are read from its fields: its own change (`recitation` 反吟 for 回头冲,
        `changes_into_combination` for 化合), the other changing lines (`clashed_by`, `combined_by`), the day and the
        month (`is_month_broken`, `day_combination`, `month_combination`). See `ClashCombination` for the kind.

        Args:
            line (SixLinesChartLine): A line of the cast, with its changes filled in.
            day_pillar (SexagenaryCycle | None): The day pillar, for the day clash (日冲) of the line.
        """
        clashes = [
            source
            for source, applies in (
                (RelationSource.CHANGE, line.recitation is Recitation.REVERSE),
                (RelationSource.MOVING, bool(line.clashed_by)),
                (RelationSource.DAY, day_pillar is not None and line.branch.clashes(day_pillar.branch)),
                (RelationSource.MONTH, bool(line.is_month_broken)),
            )
            if applies
        ]
        combinations = [
            source
            for source, applies in (
                (RelationSource.CHANGE, bool(line.changes_into_combination)),
                (RelationSource.MOVING, bool(line.combined_by)),
                (RelationSource.DAY, line.day_combination is not None),
                (RelationSource.MONTH, line.month_combination is not None),
            )
            if applies
        ]
        if not (clashes and combinations):
            return None
        clash, combination = clashes[0].distance, combinations[0].distance  # the sources are nearest first
        if clash < combination:
            kind = ClashCombination.CLASH_THEN_COMBINATION
        elif combination < clash:
            kind = ClashCombination.COMBINATION_THEN_CLASH
        else:
            kind = ClashCombination.UNORDERED
        return SixLinesClashCombination(tuple(clashes), tuple(combinations), kind)

    def is_chaotic(self, changing: Sequence[bool]) -> bool:
        """Return whether a chart moves in confusion (乱动): both trigrams have a changing line and at least
        `SixLinesRules.chaotic_moving_lines` lines change.

        Args:
            changing (Sequence[bool]): Whether each line is changing, starting from the bottom.
        """
        return any(changing[:3]) and any(changing[3:]) and sum(changing) >= self.rules.chaotic_moving_lines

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

        - a static line that is void is filled (冲实). 日辰章: "爻遇旬空，日辰冲起而为用，谓之冲空则实。"
        - a static line that is strong moves (暗动), and one that is weak is broken (日破). 暗动章:
          "静爻旺相，日辰冲之，为暗动……静爻休囚，日辰冲之，为日破。"
        - a changing line that is weak is scattered (冲散). 动散章:
          "旺相者，冲之不散；有气者，冲之不散；休囚者，间有冲散……"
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

        《增删卜易》旬空章: "旺不为空，动不为空……有日建动爻生扶者，亦不为空。月破为空，有气不动亦为空……真空为空。"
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
        if any(other.phase in supporting for other in (day_branch, *moving)):  # 有日建动爻生扶者，亦不为空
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
