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
from ichingpy.enum.void_kind import VoidKind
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

    《增删卜易》旬空章: "旺不为空，动不为空，有日建动爻生扶者不为空，动而化空……皆不为空。月破为空，有气不动亦为空……
    真空为空。" A void line of the cast is 假空 if, in this order:

    1. it is changing (动不为空), otherwise
    2. the day clash fills it (冲实, 冲空则实), otherwise
    3. it is 真空 if the month breaks it (月破为空), otherwise
    4. it is 假空 if its strength is in `SixLinesRules.void_strong` (旺不为空), otherwise
    5. it is 假空 if the day or another changing line generates it or has its phase (有日建动爻生扶者不为空), otherwise
    6. it is 真空 (有气不动亦为空, 真空为空).

    The text gives no order between the cases. Here a changing line or 冲实 outweighs 月破, and 月破 outweighs support.

    In a transformed chart, a void line at a changing position is 假空 (动而化空), and the other lines have None.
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
            "void_kind": self.void_kind.to_dict() if self.void_kind else None,
        }

    def render_marks(self, language: Language) -> str:
        """Return 月破, 真空 or 假空, and the day clash as text, or an empty string."""
        marks: list[str] = []
        if self.is_month_broken:
            marks.append("MONTH_BREAK" if language is Language.ENGLISH else "月破")
        if self.void_kind is not None:
            marks.append(self.void_kind.name if language is Language.ENGLISH else self.void_kind.label)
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

        The hidden lines (伏神) are shown in a column after the spirits. 月破, 真空 or 假空, and the day clash (暗动,
        日破, 冲实, 冲散) are shown at the end of the line.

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
