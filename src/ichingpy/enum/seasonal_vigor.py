from ichingpy.enum.mixed_enum import MixEnum


class SeasonalVigor(MixEnum):
    """Whether a trigram is flourishing or declining in the month of the cast (卦气盛衰) in Plum Blossom (梅花易数).

    《梅花易数》 names two states only, 盛 and 衰. Which seasonal strength (旺相休囚死) counts as 衰 is set by
    `PlumBlossomRules.declining_season`. A trigram in neither is `NEITHER`.
    """

    FLOURISHING = 1, "盛"
    """The trigram has the phase of the month (旺): "盛者如春震、巽、秋乾、兑，夏离，冬坎，四季之月坤、艮是也"."""
    DECLINING = 2, "衰"
    """The trigram is declining, by `PlumBlossomRules.declining_season`."""
    NEITHER = 3, "不盛不衰"
    """The book names the trigram neither 盛 nor 衰 in this month."""
