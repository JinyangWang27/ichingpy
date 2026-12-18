# %%
from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.six_lines_chart import SixLinesChart, SixLinesChartLine
from ichingpy.enum import HeavenlyStem
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.palace import Palace
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.interpretation.hexagram.six_line_hexagram import SixLineHexagramInterp
from ichingpy.model.interpretation.line.six_line_line import SixLineLineInterp
from ichingpy.model.interpretation.trigram.six_line_trigram import SixLineTrigramInterp
from ichingpy.model.sexagenary_cycle import SexagenaryCycle
from ichingpy.model.trigram import Trigram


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

    def assign_interpretations(self, hexagram: Hexagram) -> tuple[SixLineTrigramInterp, SixLineTrigramInterp]:
        lines = [SixLineLineInterp(status=line.status) for line in hexagram.lines]
        return SixLineTrigramInterp(lines=lines[:3]), SixLineTrigramInterp(lines=lines[3:])

    def interpret(self, hexagram: Hexagram, day_pillar: SexagenaryCycle | None = None) -> SixLinesChart:
        """Return the chart of a hexagram. The hexagram is not changed.

        Args:
            hexagram (Hexagram): The hexagram.
            day_pillar (SexagenaryCycle | None): The day pillar, needed for the spirits (六神) and void lines (空亡).
        """
        interp = self._create_interpretation(hexagram, hexagram.get_transformed())
        if day_pillar is not None:
            self.assign_spirits(interp, day_pillar.stem)
        changes = any(line.is_transform for line in interp.lines)
        transformed = self._create_chart(interp.transformed, day_pillar, transformed=None) if changes else None
        return self._create_chart(interp, day_pillar, transformed)

    def _create_chart(
        self, interp: SixLineHexagramInterp, day_pillar: SexagenaryCycle | None, transformed: SixLinesChart | None
    ) -> SixLinesChart:
        lines = tuple(
            SixLinesChartLine(
                status=line.status,
                stem=line.stem,
                branch=line.branch,
                relative=line.relative,
                role=line.role,
                spirit=line.spirit,
                is_void=line.is_kong_wang(day_pillar) if day_pillar is not None else None,
            )
            for line in interp.lines
        )
        return SixLinesChart(palace=interp.palace, lines=lines, day_pillar=day_pillar, transformed=transformed)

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
