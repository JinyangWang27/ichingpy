from pydantic import field_validator

from ichingpy.model.interpretation.hexagram.base import HexagramInterpretationBase
from ichingpy.model.interpretation.judgement import JudgementText
from ichingpy.model.interpretation.line.iching_line import IChingLineInterp
from ichingpy.model.interpretation.trigram.iching_trigram import IChingTrigramInterp


class IChingHexagramInterp(HexagramInterpretationBase[IChingTrigramInterp, IChingLineInterp]):
    name: str
    text: str
    image: str
    lines: list[IChingLineInterp]
    use: IChingLineInterp | None = None  # 乾用九，坤用六

    @field_validator("lines", mode="before")
    @classmethod
    def create_trigram(cls, value: dict[str, dict[str, str]]) -> list[IChingLineInterp]:
        interp_list = [IChingLineInterp.model_validate(v) for v in value.values()]
        assert len(interp_list) == 6, "Hexagram must have 6 lines."
        return interp_list

    def get_lines(self) -> list[IChingLineInterp]:
        return self.lines

    def __repr__(self) -> str:
        # The interpretation of a transformed hexagram has no transformed interpretation of its own.
        transformed: IChingHexagramInterp | None = getattr(self, "transformed", None)
        hexagram_names = self.name
        if transformed is not None and transformed.name != self.name:
            hexagram_names = f"{self.name} -> {transformed.name}"
        graph_repr = "\n".join(repr(line) for line in self.lines[::-1])
        text = ""
        for line in self.lines:
            if line.is_transform:
                text += f"{line.name} {line.text}\n"
        return f"{hexagram_names}\n{self.text}\n{self.image}\n{graph_repr}\n{text}"

    def get_judgement(self) -> str:
        """Return the text that decides the judgement, depending on the number of changing lines.

        When two lines are returned, the main one is last.
        """
        return "\n".join(text.text for text in self.get_judgement_texts())

    def get_judgement_texts(self) -> tuple[JudgementText, ...]:
        """Return the texts that decide the judgement with their sources, depending on the number of changing lines.

        When one of two texts is the main one, it is last.
        """
        changing = [line for line in self.lines if line.is_transform]

        match len(changing):
            # 凡卦的六爻皆不可变，就用筮得之卦的卦辞判断吉凶；
            case 0:
                return (self._hexagram_judgement(),)

            # 若筮得之卦（本卦）中有一爻可变，就用本卦的这一爻的爻辞判断吉凶；
            case 1:
                return (self._line_judgement(changing[0]),)

            # 本卦有二爻可变，用上一爻的爻辞为主来判断吉凶；
            case 2:
                lower, upper = changing
                return (self._line_judgement(lower, is_main=False), self._line_judgement(upper))

            # 三爻可变，则用本卦及之卦的卦辞相结合判断吉凶；
            case 3:
                return (self._hexagram_judgement(), self.transformed._hexagram_judgement())

            # 四爻可变，则用之卦中不变的二爻爻辞，并以下爻的爻辞为主来判断吉凶；
            case 4:
                lower, upper = self._unchanged_lines_of_transformed()
                return (
                    self.transformed._line_judgement(upper, is_main=False),
                    self.transformed._line_judgement(lower),
                )

            # 五爻可变，用之卦中不变的一爻爻辞判断吉凶；
            case 5:
                return (self.transformed._line_judgement(self._unchanged_lines_of_transformed()[0]),)

            # 六爻皆可变，乾坤二卦用“用爻”的爻辞判断吉凶，其他卦则用之卦的卦辞来判断吉凶
            case _:
                if self.use is not None:
                    return (self._line_judgement(self.use),)
                return (self.transformed._hexagram_judgement(),)

    def _hexagram_judgement(self) -> JudgementText:
        return JudgementText(hexagram=self.name, line=None, text=self.text, is_main=True)

    def _line_judgement(self, line: IChingLineInterp, is_main: bool = True) -> JudgementText:
        return JudgementText(hexagram=self.name, line=line.name, text=line.text, is_main=is_main)

    def _unchanged_lines_of_transformed(self) -> list[IChingLineInterp]:
        """Return the lines of the transformed hexagram (之卦) that did not change, from the bottom."""
        return [
            transformed_line
            for line, transformed_line in zip(self.lines, self.transformed.lines)
            if not line.is_transform
        ]

    @property
    def transformed(self) -> "IChingHexagramInterp":
        if hasattr(self, "_transformed"):
            return self._transformed
        raise AttributeError("Transformed Hexagram interpretation not set.")

    @transformed.setter
    def transformed(self, value: "IChingHexagramInterp") -> None:
        self._transformed = value
