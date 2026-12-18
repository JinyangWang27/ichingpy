from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.mixed_enum import MixEnum

# The branch of 长生 (long life) of each phase. 土 is placed by `SixLinesRules.earth_growth`.
LONG_LIFE: dict[FivePhase, EarthlyBranch] = {
    FivePhase.METAL: EarthlyBranch.Si,
    FivePhase.WOOD: EarthlyBranch.Hai,
    FivePhase.WATER: EarthlyBranch.Shen,
    FivePhase.FIRE: EarthlyBranch.Yin,
}


class GrowthStage(MixEnum):
    """The twelve stages of growth (十二长生) of a phase at a branch.

    《增删卜易》生旺墓绝章: "金长生在巳，旺在酉，墓在丑，绝在寅。木长生在亥，旺在卯，墓在未，绝在申。火长生在寅，
    旺在午，墓在戌，绝在亥。水、土长生在申，旺在子，墓在辰，绝在巳。" The stages run forward from 长生, one branch
    each. The same chapter names all twelve but says "余得验者，只验生旺墓绝，其余不验", so a chart reports only the
    stages in `SixLinesRules.growth_stages`.
    """

    LONG_LIFE = 1, "长生"
    BATHING = 2, "沐浴"
    CAPPING = 3, "冠带"
    OFFICE = 4, "临官"
    PEAK = 5, "帝旺"
    DECLINE = 6, "衰"
    SICKNESS = 7, "病"
    DEATH = 8, "死"
    TOMB = 9, "墓"
    EXTINCTION = 10, "绝"
    CONCEPTION = 11, "胎"
    NURTURE = 12, "养"

    @classmethod
    def of(cls, phase: FivePhase, branch: EarthlyBranch, *, earth_with_water: bool = True) -> "GrowthStage":
        """Return the stage of a phase at a branch.

        Args:
            phase (FivePhase): The phase, for example the phase of a line.
            branch (EarthlyBranch): The branch, for example the day branch.
            earth_with_water (bool): Whether 土 follows 水 (长生在申), as in 增删卜易, or 火 (长生在寅).
        """
        if phase is FivePhase.EARTH:
            phase = FivePhase.WATER if earth_with_water else FivePhase.FIRE
        return cls((branch.value - LONG_LIFE[phase].value) % 12 + 1)
