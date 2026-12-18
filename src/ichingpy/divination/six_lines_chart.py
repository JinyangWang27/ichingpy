from dataclasses import dataclass
from typing import Any, Self

from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.day_clash import DayClash
from ichingpy.enum.language import Language
from ichingpy.enum.line_status import LineStatus
from ichingpy.enum.palace import Palace
from ichingpy.enum.role import HexagramRole
from ichingpy.enum.seasonal_strength import SeasonalStrength
from ichingpy.enum.six_relative import SixRelative
from ichingpy.enum.six_spirit import SixSpirit
from ichingpy.enum.stem import HeavenlyStem
from ichingpy.model.interpretation.line.six_line_line import format_six_line
from ichingpy.model.sexagenary_cycle import SexagenaryCycle


@dataclass(frozen=True)
class SixLinesHiddenLine:
    """A hidden line (伏神).

    It is a line of the first hexagram of the palace (本宫首卦) whose relative (六亲) is missing from the chart.
    """

    stem: HeavenlyStem
    branch: EarthlyBranch
    relative: SixRelative

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {
            "stem": self.stem.to_dict(),
            "branch": self.branch.to_dict(),
            "phase": self.branch.phase.to_dict(),
            "relative": self.relative.to_dict(),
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
    """暗动 or 日破 if the day branch clashes this static line, otherwise None.

    It is also None without a day pillar or a month pillar, for a changing line, and for a transformed chart.
    """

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
        }

    def render_marks(self, language: Language) -> str:
        """Return 月破 and 暗动 or 日破 as text, or an empty string."""
        marks: list[str] = []
        if self.is_month_broken:
            marks.append("MONTH_BREAK" if language is Language.ENGLISH else "月破")
        if self.day_clash is not None:
            marks.append(self.day_clash.name if language is Language.ENGLISH else self.day_clash.label)
        return " ".join(marks)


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

    def render(self, lang: str = "zh") -> str:
        """Return the chart as text, with the top line first. The transformed chart is not included.

        The hidden lines (伏神) are shown in a column after the spirits. 月破, 暗动 and 日破 are shown at the end of
        the line.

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
            "transformed": self.transformed.to_dict() if self.transformed else None,
        }
