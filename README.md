# I-Ching Python
[![pypi](https://img.shields.io/pypi/v/ichingpy)](https://pypi.org/project/ichingpy/)
[![downloads](https://img.shields.io/pypi/dm/ichingpy)](https://pypi.org/project/ichingpy/)
[![codecov](https://codecov.io/gh/JinyangWang27/ichingpy/branch/main/graph/badge.svg?token=T27TSAL7BC)](https://codecov.io/gh/JinyangWang27/ichingpy)
[![license](https://img.shields.io/badge/license-MIT-g)](https://github.com/JinyangWang27/ichingpy/blob/main/LICENSE)

[汉语文档由此](https://github.com/JinyangWang27/ichingpy/blob/main/README_CN.md)

## Description
I-Ching objects construction using Python type hints.

Pattern-based implementation without hard-coded mappings. Define how philosophical concepts in pure Python.

Features

1. Generating hexagrams using multiple methods (yarrow stalks, three coins, datetime), with optional seeds for repeatable results
2. Converting a datetime to Four Pillars (八字), using exact solar terms
3. Arithmetic operations on Heavenly Stems and Earthly Branches (干支)
4. I-Ching readings (解卦), with the judgement chosen by the number of changing lines
5. Six Lines charts (六爻排盘), with relatives, roles, spirits, void lines, hidden lines (伏神), strengths in the month, month breaks (月破), the day clash (暗动, 日破, 冲实, 冲散) and void lines that really count (真空, 假空), the useful god (用神) with its 元神, 忌神 and 仇神, 两现 and whether a hidden line can come out (飞伏), changes (回头生克, 进神退神, 反吟伏吟), 六冲 and 六合, clashes and combinations (合起, 合绊, 冲中逢合, 合处逢冲), 三合局, the stages of growth (十二长生), and 独发, 独静 and 乱动
6. Plum Blossom charts (梅花易数): casts from the time, from numbers or from a thing and its direction, body and use (体用) with the nuclear and transformed trigrams, the strength by season (卦气旺衰), the parties and support (体党用党, 生体生用), the trigram images (八卦类象), outside omens (外应) and the counts and days for the timing (应期)
7. Export to JSON with `to_dict()`
8. Chinese and English display. The English I-Ching texts are James Legge's public-domain translation (1882).

## Installation

> pip install ichingpy

Python 3.12 or later is required. When upgrading from an earlier version, see the [changelog](https://github.com/JinyangWang27/ichingpy/blob/main/CHANGELOG.md).

## Help

See [Documentation](https://jinyangwang27.github.io/ichingpy/) for more details.

## A Simple Example

The default display language is Chinese. Switch to English:

```python
import ichingpy as icp
icp.set_language("en")
```

#### Generate a hexagram (起卦)

```python
from datetime import datetime
from random import Random

icp.Hexagram.from_yarrow_stalks()
icp.Hexagram.from_three_coins(rng=Random(42))  # the same seed gives the same hexagram

dt = datetime(2022, 3, 31, 11)
hexagram = icp.Hexagram.from_datetime(dt)
```

#### I-Ching reading (解卦)

```python
reading = icp.IChingDivinationEngine().interpret(hexagram)
print(reading)
"""
蒙 -> 未济
亨。匪我求童蒙，童蒙求我。初筮告，再三渎，渎则不告。利贞。
山下出泉，蒙；君子以果行育德。
-----
-- --
-- -- X -> -----
-- --
-----
-- --
六四 困蒙，吝。
"""
```

`reading.judgement` has the texts that decide the judgement.

#### Six Lines chart (装卦、纳甲)

The day pillar is needed for the spirits (六神) and void lines (空亡). The month pillar is needed for the strengths (旺相休囚死) and month breaks (月破). The day clash (暗动, 日破, 冲实, 冲散) and 真空/假空 need both.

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

The second column is the hidden line (伏神): this hexagram has no wealth line, so the wealth line of the palace's first hexagram hides under line 4. `chart.transformed` is the chart of the transformed hexagram (变卦). The chart also has the relations of each changing line to its changed line (回头生克, 进神退神, 化墓, 化绝, 反吟, 伏吟), the stages of growth against the day (十二长生), the combinations with the day and month (合起, 合绊), and, for the whole hexagram, 六冲, 六合, the 反吟 or 伏吟 of each trigram, 三合局 and 独发 or 独静. Pass `useful_god=icp.SixRelative.WEALTH` (or another relative, or 世 or 应) to mark the useful god (用神), 元神, 忌神 and 仇神, choose a line when it appears twice (两现), and judge whether the 元神 and 忌神 can act and whether a hidden line can come out (有效, 无效, 规则冲突 or 依据不足; a conflict is settled only where the book or one of its examples does). The conventions where schools differ can be changed with `SixLinesRules`; see [Readings and charts](https://jinyangwang27.github.io/ichingpy/examples/readings/).

#### Export to JSON

Readings, charts, hexagrams and pillars all have `to_dict()`.

```python
import json

json.dumps(chart.to_dict(), ensure_ascii=False)
```

#### Arithmetic operations on Heavenly Stems and Earthly Branches (干支)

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
