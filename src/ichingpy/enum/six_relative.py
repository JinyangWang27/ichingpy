from ichingpy.enum.mixed_enum import MixEnum


class SixRelative(MixEnum):
    """The six relatives (六亲) of a line in a Six Lines (六爻) chart.

    A line's relative comes from how the phase (五行) of its branch relates to the phase of the hexagram's palace
    (卦宫): 生我者为父母, 我生者为子孙, 克我者为官鬼, 我克者为妻财, 比和者为兄弟. In a changed hexagram (变卦) the
    relatives are read against the original hexagram's palace.

    `SixLinesDivinationEngine` sets `SixLinesChartLine.relative` (and `SixLinesHiddenLine.relative` for a hidden
    line) when it builds a chart, and a relative can be passed as the useful god (用神) to
    `SixLinesDivinationEngine.interpret()` or `with_useful_god()`.
    """

    PARENTS = 1, "父母"
    """父母: the branch's phase generates the palace's phase (生我)."""
    SIBLINGS = 2, "兄弟"
    """兄弟: the branch has the palace's phase (比和)."""
    OFFICIALS = 3, "官鬼"
    """官鬼: the branch's phase overcomes the palace's phase (克我)."""
    WEALTH = 4, "妻财"
    """妻财: the palace's phase overcomes the branch's phase (我克)."""
    CHILDREN = 5, "子孙"
    """子孙: the palace's phase generates the branch's phase (我生)."""
