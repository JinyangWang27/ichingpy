from ichingpy.enum.mixed_enum import MixEnum


class TrigramPosition(MixEnum):
    """The position of a trigram in a hexagram: the upper trigram (上卦, 外卦) or the lower trigram (下卦, 内卦)."""

    UPPER = 1, "上卦"
    """The upper trigram, lines 4 to 6 from the bottom."""
    LOWER = 2, "下卦"
    """The lower trigram, lines 1 to 3 from the bottom."""

    @property
    def other(self) -> "TrigramPosition":
        """The other position."""
        return TrigramPosition.LOWER if self is TrigramPosition.UPPER else TrigramPosition.UPPER

    @classmethod
    def of_line(cls, line: int) -> "TrigramPosition":
        """Return the position of the trigram that holds a line.

        Args:
            line (int): The line, from 1 at the bottom to 6 at the top.
        """
        if not 1 <= line <= 6:
            raise ValueError(f"A line is from 1 to 6, not {line}")
        return cls.LOWER if line <= 3 else cls.UPPER
