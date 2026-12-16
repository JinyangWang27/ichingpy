# %%
import importlib.resources
import json

from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.iching_reading import IChingReading
from ichingpy.model.hexagram import Hexagram
from ichingpy.model.interpretation.hexagram.iching_hexagram import IChingHexagramInterp


class IChingDivinationEngine(DivinationEngineBase):
    def __init__(self) -> None:
        self._load_interpretation_data()

    def _load_interpretation_data(self) -> None:
        # The texts are only available in Chinese.
        with importlib.resources.files("ichingpy").joinpath("data", "iching_zh.json").open(encoding="utf8") as f:
            self._data = json.load(f)["hexagrams"]

    def interpret(self, hexagram: Hexagram) -> IChingReading:
        """Return the reading of a hexagram. The hexagram is not changed."""
        return IChingReading.from_interpretation(self._create_interpretation(hexagram, hexagram.get_transformed()))

    def execute(self, hexagram: Hexagram) -> None:
        """Set the interpretation of a hexagram, replacing any other interpretation."""
        hexagram.interpretation = self._create_interpretation(hexagram, hexagram.transformed)

    def _create_interpretation(self, hexagram: Hexagram, transformed: Hexagram) -> IChingHexagramInterp:
        interpretation = self._execute_inner(hexagram)
        interpretation.transformed = self._execute_inner(transformed)
        return interpretation

    def _execute_inner(self, hexagram: Hexagram) -> IChingHexagramInterp:
        key = str(tuple([v % 2 for v in hexagram.values]))
        interp = IChingHexagramInterp.model_validate(self._data[key])
        for line, line_interp in zip(hexagram.lines, interp.lines):
            line_interp.status = line.status
        return interp
