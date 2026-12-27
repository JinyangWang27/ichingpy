---
hide: [navigation, toc]
---

<div class="hero" markdown>

# IChingPy

An object-oriented Python library for working with the **I-Ching** (周易) with type annotations:<br>
hexagrams, the Four Pillars, I-Ching readings, and Six Lines and Plum Blossom charts.

[Get started](install.md){ .md-button .md-button--primary }
[GitHub](https://github.com/JinyangWang27/ichingpy){ .md-button }

<p class="badges" markdown>
[![pypi](https://img.shields.io/pypi/v/ichingpy)](https://pypi.org/project/ichingpy/)
[![downloads](https://img.shields.io/pypi/dm/ichingpy)](https://pypi.org/project/ichingpy/)
[![codecov](https://codecov.io/gh/JinyangWang27/ichingpy/branch/main/graph/badge.svg?token=T27TSAL7BC)](https://codecov.io/gh/JinyangWang27/ichingpy)
[![license](https://img.shields.io/badge/license-MIT-g)](https://github.com/JinyangWang27/ichingpy/blob/main/LICENSE)
</p>

</div>

<div class="grid cards" markdown>

-   :lucide-layers: **[Hexagrams and Four Pillars](examples/hexagram_generation.md)**

    ---

    Cast a hexagram from yarrow stalks, three coins or a datetime, and get the
    Four Pillars (八字) of a moment with exact solar terms:
    [Datetime to FourPillars](examples/four_pillars.md).

-   :lucide-book-open: **[I-Ching readings (解卦)](examples/readings.md)**

    ---

    The texts of the hexagram and its changing lines, in Chinese or in James
    Legge's public-domain English translation (1882).

-   :lucide-scroll-text: **[Six Lines charts (六爻)](examples/six_line_engine.md)**

    ---

    Stems and branches, the six relatives and spirits, void, clashes and
    combinations and the useful god, following 《增删卜易》.

-   :lucide-flower-2: **[Plum Blossom charts (梅花易数)](examples/plum_blossom.md)**

    ---

    Body and use, the strength by season, images, outside omens and timing,
    with the worked examples of 《梅花易数》 as tests.

</div>

## Installation

```bash
pip install ichingpy
```

Python 3.12 or later is required. See [Installation](install.md) for the dependencies.

## Features

- Hexagram generation from yarrow stalks, three coins or a datetime: [Hexagram generation](examples/hexagram_generation.md)
- Four Pillars with exact solar terms: [Datetime to FourPillars](examples/four_pillars.md)
- I-Ching readings and Six Lines charts: [Readings and charts](examples/readings.md)
- Plum Blossom charts (梅花易数) with body and use, the strength by season, images, outside omens and timing: [Plum Blossom](examples/plum_blossom.md)
- Results as plain data: [Export to JSON](examples/export.md)
- Chinese and English can be used as the display language. The English I-Ching texts are James Legge's public-domain translation (1882): [Readings and charts](examples/readings.md)

## IChingPy examples

To see IChingPy at work, let's start with a simple example, creating a hexagram from a datetime.

```python
from datetime import datetime

import ichingpy as icp

hexagram = icp.Hexagram.from_datetime(datetime(2022, 3, 31, 11))
hexagram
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

Create a Kou Hexagram (Coming to meet, 天风姤)
```python
gou = icp.Hexagram.from_binary([2, 1, 1, 1, 1, 1]) 
```

Create an assigner (创建一个干支装卦器)
```python
assigner = icp.SixLinesDivinationEngine()
assigner.execute(gou) 
gou

"""
父母 壬 戌土 -----
兄弟 壬 申金 -----
官鬼 壬 午火 ----- 应 
兄弟 辛 酉金 -----
子孙 辛 亥水 -----
父母 辛 丑土 -- -- 世
"""
```
Switch display language to English
```python
icp.set_language("en")
gou
"""
PARENTS  Ren  (9) Xu   (11) EARTH -----
SIBLINGS Ren  (9) Shen (9 ) METAL -----
OFFICIALSRen  (9) Wu   (7 ) FIRE  ----- OBJECT 
SIBLINGS Xin  (8) You  (10) METAL -----
CHILDREN Xin  (8) Hai  (12) WATER -----
PARENTS  Xin  (8) Chou (2 ) EARTH -- -- SUBJECT
"""
```

## What is I-Ching (the Book of Changes)?
The I-Ching is an ancient Chinese book of 64 hexagrams, each made of six lines that are solid (yang) or broken (yin).

## Motivation and Goal

Most applications (mostly divination methods) of the I-Ching are considered as superstitious. 
In Chinese, "superstitious" is defined as: to believe blindly.
This library demonstrates applications often regarded as superstitious, leaving it up to you to decide whether to believe in them or not.

These applications involve complicated logic. This library implements it in such a way that a proficient Python developer can easily understand how to perform the divination by just reading the code.

Background knowledge: How to pair [Heavenly Stems](https://en.wikipedia.org/wiki/Heavenly_Stems) and [Earthly Branches](https://en.wikipedia.org/wiki/Earthly_Branches) to [Sexagenary Cycle](https://en.wikipedia.org/wiki/Sexagenary_cycle)?
