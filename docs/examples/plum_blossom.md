# Plum Blossom (梅花易数)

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

## Body and use (体用与生克)
`PlumBlossomDivinationEngine` makes the chart of a cast: the original, nuclear and transformed hexagrams (本互变),
the body and use trigrams (体用), and how each of the other trigrams relates to the body (比和, 生体, 体生, 克体,
体克). The trigram with the moving line is the use (用卦) and the other is the body (体卦). The nuclear trigram on the
body's side is the body nuclear (体互), the one on the use's side the use nuclear (用互), and the trigram of the
transformed hexagram on the use's side the transformed use (变卦).

`PlumBlossomDivinationEngine` 排出本卦、互卦、变卦，定体用，并给出用卦、体互、用互、变卦与体卦的五行生克。

For 观梅占:
```python
cast = icp.PlumBlossomCaster().from_lunar(icp.EarthlyBranch.Chen, 12, 17, icp.EarthlyBranch.Shen)
chart = icp.PlumBlossomDivinationEngine().interpret(cast)
chart.body.name, chart.body.phase.label  # ('兑', '金')
chart.use.name, chart.use_relation.label  # ('离', '克体')
chart.body_nuclear.name, chart.body_nuclear_relation.label  # ('乾', '比和')
chart.use_nuclear.name, chart.use_nuclear_relation.label  # ('巽', '体克')
chart.transformed_use.name, chart.transformed_use_relation.label  # ('艮', '生体')
chart.to_dict()  # ready for JSON
```

| Trigram | 观梅占 | Relation to the body |
| --- | --- | --- |
| `body` (体卦) | 兑金 | |
| `use` (用卦) | 离火 | 克体 |
| `body_nuclear` (体互) | 乾金 | 比和 |
| `use_nuclear` (用互) | 巽木 | 体克 |
| `transformed_use` (变卦) | 艮土 | 生体 |

A hexagram cast another way can also be charted, if it has exactly one moving line: body and use are not defined
for more or fewer. The hexagrams and trigrams are made anew on each access, so changing one does not change the
chart. The strength of the trigrams by season (卦气), 体党 and 用党, the images (类象), outside omens (外应) and timing
(应期) are not included yet.

## Rules (规则)
Where schools differ, `PlumBlossomRules` chooses:

| Rule | Default | Other choice |
| --- | --- | --- |
| `year_boundary` | 春节换年 (lunar year, as in the book) | 立春换年 |
| `leap_month` | 闰月按本月 | 闰月按下月 |
| `day_boundary` | 子初换日 (23:00, as for `FourPillars`) | 子正换日 (midnight) |
| `three_number_line` | 总数取爻 | 第三数取爻 |
| `numbers_add_hour` | `False` | `True` adds the hour branch number to the moving line |
| `pure_nuclear` | 互其变卦 (乾为天 and 坤为地 take the nuclear hexagram of the transformed hexagram) | 乾坤自互 |

`Hexagram.from_datetime()` is a different method (八字起卦): it uses the branches of the four pillars, with the month
branch and the 立春 year. It is unchanged.
