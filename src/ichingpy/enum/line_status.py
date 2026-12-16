from enum import Enum
from typing import Any


class LineStatus(Enum):
    """An Enum representing the status of a line in a hexagram.

    Attributes:
        CHANGING_YANG (int): A solid line that is changing to a broken line.
        STATIC_YIN (int): A static broken line, representing dark, feminine, etc.
        STATIC_YANG (int): A static solid line, representing light, masculine, etc.
        CHANGING_YIN (int): A broken line that is changing to a solid line.
    """

    CHANGING_YIN = 0
    STATIC_YANG = 1
    STATIC_YIN = 2
    CHANGING_YANG = 3

    @property
    def label(self) -> str:
        """str: The Chinese name of the status."""
        match self:
            case LineStatus.CHANGING_YIN:
                return "老阴"
            case LineStatus.STATIC_YANG:
                return "少阳"
            case LineStatus.STATIC_YIN:
                return "少阴"
            case LineStatus.CHANGING_YANG:
                return "老阳"

    @property
    def is_changing(self) -> bool:
        """bool: Whether the line changes (动爻)."""
        return self in (LineStatus.CHANGING_YIN, LineStatus.CHANGING_YANG)

    @property
    def symbol(self) -> str:
        """str: The line as text, such as "----- O -> -- --"."""
        match self:
            case LineStatus.CHANGING_YIN:
                return "-- -- X -> -----"
            case LineStatus.STATIC_YANG:
                return "-----"
            case LineStatus.STATIC_YIN:
                return "-- --"
            case LineStatus.CHANGING_YANG:
                return "----- O -> -- --"

    def to_dict(self) -> dict[str, Any]:
        """Return the name, value and Chinese label, ready for JSON."""
        return {"name": self.name, "value": self.value, "label": self.label}

    @property
    def opposite(self) -> "LineStatus":
        """Get the opposite status of the current status."""
        match self:
            case LineStatus.CHANGING_YIN:
                return LineStatus.CHANGING_YANG
            case LineStatus.STATIC_YANG:
                return LineStatus.STATIC_YIN
            case LineStatus.STATIC_YIN:
                return LineStatus.STATIC_YANG
            case LineStatus.CHANGING_YANG:
                return LineStatus.CHANGING_YIN
