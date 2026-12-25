from ichingpy.enum.mixed_enum import MixEnum


class RelationSource(MixEnum):
    """What clashes (冲) or combines (合) a line, from the line itself outwards.

    The order is the one `ClashCombination` uses: the line's own change, then another changing line of the cast,
    then the day and the month, which act on the whole cast from outside.
    """

    CHANGE = 1, "变爻"
    """The line's own changed line: 回头冲 (爻动化冲) or 化合 (爻动化合)."""
    MOVING = 2, "动爻"
    """Another changing line of the cast: 爻与爻冲 or 爻与爻合. A static line clashes and combines nothing."""
    DAY = 3, "日辰"
    """The day branch: 日冲 or 日合."""
    MONTH = 4, "月建"
    """The month branch: 月冲 (月破) or 月合."""

    @property
    def distance(self) -> int:
        """How far the source is from the line: 0 for its own change, 1 for another changing line, and 2 for the day
        and the month, which are equally far."""
        return min(self.value - 1, 2)


class ClashCombination(MixEnum):
    """Which of a clash (冲) and a combination (合) of the same line came first.

    《增删卜易》 names two cases. 六冲章, 午月丙辰日占出外经商贸易得恒之豫: "世爻酉金，化卯相冲，乃反吟之卦。幸辰日
    合之，冲中逢合" (another online copy reads 世爻酉金化卯木相冲，乃是反复之卦). 童试章: "世与父爻，动而逢冲，若得
    日月动爻相合者，谓之冲中逢合". 增删黄金策千金赋, on "合遭破以无功": "旧注爻相合，如两人同心，事必克济。若日月
    动爻冲克者，则为合处逢冲。" (this passage is not checked against a source text).

    In 恒之豫 the clash is the line's own change (化卯相冲) and the combination comes from the day (辰日合之). In
    千金赋 the lines combine each other (爻相合) and the clash comes from the day, the month or a changing line.
    童试章 does not say where the clash comes from (动而逢冲); read alone, it would call every changing line that is
    clashed and then combined by the day, the month or a changing line 冲中逢合. Here the first relation is taken to
    be the one nearer the line (its own change, then another changing line), and what it meets (逢) to come from
    further out (another changing line, the day, the month). So a line that only the day or the month clashes is
    合处逢冲 if another changing line combines it, and 冲合并见 if the day clashes it and only the month combines
    it, or the other way round. The kind is decided by the nearest source of each relation, in the order of
    `RelationSource`. The text names no case where both come from the same distance, so those are `UNORDERED`. This
    order of nearness is a reading of the three passages; the book does not state it as a rule.
    """

    CLASH_THEN_COMBINATION = 1, "冲中逢合"
    """The clash is nearer the line than the combination: the line is clashed, then combined. 散而复聚: 六冲章's
    trader "去而复反者三次，尽在中途发货", and 童试章 "冲中逢合，弃而仍收"."""
    COMBINATION_THEN_CLASH = 2, "合处逢冲"
    """The combination is nearer the line than the clash: the line is combined, then clashed. 合遭破以无功: the
    combination is broken now (千金赋: "须防小人挑唆", not checked against a source text)."""
    UNORDERED = 3, "冲合并见"
    """The nearest clash and the nearest combination come from the same distance. With the stems and branches of 纳甲
    this happens only with one from the day and one from the month (a line clashed by one changing line and combined by
    another never occurs). The book does not say which came first, so neither name is given."""
