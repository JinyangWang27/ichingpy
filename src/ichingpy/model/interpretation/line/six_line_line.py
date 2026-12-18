from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.language import Language
from ichingpy.enum.line_status import LineStatus
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.enum.stem import HeavenlyStem
from ichingpy.model.interpretation.line.base import LineInterpretationBase
from ichingpy.model.sexagenary_cycle import SexagenaryCycle


def format_six_line(
    language: Language,
    status: LineStatus,
    stem: HeavenlyStem | None,
    branch: EarthlyBranch | None,
    relative: SixRelative | None,
    role: HexagramRole | None,
    spirit: SixSpirit | None,
    hidden: str = "",
) -> str:
    """Return a line of a Six Lines chart as text. Parts that are None are left out.

    `hidden` is put between the spirit and the relative, for the hidden line (伏神) column of a chart.
    """
    match language:
        case Language.ENGLISH:
            spirit_text = f"{spirit.name.ljust(14)} " if spirit is not None else ""
            stem_text = f"{stem.name.ljust(4)} ({stem.value}) " if stem is not None else ""
            branch_text = f"{branch.name_en.ljust(4)} " if branch is not None else ""
            relative_text = f"{relative.name.ljust(9)}" if relative is not None else ""
            role_text = f" {role.name.ljust(7)}" if role is not None else ""
        case Language.CHINESE:
            spirit_text = f"{spirit.label} " if spirit is not None else ""
            stem_text = f"{stem.label} " if stem is not None else ""
            branch_text = f"{branch.label_with_phase} " if branch is not None else ""
            relative_text = f"{relative.label} " if relative is not None else ""
            role_text = f" {role.label} " if role is not None else ""
    return f"{spirit_text}{hidden}{relative_text}{stem_text}{branch_text}{status.symbol}{role_text}"


class SixLineLineInterp(LineInterpretationBase):
    def __repr__(self) -> str:
        return format_six_line(
            self.display_language,
            self.status,
            getattr(self, "_stem", None),
            getattr(self, "_branch", None),
            getattr(self, "_relative", None),
            self.role,
            self.spirit,
        )

    @property
    def stem(self) -> HeavenlyStem:
        """The HeavenlyStem associated with the Line."""
        return self._stem

    @stem.setter
    def stem(self, value: HeavenlyStem) -> None:
        """Set the HeavenlyStem associated with the Line."""
        self._stem = value

    @property
    def branch(self) -> EarthlyBranch:
        """The EarthlyBranch associated with the Line."""
        return self._branch

    @branch.setter
    def branch(self, value: EarthlyBranch) -> None:
        """Set the EarthlyBranch associated with the Line."""
        self._branch = value

    @property
    def relative(self) -> SixRelative:
        """The relative associated with the line, w.r.t. to the Palace"""
        return self._relative

    @relative.setter
    def relative(self, value: SixRelative) -> None:
        """Set the relative.
        装六亲"""
        self._relative = value

    @property
    def role(self) -> HexagramRole | None:
        """The role (世应) of the line in the hexagram."""
        return self._role if hasattr(self, "_role") else None

    @role.setter
    def role(self, value: HexagramRole) -> None:
        """Set the role (世应) of the line in the hexagram."""
        self._role = value

    def is_kong_wang(self, day_pillar: SexagenaryCycle) -> bool:
        """Return True if this line's branch is void (空亡) relative to the day pillar.

        Args:
            day_pillar (SexagenaryCycle): The day pillar determining the current 旬.

        Returns:
            bool: True if the line's branch is one of the two void branches.
        """
        return self.branch in day_pillar.kong_wang()

    @property
    def spirit(self) -> SixSpirit | None:
        """The six spirit (六神) assigned to the line based on the day's Heavenly Stem."""
        return self._spirit if hasattr(self, "_spirit") else None

    @spirit.setter
    def spirit(self, value: SixSpirit) -> None:
        """Set the six spirit (六神) of the line."""
        self._spirit = value
