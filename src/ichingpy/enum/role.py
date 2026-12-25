from ichingpy.enum.mixed_enum import MixEnum


class HexagramRole(MixEnum):
    """The role of a line in a Six Lines (六爻) chart: 世 or 应.

    Each hexagram has one 世 line, which stands for the asker, and one 应 line, three places away, which stands for
    the other party or the matter. `SixLinesDivinationEngine` places them by the hexagram's place in its palace (安世应)
    and sets `SixLinesChartLine.role`; the other four lines, and every line of `chart.transformed`, have no role
    (`None`). A role can also be passed as the useful god (用神) to `SixLinesDivinationEngine.interpret()` or
    `with_useful_god()`.
    """

    SUBJECT = 0, "世"
    """世: the line that stands for the asker."""
    OBJECT = 1, "应"
    """应: the line three places from 世, for the other party or the matter."""
