# Readings and charts (解卦与排盘)

`interpret()` returns a complete, read-only result and does not change the hexagram, so one hexagram can have both results.

`interpret()` 返回完整的只读结果，不会修改卦象，因此同一个卦可以同时解卦和排盘。

```python
from datetime import datetime

import ichingpy as icp

dt = datetime(2026, 12, 16, 12)
hexagram = icp.Hexagram.from_datetime(dt)
day_pillar = icp.FourPillars.from_datetime(dt).day

reading = icp.IChingDivinationEngine().interpret(hexagram)
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=day_pillar)
```

## I-Ching reading (解卦)

```python
for text in reading.judgement:
    print(text.hexagram, text.line, text.text, text.is_main)
```

`judgement` has the texts that decide the judgement, depending on the number of changing lines. `line` is `None` for the text of a hexagram. `is_main` is `False` if another text is more important. The texts are only available in Chinese.

`judgement` 是根据动爻数量选出的断语。`line` 为 `None` 时表示卦辞；`is_main` 为 `False` 时，以另一条为主。

## Six Lines chart (六爻排盘)

```python
print(chart.render())
print(chart.render(lang="en"))

for line in chart.lines:  # from the bottom line (从初爻开始)
    print(line.branch.label, line.relative.label, line.is_void)
```

The spirits (六神) and void lines (空亡) need `day_pillar`. Without it, `spirit` and `is_void` are `None`.

六神和空亡需要 `day_pillar`。不传入时，`spirit` 和 `is_void` 为 `None`。

`chart.transformed` is the chart of the transformed hexagram, or `None` if no line changes. Its relatives (六亲) use the palace of the original hexagram, and it has no roles (世应) or spirits.

`chart.transformed` 是变卦的排盘，没有动爻时为 `None`。变卦的六亲按本卦的卦宫计算，不装世应和六神。

## Export (导出)

Both results have `to_dict()`. See [Export to JSON](export.md).

两种结果都可以用 `to_dict()` 导出，见[导出为 JSON](export.md)。
