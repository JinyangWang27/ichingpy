# %%
import importlib.resources
import json
from functools import cache
from typing import Any, ClassVar

from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.iching_reading import IChingReading
from ichingpy.enum.language import Language
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.interpretation.hexagram.iching_hexagram import IChingHexagramInterp


@cache
def load_iching_texts(language: Language) -> dict[str, Any]:
    """Return the texts of the 64 hexagrams in a language, keyed by the line values from the bottom.

    The result is shared between calls, so it must not be changed.

    Args:
        language (Language): The language of the texts.

    Returns:
        dict[str, Any]: The `hexagrams` entry of `data/iching_zh.json` or `data/iching_en.json`.
    """
    path = importlib.resources.files("ichingpy").joinpath("data", f"iching_{language.value}.json")
    with path.open(encoding="utf8") as f:
        hexagrams: dict[str, Any] = json.load(f)["hexagrams"]
    return hexagrams


class IChingDivinationEngine(DivinationEngineBase):
    """Read a hexagram with the texts of the I-Ching (周易), in Chinese or English.

    The English texts are James Legge's translation (The Sacred Books of the East, vol. XVI, 1882), which is in the
    public domain: its Text for the hexagram and line texts (卦辞, 爻辞), and its Appendix II for the images
    (大象, 小象). `data/iching_en.json` names the source and the transcription errors that were corrected.
    """

    display_language: ClassVar[Language] = Language.CHINESE
    """The language of engines created without one. `ichingpy.set_language()` changes it."""

    def __init__(self, language: str | None = None) -> None:
        """Create an engine.

        Args:
            language (str | None): "zh" or "en". With None, the engine follows `display_language` when it reads.
        """
        self.language: Language | None = None if language is None else Language(language)

    @classmethod
    def set_language(cls, language: str) -> None:
        """Set the language of engines created without one.

        Args:
            language (str): "zh" or "en".
        """
        cls.display_language = Language(language)

    def get_language(self) -> Language:
        """Return the language that the engine reads in now."""
        return self.language if self.language is not None else type(self).display_language

    def interpret(self, hexagram: Hexagram) -> IChingReading:
        """Return the reading of a hexagram. The hexagram is not changed."""
        return IChingReading.from_interpretation(self._create_interpretation(hexagram, hexagram.get_transformed()))

    def execute(self, hexagram: Hexagram) -> None:
        """Set the interpretation of a hexagram, replacing any other interpretation."""
        hexagram.interpretation = self._create_interpretation(hexagram, hexagram.transformed)

    def _create_interpretation(self, hexagram: Hexagram, transformed: Hexagram) -> IChingHexagramInterp:
        texts = load_iching_texts(self.get_language())
        interpretation = self._execute_inner(hexagram, texts)
        interpretation.transformed = self._execute_inner(transformed, texts)
        return interpretation

    @staticmethod
    def _execute_inner(hexagram: Hexagram, texts: dict[str, Any]) -> IChingHexagramInterp:
        key = str(tuple([v % 2 for v in hexagram.values]))
        interp = IChingHexagramInterp.model_validate(texts[key])
        for line, line_interp in zip(hexagram.lines, interp.lines):
            line_interp.status = line.status
        return interp
