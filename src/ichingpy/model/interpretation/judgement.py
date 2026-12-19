from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class JudgementText:
    """A text that decides the judgement of a reading (断语)."""

    hexagram: str
    """The name of the hexagram that the text is from."""
    line: str | None
    """The name of the line, such as 九二 (Nine Two in English), or None for the text of the hexagram (卦辞)."""
    text: str
    is_main: bool
    """False if another text is more important."""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields, ready for JSON."""
        return {"hexagram": self.hexagram, "line": self.line, "text": self.text, "is_main": self.is_main}
