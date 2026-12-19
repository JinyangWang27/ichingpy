from typing import Any

from pydantic import model_validator

from ichingpy.enum.line_status import LineStatus
from ichingpy.model.interpretation.line.base import LineInterpretationBase


class IChingLineInterp(LineInterpretationBase):
    name: str
    text: str
    image: str | None

    @model_validator(mode="before")
    @classmethod
    def create_line_status(cls, value: dict[str, Any]) -> dict[str, Any]:
        # A copy, because the texts are shared between engines.
        name = value["name"]
        assert name is not None
        if "九" in name or "Nine" in name:
            return {**value, "status": LineStatus.STATIC_YANG}
        if "六" in name or "Six" in name:
            return {**value, "status": LineStatus.STATIC_YIN}
        return value

    def __repr__(self) -> str:
        return self.status.symbol
