from dataclasses import dataclass
from typing import Any, Self

from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.language import Language
from ichingpy.enum.line_status import LineStatus
from ichingpy.enum.palace import Palace
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.enum.stem import HeavenlyStem
from ichingpy.model.interpretation.line.six_line_line import format_six_line
from ichingpy.model.sexagenary_cycle import SexagenaryCycle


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

    def render(self, lang: str = "zh") -> str:
        """Return the chart as text, with the top line first. The transformed chart is not included.

        Args:
            lang (str): "zh" or "en". The global display language is not used.
        """
        language = Language(lang)
        return "\n".join(
            format_six_line(language, line.status, line.stem, line.branch, line.relative, line.role, line.spirit)
            for line in self.lines[::-1]
        )

    def __str__(self) -> str:
        return self.render()

    def to_dict(self) -> dict[str, Any]:
        """Return the chart, ready for JSON."""
        return {
            "palace": self.palace.to_dict(),
            "lines": [line.to_dict() for line in self.lines],
            "day_pillar": self.day_pillar.to_dict() if self.day_pillar else None,
            "transformed": self.transformed.to_dict() if self.transformed else None,
        }
