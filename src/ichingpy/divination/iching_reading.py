from dataclasses import dataclass
from typing import Any, Self

from ichingpy.enum.line_status import LineStatus
from ichingpy.model.interpretation.hexagram.iching_hexagram import IChingHexagramInterp
from ichingpy.model.interpretation.judgement import JudgementText


@dataclass(frozen=True)
class IChingReadingLine:
    """A line (爻) of an I-Ching reading."""

    status: LineStatus
    name: str
    text: str
    image: str

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {"status": self.status.to_dict(), "name": self.name, "text": self.text, "image": self.image}


@dataclass(frozen=True)
class IChingReading:
    """The texts of a hexagram in the I-Ching, in Chinese or English (James Legge's translation, 1882)."""

    name: str
    text: str
    """The text of the hexagram (卦辞)."""
    image: str
    """The image of the hexagram (大象)."""
    lines: tuple[IChingReadingLine, ...]
    """The six lines, starting from the bottom."""
    judgement: tuple[JudgementText, ...]
    """The texts that decide the judgement, depending on the number of changing lines."""
    transformed: Self | None
    """The reading of the transformed hexagram (之卦), or None if no line changes."""

    @classmethod
    def from_interpretation(cls, interpretation: IChingHexagramInterp) -> Self:
        """Create a reading from an interpretation that has its transformed interpretation."""
        changes = any(line.is_transform for line in interpretation.lines)
        return cls(
            name=interpretation.name,
            text=interpretation.text,
            image=interpretation.image,
            lines=tuple(
                IChingReadingLine(status=line.status, name=line.name, text=line.text, image=line.image or "")
                for line in interpretation.lines
            ),
            judgement=interpretation.get_judgement_texts(),
            transformed=cls.from_interpretation(interpretation.transformed) if changes else None,
        )

    def render(self) -> str:
        """Return the reading as text, with the top line first."""
        name = self.name if self.transformed is None else f"{self.name} -> {self.transformed.name}"
        changing = [f"{line.name} {line.text}" for line in self.lines if line.status.is_changing]
        return "\n".join([name, self.text, self.image, *(line.status.symbol for line in self.lines[::-1]), *changing])

    def __str__(self) -> str:
        return self.render()

    def to_dict(self) -> dict[str, Any]:
        """Return the reading, ready for JSON."""
        return {
            "name": self.name,
            "text": self.text,
            "image": self.image,
            "lines": [line.to_dict() for line in self.lines],
            "judgement": [text.to_dict() for text in self.judgement],
            "transformed": self.transformed.to_dict() if self.transformed else None,
        }
