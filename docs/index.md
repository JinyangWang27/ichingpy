---
hide: [navigation, toc]
---

<div class="hero" markdown>

# IChingPy

面向对象、带类型标注的**周易** Python 库：<br>
卦象、四柱八字、周易解卦、六爻排盘和梅花易数排盘。

[快速开始](install.md){ .md-button .md-button--primary }
[GitHub](https://github.com/JinyangWang27/ichingpy){ .md-button }

<p class="badges" markdown>
[![pypi](https://img.shields.io/pypi/v/ichingpy)](https://pypi.org/project/ichingpy/)
[![downloads](https://img.shields.io/pypi/dm/ichingpy)](https://pypi.org/project/ichingpy/)
[![codecov](https://codecov.io/gh/JinyangWang27/ichingpy/branch/main/graph/badge.svg?token=T27TSAL7BC)](https://codecov.io/gh/JinyangWang27/ichingpy)
[![license](https://img.shields.io/badge/license-MIT-g)](https://github.com/JinyangWang27/ichingpy/blob/main/LICENSE)
</p>

</div>

<div class="grid cards" markdown>

-   :lucide-layers: **[卦象与四柱](examples/hexagram_generation.md)**

    ---

    用蓍草、铜钱或时间起卦，并按准确的节气时刻求某一时刻的八字：[公历时间转八字](examples/four_pillars.md)。

-   :lucide-book-open: **[周易解卦](examples/readings.md)**

    ---

    本卦及其动爻的经文，可用汉语，也可用理雅各（James Legge）1882 年的公有领域英译本。

-   :lucide-scroll-text: **[六爻排盘](examples/six_line_engine.md)**

    ---

    依《增删卜易》装干支，排六亲、六神，论旬空、冲合与用神。

-   :lucide-flower-2: **[梅花易数排盘](examples/plum_blossom.md)**

    ---

    体用、卦气旺衰、八卦类象、外应与应期，以《梅花易数》书中的卦例作为测试。

</div>

## 安装

```bash
pip install ichingpy
```

需要 Python 3.12 或更高版本。依赖见[安装](install.md)。

## 特点

- 用蓍草、铜钱或时间起卦：[起卦](examples/hexagram_generation.md)
- 按准确的节气时刻排四柱：[公历时间转八字](examples/four_pillars.md)
- 周易解卦与六爻排盘：[解卦与排盘](examples/readings.md)
- 梅花易数排盘，包括体用、卦气旺衰、八卦类象、外应与应期：[梅花易数](examples/plum_blossom.md)
- 结果可导出为普通数据：[导出为 JSON](examples/export.md)
- 显示语言支持汉语和英语，周易英文经文用理雅各 1882 年的公有领域英译本：[解卦与排盘](examples/readings.md)

## IChingPy 示例

先从一个简单的例子开始：用时间起卦。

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

创建一个天风姤卦
```python
gou = icp.Hexagram.from_binary([2, 1, 1, 1, 1, 1]) 
```

创建一个干支装卦器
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
切换显示语言至英语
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

## 什么是周易？
《周易》是一部中国古书，共六十四卦，每卦由六爻组成，爻分阳爻（实线）和阴爻（断线）。

## 缘起与目标

周易的大多数应用（主要是占卜）被视为迷信。汉语中，"迷信"的意思是盲目相信。本库展示这些常被视为迷信的应用，信与不信由你自己决定。

这些应用的逻辑很复杂。本库的实现力求让熟练的 Python 开发者只读代码就能明白如何占卜。

背景知识：[天干](https://zh.wikipedia.org/wiki/天干)与[地支](https://zh.wikipedia.org/wiki/地支)如何组合成[六十甲子](https://zh.wikipedia.org/wiki/干支)？
