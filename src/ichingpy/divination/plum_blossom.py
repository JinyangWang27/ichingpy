from collections.abc import Iterable

from ichingpy.divination.base import DivinationEngineBase
from ichingpy.divination.plum_blossom_cast import PlumBlossomCast
from ichingpy.divination.plum_blossom_chart import PlumBlossomChart, season_month
from ichingpy.divination.plum_blossom_omens import PlumBlossomOmen
from ichingpy.divination.plum_blossom_rules import PlumBlossomRules
from ichingpy.enum.branch import EarthlyBranch
from ichingpy.enum.posture import Posture
from ichingpy.model.hexagram import Hexagram


class PlumBlossomDivinationEngine(DivinationEngineBase):
    """Make Plum Blossom charts (梅花易数排卦): the original, nuclear and transformed hexagrams, the body and use
    trigrams, how each trigram relates to the body, the strength of each trigram by season (卦气), the parties of the
    body and the use (体党, 用党) and their support (生体, 生用), the outside omens (外应) and the timing of the outcome
    (应期).

    Args:
        rules (PlumBlossomRules | None): The conventions where schools differ. The default is `PlumBlossomRules()`.
    """

    def __init__(self, rules: PlumBlossomRules | None = None):
        self.rules = PlumBlossomRules() if rules is None else rules

    def interpret(
        self,
        source: PlumBlossomCast | Hexagram,
        month: EarthlyBranch | None = None,
        *,
        omens: Iterable[PlumBlossomOmen] = (),
        posture: Posture | None = None,
    ) -> PlumBlossomChart:
        """Return the chart of a cast, or of a hexagram with exactly one moving line. The source is not changed.

        Args:
            source (PlumBlossomCast | Hexagram): A Plum Blossom cast, or a hexagram cast another way.
            month (EarthlyBranch | None): The month branch for the strength by season (卦气). Without it, a time cast
                gives its month by `PlumBlossomRules.month_basis`, and any other source has no month.
            omens (Iterable[PlumBlossomOmen]): The outside omens (外应) met during the cast, such as a list. A single
                omen must be in a list too.
            posture (Posture | None): What the one who casts was doing (行, 立, 坐 and so on), for the timing of the
                outcome (应期).

        Raises:
            ValueError: If the hexagram does not have exactly one moving line, since body and use (体用) are only
                defined for one.
            TypeError: If an omen is not a `PlumBlossomOmen`.
        """
        if isinstance(source, PlumBlossomCast):
            statuses = tuple(line.status for line in source.hexagram.lines)
            month = season_month(source, self.rules) if month is None else month
            return PlumBlossomChart(
                statuses=statuses, rules=self.rules, cast=source, month=month, omens=tuple(omens), posture=posture
            )
        statuses = tuple(line.status for line in source.lines)
        return PlumBlossomChart(statuses=statuses, rules=self.rules, month=month, omens=tuple(omens), posture=posture)
