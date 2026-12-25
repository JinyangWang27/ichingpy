# Plum Blossom casting (梅花易数起卦)

`PlumBlossomCaster` casts a hexagram as in 《梅花易数》. It supports the time cast (年月日时起卦) and casts from two
or three numbers. The other casts of the book, such as from characters (字占), sounds (声音占) or things seen
(物数占), are not supported yet.

`PlumBlossomCaster` 按《梅花易数》起卦，目前支持年月日时起卦和两数、三数起卦，字占、声音占、物数占等尚未支持。

Every cast has exactly one moving line. The cast records how it was made, and `hexagram` gives the original
hexagram (本卦).

## From the time (年月日时起卦)
The year branch number (子 is 1), the lunar month and day and the hour branch number give the hexagram:

- upper trigram (上卦): (year + month + day) mod 8
- lower trigram (下卦): (year + month + day + hour) mod 8
- moving line (动爻): (year + month + day + hour) mod 6

A remainder of 0 counts as 8 or 6. The example 观梅占 of the book, 辰年十二月十七日申时, is 16 January 2025 at 16:00:

```python
from datetime import datetime

import ichingpy as icp

cast = icp.PlumBlossomCaster().from_datetime(datetime(2025, 1, 16, 16, 0))
cast.numbers  # (5, 12, 17, 9)
cast.upper_trigram.name, cast.lower_trigram.name, cast.moving_line  # ('兑', '离', 1)
hexagram = cast.hexagram  # 革 -> 咸
hexagram.get_nuclear()  # 姤
```

The same cast from a lunar date:
```python
cast = icp.PlumBlossomCaster().from_lunar(icp.EarthlyBranch.Chen, 12, 17, icp.EarthlyBranch.Shen)
```

## From numbers (报数起卦)
The first number gives the upper trigram and the second the lower trigram. Two numbers take the moving line from
their sum. Three numbers take it from the sum of all three by default, or from the third alone.

```python
cast = icp.PlumBlossomCaster().from_numbers(28, 36)  # 震 over 震, moving line 4
rules = icp.PlumBlossomRules(three_number_line=icp.ThreeNumberLine.THIRD)
cast = icp.PlumBlossomCaster(rules).from_numbers(7, 5, 3)  # 艮 over 巽, moving line 3
```

## Rules (规则)
Where schools differ, `PlumBlossomRules` chooses:

| Rule | Default | Other choice |
| --- | --- | --- |
| `year_boundary` | 春节换年 (lunar year, as in the book) | 立春换年 |
| `leap_month` | 闰月按本月 | 闰月按下月 |
| `day_boundary` | 子初换日 (23:00, as for `FourPillars`) | 子正换日 (midnight) |
| `three_number_line` | 总数取爻 | 第三数取爻 |
| `numbers_add_hour` | `False` | `True` adds the hour branch number to the moving line |

`Hexagram.from_datetime()` is a different method (八字起卦): it uses the branches of the four pillars, with the month
branch and the 立春 year. It is unchanged.
