from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.plum_blossom_cast import PlumBlossomCast
from ichingpy.divination.plum_blossom_chart import PlumBlossomChart
from ichingpy.divination.plum_blossom_rules import PlumBlossomRules
from ichingpy.model.hexagram import Hexagram


class PlumBlossomDivinationEngine(DivinationEngineBase):
    """Make Plum Blossom charts (梅花易数排卦): the original, nuclear and transformed hexagrams, the body and use
    trigrams, and how each trigram relates to the body.

    Args:
        rules (PlumBlossomRules | None): The conventions where schools differ. The default is `PlumBlossomRules()`.
    """

    def __init__(self, rules: PlumBlossomRules | None = None):
        self.rules = PlumBlossomRules() if rules is None else rules

    def interpret(self, source: PlumBlossomCast | Hexagram) -> PlumBlossomChart:
        """Return the chart of a cast, or of a hexagram with exactly one moving line. The source is not changed.

        Args:
            source (PlumBlossomCast | Hexagram): A Plum Blossom cast, or a hexagram cast another way.

        Raises:
            ValueError: If the hexagram does not have exactly one moving line, since body and use (体用) are only
                defined for one.
        """
        if isinstance(source, PlumBlossomCast):
            statuses = tuple(line.status for line in source.hexagram.lines)
            return PlumBlossomChart(statuses=statuses, rules=self.rules, cast=source)
        return PlumBlossomChart(statuses=tuple(line.status for line in source.lines), rules=self.rules)
