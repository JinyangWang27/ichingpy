from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.plum_blossom_cast import PlumBlossomCast
from ichingpy.divination.plum_blossom_chart import PlumBlossomChart, season_month
from ichingpy.divination.plum_blossom_rules import PlumBlossomRules
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.model.hexagram import Hexagram


class PlumBlossomDivinationEngine(DivinationEngineBase):
    """Make Plum Blossom charts (梅花易数排卦): the original, nuclear and transformed hexagrams, the body and use
    trigrams, how each trigram relates to the body, the strength of each trigram by season (卦气), the parties of
    the body and the use (体党, 用党) and their support (生体, 生用).

    Args:
        rules (PlumBlossomRules | None): The conventions where schools differ. The default is `PlumBlossomRules()`.
    """

    def __init__(self, rules: PlumBlossomRules | None = None):
        self.rules = PlumBlossomRules() if rules is None else rules

    def interpret(self, source: PlumBlossomCast | Hexagram, month: EarthlyBranch | None = None) -> PlumBlossomChart:
        """Return the chart of a cast, or of a hexagram with exactly one moving line. The source is not changed.

        Args:
            source (PlumBlossomCast | Hexagram): A Plum Blossom cast, or a hexagram cast another way.
            month (EarthlyBranch | None): The month branch for the strength by season (卦气). Without it, a time cast
                gives its month by `PlumBlossomRules.month_basis`, and any other source has no month.

        Raises:
            ValueError: If the hexagram does not have exactly one moving line, since body and use (体用) are only
                defined for one.
        """
        if isinstance(source, PlumBlossomCast):
            statuses = tuple(line.status for line in source.hexagram.lines)
            month = season_month(source, self.rules) if month is None else month
            return PlumBlossomChart(statuses=statuses, rules=self.rules, cast=source, month=month)
        return PlumBlossomChart(statuses=tuple(line.status for line in source.lines), rules=self.rules, month=month)
