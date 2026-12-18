# Readings and charts (解卦与排盘)

`interpret()` returns a complete, read-only result and does not change the hexagram, so one hexagram can have both results.

`interpret()` 返回完整的只读结果，不会修改卦象，因此同一个卦可以同时解卦和排盘。

```python
from datetime import datetime

import ichingpy as icp

dt = datetime(2026, 12, 16, 12)
hexagram = icp.Hexagram.from_datetime(dt)
pillars = icp.FourPillars.from_datetime(dt)

reading = icp.IChingDivinationEngine().interpret(hexagram)
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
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

### Hidden lines (伏神)

When a relative (六亲) is missing from the hexagram, it is taken from the first hexagram of the palace (本宫首卦) and hides under the line at the same position. `line.hidden` has its stem, branch and relative, and `render()` shows it in a column after the spirits. Hidden lines need no pillar.

本卦缺某一六亲时，取本宫首卦（八纯卦）同位之爻为伏神，伏于本卦该爻之下。`line.hidden` 为伏神的干支与六亲，`render()` 将其显示在六神之后的一列。伏神不需要日月。

Every hexagram has an earth line in its outer trigram, and the other four phases appear once in each first hexagram, so a missing relative always hides under exactly one line.

每个卦的外卦都有土爻，而八纯卦中其余四行各只出现一次，所以缺失的六亲总是只伏于一爻之下。

### The month and the day (月建与日辰)

With `month_pillar`, each line has:

- `strength`: the strength of its phase in the month (旺相休囚死)
- `is_month_broken`: whether the month branch clashes it (月破)

With both `month_pillar` and `day_pillar`, a static line that the day branch clashes (日冲) has `day_clash`: `DayClash.HIDDEN_MOVEMENT` (暗动) if it is strong, otherwise `DayClash.DAY_BREAK` (日破). Changing lines and the lines of `chart.transformed` have no `day_clash`. `render()` shows 月破, 暗动 and 日破 at the end of the line.

传入 `month_pillar` 后，每爻有 `strength`（旺相休囚死）和 `is_month_broken`（月破）。同时传入 `month_pillar` 和 `day_pillar` 后，被日辰所冲的静爻有 `day_clash`：旺相为暗动，休囚为日破。动爻和变卦各爻没有 `day_clash`。`render()` 在爻后显示月破、暗动和日破。

```python
for line in chart.lines:
    print(line.branch.label, line.strength, line.is_month_broken, line.day_clash)
```

Schools differ on some cases. The defaults follow 增删卜易, and `SixLinesRules` changes them:

各家对部分情形看法不同。默认依《增删卜易》，可用 `SixLinesRules` 修改：

```python
rules = icp.SixLinesRules(
    strong=frozenset({icp.SeasonalStrength.PROSPEROUS, icp.SeasonalStrength.STRONG}),  # 旺相为强（默认）
    month_break_is_weak=True,  # 月破之爻不论五行旺衰，皆为弱（默认）
    void_lines_can_be_clashed=True,  # 旬空之爻同样论暗动、日破（默认）
)
chart = icp.SixLinesDivinationEngine(rules).interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
```

- `strong`: the strengths that count as strong for 暗动 (旺相为强的范围)
- `month_break_is_weak`: only matters for earth lines, since 辰戌 and 丑未 clash but have the same phase. With `False`, a 辰 line in a 戌 month is strong by phase, so a 戌 day moves it (只影响土爻：辰戌、丑未相冲而五行相同)
- `void_lines_can_be_clashed`: with `False`, a void line has no `day_clash`. The day can clash a void branch only on days with stem 戊 or 己 (为 `False` 时，旬空之爻不论日冲；只有戊、己日的日支会冲到空亡之支)

The breaking of a changing line by the day (冲散) and the end of a void (出空) are not included.

动爻逢日冲（冲散）与出空尚未实现。

`chart.transformed` is the chart of the transformed hexagram, or `None` if no line changes. Its relatives (六亲) use the palace of the original hexagram, and it has no roles (世应), spirits, hidden lines or day clash. Its lines do have `strength` and `is_month_broken`.

`chart.transformed` 是变卦的排盘，没有动爻时为 `None`。变卦的六亲按本卦的卦宫计算，不装世应、六神和伏神，也不论暗动日破，但有旺相休囚死和月破。

## Export (导出)

Both results have `to_dict()`. See [Export to JSON](export.md).

两种结果都可以用 `to_dict()` 导出，见[导出为 JSON](export.md)。
