
# 易经Python库

[![pypi](https://img.shields.io/pypi/v/ichingpy)](https://pypi.org/project/ichingpy/)
[![downloads](https://img.shields.io/pypi/dm/ichingpy)](https://pypi.org/project/ichingpy/)
[![codecov](https://codecov.io/gh/JinyangWang27/ichingpy/branch/main/graph/badge.svg?token=T27TSAL7BC)](https://codecov.io/gh/JinyangWang27/ichingpy)
[![license](https://img.shields.io/badge/license-MIT-g)](https://github.com/JinyangWang27/ichingpy/blob/main/LICENSE)

[English README](https://github.com/JinyangWang27/ichingpy/blob/main/README.md)

```
不了解却选择盲目相信，那就是迷信。
```



## 简介
带类型标注的易经 Python 库：卦象、四柱八字，以及三种占法：周易解卦、六爻排盘和梅花易数。

概念由带类型的枚举和 pydantic 模型构成，天干地支做同余运算。流派不同之处都是可以更改的规则。排盘只给出古籍所说的依据，测试包括书中的卦例，库本身不断吉凶。

中华传统文化输出，代码主要由英语实现，显示语言支持汉语和英语。

作者认为周易希望人们法天效地，根据自然规律来指导为人处事。因此更应注重对卦象的理解，占卜仅供娱乐。
如有需求，在本库完成之前，作者提供解卦服务（六爻）。

### 特点

1. 支持多种方法生成卦象（蓍草，铜钱，八字），随机起卦可传入 `rng`（如 `Random(42)`）以重复结果
2. 公历转八字，使用准确的节气时刻
3. 由同余类实现的天干地支算术运算
4. 解卦：根据动爻数量选出断语
5. 六爻排盘，默认依《增删卜易》：
   - 六亲、世应、六神、空亡、伏神与飞伏生克
   - 月日：旺相休囚死、月破、日冲（暗动、日破、冲实、冲散）、真空与假空、伏神能否得出
   - 用神与元神、忌神、仇神，两现
   - 动变（回头生克、进神退神、反吟伏吟）、六冲六合、合冲（合起、合绊、冲中逢合、合处逢冲）、三合局、十二长生、独发独静与乱动
   - 流派差异用 `SixLinesRules` 设置
6. 梅花易数，依《梅花易数》：
   - 年月日时起卦、两数三数起卦、物卦方卦起卦（后天端法）；字占、声音占、物数占尚未支持
   - 体用与互卦、变卦的生克
   - 卦气旺衰、体党用党与生体生用
   - 八卦类象、外应、应期的候选
   - 流派差异用 `PlumBlossomRules` 设置
7. 使用 `to_dict()` 导出为 JSON
8. 显示语言支持汉语和英语，周易英文经文用理雅各 1882 年的公版英译；梅花易数的标签和类象只有汉语

## 安装

> pip install ichingpy

需要 Python 3.12 或更高版本。从旧版本升级时，请先查看[更新日志](https://github.com/JinyangWang27/ichingpy/blob/main/CHANGELOG.md)。


## 帮助
见[文档](https://jinyangwang27.github.io/ichingpy/)获取更多细节。

## 简例

导入库，默认显示语言为汉语。

```python
import ichingpy as icp
```

如遇命令行界面汉字显示问题，使用[chcp](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/chcp)命令
> chcp 936

切换显示语言至英语（周易经文用理雅各 1882 年的公版英译），或切回汉语：

```python
icp.set_language("en")
icp.set_language("zh")
```

以下示例使用汉语显示。

### 公历（格里历）转八字


```python
from datetime import datetime
ba_zi = icp.FourPillars.from_datetime(datetime(2000, 7, 15, 11, 0, 0))
print(ba_zi.get_pillars())
#> 庚辰年 癸未月 甲戌日 庚午时
```

一个四柱 (FourPillars) 对象也有自己的字符串表示形式
```python
ba_zi
#> 庚辰 癸未 甲戌 庚午
```
年柱在立春的准确时刻更换，月柱在每个节的准确时刻更换，日柱在23:00更换。节气时刻由 [lunar-lite](https://pypi.org/project/lunar-lite/) 计算。

例如，2025年立春在2月3日22:10，而不是平时的2月4日：
```python
icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 0, 0))
#> 甲辰 丁丑 癸卯 癸亥
icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 30, 0))
#> 乙巳 戊寅 癸卯 癸亥
```
没有时区的时间按北京时间（UTC+8）处理，带时区的时间会先换算成北京时间。


### 起卦
#### 八字起卦
给定年月日时起卦
```python
from datetime import datetime
icp.Hexagram.from_datetime(datetime(2022, 3, 31, 11, 0, 0))
#> 蒙 -> 未济
#> 亨。匪我求童蒙，童蒙求我。初筮告，再三渎，渎则不告。利贞。
#> 山下出泉，蒙；君子以果行育德。
#> -----
#> -- --
#> -- -- X -> -----
#> -- --
#> -----
#> -- --
#> 六四 困蒙，吝。
```
使用当前八字起卦，结果随时间而变

```python
icp.Hexagram.from_datetime(datetime.now())
```

#### 铜钱起卦

```python
icp.Hexagram.from_three_coins()
```

#### 蓍草起卦

```python
icp.Hexagram.from_yarrow_stalks()
```

#### 可重复的结果

随机起卦的方法可以传入 `rng`，相同的种子得到相同的卦。
```python
from random import Random
icp.Hexagram.from_three_coins(rng=Random(42))
```

### 解卦与排盘
`interpret()` 返回完整的只读结果，不会修改卦象。

```python
dt = datetime(2022, 3, 31, 11, 0, 0)
hexagram = icp.Hexagram.from_datetime(dt)

reading = icp.IChingDivinationEngine().interpret(hexagram)
for text in reading.judgement:
    print(text.hexagram, text.line, text.text)
#> 蒙 六四 困蒙，吝。
```

六神和空亡需要日柱 `day_pillar`，旺相休囚死和月破需要月柱 `month_pillar`，日冲与真空、假空两者都需要。
```python
pillars = icp.FourPillars.from_datetime(dt)
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
print(chart)
#> 白虎 　　　　　　 父母 丙 寅木 -----
#> 腾蛇 　　　　　　 官鬼 丙 子水 -- --
#> 勾陈 伏妻财己酉金 子孙 丙 戌土 -- -- X -> ----- 世
#> 朱雀 　　　　　　 兄弟 戊 午火 -- --
#> 青龙 　　　　　　 子孙 戊 辰土 -----
#> 玄武 　　　　　　 父母 戊 寅木 -- -- 应
```
第二列是伏神：本卦缺妻财，取本宫首卦离为火四爻的妻财己酉金，伏于四爻之下。`chart.transformed` 是变卦的排盘。

排盘还包括：

- 动爻与变爻的关系：回头生克、进神退神、化墓、化绝、反吟、伏吟
- 各爻对日辰的十二长生，日月之合（合起、合绊）
- 全卦的六冲、六合、内外卦反吟伏吟、三合局和独发、独静
- 各伏神与飞神的生克（飞伏生克）
- 有日柱和月柱时，各伏神能否得出

传入 `useful_god=icp.SixRelative.WEALTH`（或其他六亲、世、应）即标出用神、元神、忌神、仇神，两现时择一；同时传入日柱和月柱，还会判断元神忌神能否生克。这些判断和伏神能否得出都分为有效、无效、规则冲突、依据不足；只在原文或卦例有据时裁决冲突。见[解卦与排盘](https://jinyangwang27.github.io/ichingpy/examples/readings/)。

### 梅花易数

书中观梅占为辰年十二月十七日申时，即 2025 年 1 月 16 日 16:00：
```python
cast = icp.PlumBlossomCaster().from_datetime(datetime(2025, 1, 16, 16))
cast.numbers  # 年支数、农历月、农历日、时支数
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

物卦方卦起卦（后天端法），如书中老人有忧色占：卯时于途中遇老人（乾）往巽方行：
```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)
chart = icp.PlumBlossomDivinationEngine().interpret(cast, posture=icp.Posture.WALKING)
chart.timing.cast_total, chart.timing.cast_count
#> (10, Fraction(5, 1))
```

`chart.timing` 列出应期的候选及依据，不定单一答案。两数三数起卦用 `from_numbers()`。卦气旺衰、八卦类象、外应和 `PlumBlossomRules` 见[梅花易数](https://jinyangwang27.github.io/ichingpy/examples/plum_blossom/)。

### 导出为 JSON
解卦、排盘、卦象和四柱都有 `to_dict()`。
```python
import json
json.dumps(chart.to_dict(), ensure_ascii=False)
```

### 装卦，纳干支
`Hexagram.from_binary` 自下而上传入各爻的状态：0 老阴，1 少阳，2 少阴，3 老阳。

创建一个天风姤卦，无动爻
```python
gou = icp.Hexagram.from_binary([2, 1, 1, 1, 1, 1])
gou
#> 姤
#> 女壮，勿用取女。
#> 天下有风，姤；后以施命诰四方。
#> -----
#> -----
#> -----
#> -----
#> -----
#> -- --
```

用较早的 `execute()` 装卦，直接改写卦象的解读
```python
engine = icp.SixLinesDivinationEngine()
engine.execute(gou)
gou
#> 父母 壬 戌土 -----
#> 兄弟 壬 申金 -----
#> 官鬼 壬 午火 ----- 应
#> 兄弟 辛 酉金 -----
#> 子孙 辛 亥水 -----
#> 父母 辛 丑土 -- -- 世
```


### 干支算术运算

天干、地支的加法分别是模10、模12的同余类 $\mathbb{Z}_{10}$ 与 $\mathbb{Z}_{12}$ 中的加法，癸（10）与亥（12）相当于 0。

天干甲加一
```python
icp.HeavenlyStem.Jia + 1
#> <HeavenlyStem.Yi: 2>
```

天干甲加天干癸
```python
gui = icp.HeavenlyStem.Gui
jia = icp.HeavenlyStem.Jia
jia + gui
#> <HeavenlyStem.Jia: 1>
```

干支组的算术运算
```python
jia = icp.HeavenlyStem.Jia
zi = icp.EarthlyBranch.Zi
jia_zi = icp.SexagenaryCycle(jia, zi)
jia_zi
#> 甲子
jia_zi+1
#> 乙丑
jia_zi+60
#> 甲子
```
