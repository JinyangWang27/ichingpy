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

With both `month_pillar` and `day_pillar`, a line that the day branch clashes (日冲) has `day_clash`:

- `DayClash.HIDDEN_MOVEMENT` (暗动): a strong static line
- `DayClash.DAY_BREAK` (日破): a weak static line
- `DayClash.CLASH_FILLED` (冲实): a void static line, whatever its strength (冲空则实)
- `DayClash.SCATTERED` (冲散): a weak changing line. A strong changing line has no `day_clash`.

The lines of `chart.transformed` have no `day_clash`.

传入 `month_pillar` 后，每爻有 `strength`（旺相休囚死）和 `is_month_broken`（月破）。同时传入 `month_pillar` 和 `day_pillar` 后，被日辰所冲之爻有 `day_clash`：静爻旺相为暗动，休囚为日破，旬空为冲实（冲空则实，不论旺衰）；动爻休囚为冲散，旺相则不散。变卦各爻没有 `day_clash`。

```python
for line in chart.lines:
    print(line.branch.label, line.strength, line.is_month_broken, line.day_clash)
```

### Void lines: 真空 and 假空 (旬空)

With both pillars, a void line has `void_kind`: `VoidKind.TRUE_VOID` (真空) if it really counts as void, or `VoidKind.FALSE_VOID` (假空) if it is void in name only. This follows 《增删卜易》旬空章: "旺不为空，动不为空，有日建动爻生扶者不为空，动而化空、伏而旺相皆不为空。月破为空，有气不动亦为空，伏而被克亦为空，真空为空。" A void line is, in this order:

1. 假空 if it is changing (动不为空)
2. 假空 if the day clash fills it (冲实)
3. 真空 if the month breaks it (月破为空)
4. 假空 if it is 旺 in the month (旺不为空)
5. 假空 if the day or a changing line generates it or has its phase (有日建动爻生扶者不为空)
6. 真空 otherwise (有气不动亦为空)

The text gives no order between these cases; this is the order used. In `chart.transformed`, a void line at a changing position is 假空 (动而化空). A hidden line (伏神) also has `is_void`, `strength`, `is_month_broken` and `void_kind`: a void hidden line is 假空 if it is strong (伏而旺相), and 真空 otherwise. `render()` shows 真空 or 假空 at the end of the line, before the day clash.

同时传入两柱后，旬空之爻有 `void_kind`：真空或假空。依《增删卜易》旬空章，按以上顺序判断：动爻为假空；冲实为假空；月破为真空；旺为假空；日辰或动爻生扶为假空；其余为真空（有气不动亦为空）。原文没有给出各条的先后，此处的顺序是本库的取舍。变卦中动爻所化的空爻为假空（动而化空）。伏神也有 `is_void`、`strength`、`is_month_broken` 和 `void_kind`：伏而旺相为假空，否则为真空。

真空 here means "really void". 增删卜易 also uses 真空 in a narrow sense, for a void line whose phase is dead (死) in the month (春土、夏金、秋木、三冬逢火是真空); those lines are 真空 here too.

此处"真空"取广义，即确实为空。《增删卜易》另有狭义的真空（春土、夏金、秋木、三冬逢火），在此同样判为真空。

The end of a void (出空, 填实) is a prediction of when, not a part of the chart, so it is not included.

出空、填实是应期的推断，不属于排盘，故不实现。

### Schools (流派)

Schools differ on some cases. The defaults follow 增删卜易, and `SixLinesRules` changes them:

各家对部分情形看法不同。默认依《增删卜易》，可用 `SixLinesRules` 修改：

```python
rules = icp.SixLinesRules(
    strong=frozenset({icp.SeasonalStrength.PROSPEROUS, icp.SeasonalStrength.STRONG}),  # 旺相为强（默认）
    month_break_is_weak=True,  # 月破之爻不论五行旺衰，皆为弱（默认）
    void_day_clash=icp.VoidDayClash.FILLED,  # 旬空之爻逢日冲为冲实（默认）
    scatter=icp.ScatterRule.WEAK,  # 动爻休囚逢日冲为冲散（默认）
    void_strong=frozenset({icp.SeasonalStrength.PROSPEROUS}),  # 旺不为空（默认）
)
chart = icp.SixLinesDivinationEngine(rules).interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
```

- `strong`: the strengths that count as strong for 暗动, 冲散 and hidden void lines (旺相为强的范围)
- `month_break_is_weak`: only matters for earth lines, since 辰戌 and 丑未 clash but have the same phase. With `False`, a 辰 line in a 戌 month is strong by phase, so a 戌 day moves it (只影响土爻：辰戌、丑未相冲而五行相同)
- `void_day_clash`: `FILLED` gives 冲实. `BY_STRENGTH` treats a void line like any other static line (暗动 or 日破), and `IGNORED` gives it no `day_clash`. The day can clash a void branch only on days with stem 戊 or 己 (`BY_STRENGTH` 旬空之爻照常论暗动日破，`IGNORED` 不论日冲；只有戊、己日的日支会冲到空亡之支)
- `scatter`: `WEAK` scatters a weak changing line, decided as for 日破. 增删卜易 says even these are rarely scattered (休囚者间有冲散，亦千百中之一二也), so `NEVER` follows it strictly. `EXCEPT_MONTH_BRANCH` scatters every changing line unless its branch is the month branch, after 《易冒》: "动爻遇日辰相冲，苟非月建，则谓之散。" (`WEAK` 休囚者散；`NEVER` 不散；`EXCEPT_MONTH_BRANCH` 依《易冒》，非月建者皆散)
- `void_strong`: the strengths that make a static void line 假空. 增删卜易 names only 旺, and says a line that merely has some strength is still void (有气不动亦为空). Add 相 to read 旺 as 旺相 (旺不为空；若以旺相论，加入相)

`chart.transformed` is the chart of the transformed hexagram, or `None` if no line changes. Its relatives (六亲) use the palace of the original hexagram, and it has no roles (世应), spirits, hidden lines or day clash. Its lines do have `strength`, `is_month_broken` and, at changing positions, `void_kind`.

`chart.transformed` 是变卦的排盘，没有动爻时为 `None`。变卦的六亲按本卦的卦宫计算，不装世应、六神和伏神，也不论日冲，但有旺相休囚死、月破，以及动爻所化空爻的假空。

## Export (导出)

Both results have `to_dict()`. See [Export to JSON](export.md).

两种结果都可以用 `to_dict()` 导出，见[导出为 JSON](export.md)。
