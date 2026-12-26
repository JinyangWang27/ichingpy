# I-Ching Python
[![pypi](https://img.shields.io/pypi/v/ichingpy)](https://pypi.org/project/ichingpy/)
[![downloads](https://img.shields.io/pypi/dm/ichingpy)](https://pypi.org/project/ichingpy/)
[![codecov](https://codecov.io/gh/JinyangWang27/ichingpy/branch/main/graph/badge.svg?token=T27TSAL7BC)](https://codecov.io/gh/JinyangWang27/ichingpy)
[![license](https://img.shields.io/badge/license-MIT-g)](https://github.com/JinyangWang27/ichingpy/blob/main/LICENSE)

[汉语文档由此](https://github.com/JinyangWang27/ichingpy/blob/main/README_CN.md)

## Description
A typed Python library for the I-Ching (周易): hexagrams, the Four Pillars (八字), and three methods of divination:
I-Ching readings, Six Lines charts (六爻) and Plum Blossom charts (梅花易数).

The concepts are typed enums and pydantic models, and the stems and branches do modular arithmetic. Where schools
differ, the convention is a rule that you can change. The charts report the facts that the classical books name, and
the tests include the books' worked examples. The library makes no judgment of good or bad fortune.

### Features

1. Hexagrams from yarrow stalks, three coins or a datetime; the random casts take an optional `rng` (such as
   `Random(42)`) for repeatable results
2. Four Pillars (八字) from a datetime, with exact solar terms
3. Arithmetic on the Heavenly Stems and Earthly Branches (干支)
4. I-Ching readings (解卦), with the judgement chosen by the number of changing lines
5. Six Lines charts (六爻排盘), following 《增删卜易》 by default:
   - relatives, subject and object (世应), spirits, void lines, and hidden lines (伏神) with their relation to the
     line they hide under (飞伏生克)
   - with the month and day: strengths in the month, month breaks (月破), the day clash (暗动, 日破, 冲实, 冲散) and
     真空 or 假空, and whether a hidden line can come out (伏神得出)
   - the useful god (用神) with its 元神, 忌神 and 仇神, and 两现
   - changes (回头生克, 进神退神, 反吟伏吟), 六冲 and 六合, clashes and combinations (合起, 合绊, 冲中逢合, 合处逢冲),
     三合局, the stages of growth (十二长生), and 独发, 独静 and 乱动
   - the conventions where schools differ in `SixLinesRules`
6. Plum Blossom charts (梅花易数), following 《梅花易数》:
   - casts from the time, from two or three numbers, or from a thing and its direction (not yet from characters,
     sounds or the number of things seen)
   - body and use (体用) with the nuclear and transformed trigrams
   - the strength by season (卦气旺衰), the parties and support (体党用党, 生体生用)
   - the trigram images (八卦类象), outside omens (外应) and candidates for the timing (应期)
   - the conventions where schools differ in `PlumBlossomRules`
7. Export to JSON with `to_dict()`
8. Chinese and English display. The English I-Ching texts are James Legge's public-domain translation (1882). The
   Plum Blossom labels and images are in Chinese only.

## Installation

> pip install ichingpy

Python 3.12 or later is required. When upgrading from an earlier version, see the
[changelog](https://github.com/JinyangWang27/ichingpy/blob/main/CHANGELOG.md).

## Help

See the [documentation](https://jinyangwang27.github.io/ichingpy/en/) for more details.

## Examples

The default display language is Chinese. Switch to English:

```python
import ichingpy as icp
icp.set_language("en")
```

### Four Pillars (八字)

```python
from datetime import datetime

icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 0))
#> Jia(1) Chen(5) Ding(4) Chou(2) Gui(10) Mao(4) Gui(10) Hai(12)
icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 30))
#> Yi(2) Si(6) Wu(5) Yin(3) Gui(10) Mao(4) Gui(10) Hai(12)
```

The year pillar changes at the exact moment of 立春, the month pillar at the exact moment of each 节, and the day
pillar at 23:00. In 2025, 立春 was on 3 February at 22:10, not on the usual 4 February. A datetime without a time
zone is Beijing time (UTC+8); one with a time zone is converted to Beijing time.

### Generate a hexagram (起卦)

```python
from random import Random

icp.Hexagram.from_yarrow_stalks()
icp.Hexagram.from_three_coins(rng=Random(42))  # the same seed gives the same hexagram

dt = datetime(2022, 3, 31, 11)
hexagram = icp.Hexagram.from_datetime(dt)
```

### I-Ching reading (解卦)

`interpret()` returns a read-only result and does not change the hexagram.

```python
reading = icp.IChingDivinationEngine().interpret(hexagram)
print(reading)
"""
Méng -> Wèi Jì
Măng (indicates that in the case which it presupposes) there will be progress and success. I do not (go and) seek the youthful and inexperienced, but he comes and seeks me. When he shows (the sincerity that marks) the first recourse to divination, I instruct him. If he apply a second and third time, that is troublesome; and I do not instruct the troublesome. There will be advantage in being firm and correct.
(The trigram representing) a mountain, and beneath it that for a spring issuing forth form Măng. The superior man, in accordance with this, strives to be resolute in his conduct and nourishes his virtue.
-----
-- --
-- -- X -> -----
-- --
-----
-- --
Six Four The fourth SIX, divided, (shows its subject as if) bound in chains of ignorance. There will be occasion for regret.
"""
```

`reading.judgement` has the texts that decide the judgement.

### Six Lines chart (六爻排盘)

The day pillar is needed for the spirits (六神) and void lines (空亡). The month pillar is needed for the strengths
(旺相休囚死) and month breaks (月破). The day clash (暗动, 日破, 冲实, 冲散) and 真空 or 假空 need both.

```python
pillars = icp.FourPillars.from_datetime(dt)
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
print(chart.render(lang="en"))
"""
WHITE_TIGER                    PARENTS  Bing (3) Yin  (3 ) WOOD  -----
FLYING_SNAKE                   OFFICIALSBing (3) Zi   (1 ) WATER -- --
HOOK_KIRIN     (WEALTH Ji You) CHILDREN Bing (3) Xu   (11) EARTH -- -- X -> ----- SUBJECT
VERMILION_BIRD                 SIBLINGS Wu   (5) Wu   (7 ) FIRE  -- --
AZURE_DRAGON                   CHILDREN Wu   (5) Chen (5 ) EARTH -----
BLACK_TORTOISE                 PARENTS  Wu   (5) Yin  (3 ) WOOD  -- -- OBJECT
"""
```

The second column is the hidden line (伏神): this hexagram has no wealth line, so the wealth line of the palace's
first hexagram hides under line 4. `chart.transformed` is the chart of the transformed hexagram (变卦).

The chart also has:

- for each changing line, its relation to its changed line (回头生克, 进神退神, 化墓, 化绝, 反吟, 伏吟)
- for each line, its stage of growth against the day (十二长生) and its combinations with the day and month (合起, 合绊)
- for the whole hexagram, 六冲, 六合, the 反吟 or 伏吟 of each trigram, 三合局, and 独发 or 独静
- for each hidden line, its relation to the line it hides under (飞伏生克)
- with both pillars, whether each hidden line can come out (伏神得出)

Pass `useful_god=icp.SixRelative.WEALTH` (or another relative, or 世 or 应) to mark the useful god (用神), 元神, 忌神
and 仇神, and choose a line when it appears twice (两现). With both pillars, the chart also judges whether the 元神
and 忌神 can act. Each judgment, here and for the hidden lines, is 有效, 无效, 规则冲突 or 依据不足; a conflict is
settled only where the book or one of its examples settles it. See
[Readings and charts](https://jinyangwang27.github.io/ichingpy/en/examples/readings/).

### Plum Blossom chart (梅花易数)

The book's example 观梅占 was cast at 辰年十二月十七日申时, which is 16 January 2025 at 16:00:

```python
cast = icp.PlumBlossomCaster().from_datetime(datetime(2025, 1, 16, 16))
cast.numbers  # year branch, lunar month, lunar day, hour branch
#> (5, 12, 17, 9)

chart = icp.PlumBlossomDivinationEngine().interpret(cast)
hexagrams = chart.to_dict()
hexagrams["original"]["name"], hexagrams["nuclear"]["name"], hexagrams["transformed"]["name"]
#> ('革', '姤', '咸')
chart.body.name, chart.body.phase.label
#> ('兑', '金')
for role in ("use", "body_nuclear", "use_nuclear", "transformed_use"):
    print(role, getattr(chart, role).name, getattr(chart, f"{role}_relation").label)
#> use 离 克体
#> body_nuclear 乾 比和
#> use_nuclear 巽 体克
#> transformed_use 艮 生体
chart.parties.balance.label
#> '体党多'
```

A cast from a thing and its direction (后天端法), as in the book's 老人有忧色占: an old man (乾) met on the road at
卯 hour, going toward 巽:

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)
chart = icp.PlumBlossomDivinationEngine().interpret(cast, posture=icp.Posture.WALKING)
chart.timing.cast_total, chart.timing.cast_count
#> (10, Fraction(5, 1))
```

`chart.timing` lists candidates for the timing with their rules, not one answer. Casts from two or three numbers use
`from_numbers()`. See [Plum Blossom](https://jinyangwang27.github.io/ichingpy/en/examples/plum_blossom/) for the
strength by season, the images, the outside omens and `PlumBlossomRules`.

### Export to JSON

Readings, charts, hexagrams and pillars all have `to_dict()`.

```python
import json

json.dumps(chart.to_dict(), ensure_ascii=False)
```

### A hexagram from its lines (装卦)

`Hexagram.from_binary` takes the line statuses from the bottom up: 0 changing yin, 1 static yang, 2 static yin,
3 changing yang. The older `execute()` sets the Six Lines interpretation on the hexagram in place.

```python
gou = icp.Hexagram.from_binary([2, 1, 1, 1, 1, 1])  # 天风姤, no changing line
icp.SixLinesDivinationEngine().execute(gou)
gou
#> PARENTS  Ren  (9) Xu   (11) EARTH -----
#> SIBLINGS Ren  (9) Shen (9 ) METAL -----
#> OFFICIALSRen  (9) Wu   (7 ) FIRE  ----- OBJECT
#> SIBLINGS Xin  (8) You  (10) METAL -----
#> CHILDREN Xin  (8) Hai  (12) WATER -----
#> PARENTS  Xin  (8) Chou (2 ) EARTH -- -- SUBJECT
```

### Arithmetic on the Heavenly Stems and Earthly Branches (干支)

The stems add modulo 10 and the branches modulo 12, so Gui (10) and Hai (12) act as zero.

```python
icp.HeavenlyStem.Jia + 1
#> <HeavenlyStem.Yi: 2>

gui = icp.HeavenlyStem.Gui
jia = icp.HeavenlyStem.Jia
jia + gui
#> <HeavenlyStem.Jia: 1>
```

```python
zi = icp.EarthlyBranch.Zi
jia_zi = icp.SexagenaryCycle(jia, zi)
jia_zi
#> Jia(1) Zi(1)
jia_zi + 1
#> Yi(2) Chou(2)
jia_zi + 60
#> Jia(1) Zi(1)
```
