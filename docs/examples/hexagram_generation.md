# 起卦

IChingPy 支持多种传统的起卦方法。
默认的解释/占断使用周易的经文和象辞。
## 五十根蓍草起卦
```python
import ichingpy as icp
hexagram = icp.Hexagram.from_yarrow_stalks()
hexagram
"""
萃 -> 比
亨，王假有庙，利见大人，亨，利贞，用大牲吉，利有攸往。
泽上于地，萃；君子以除戎器，戒不虞。
-- --
-----
----- O -> -- --
-- --
-- --
-- --
九四 大吉，无咎。
"""
```

默认显示语言为汉语。切换至英语：
```python
import ichingpy as icp
icp.set_language("en")
```
此后周易经文和六爻排盘都以英语显示。周易英文经文用理雅各（James Legge）1882 年的英译本。

## 三枚铜钱起卦
```python
hexagram = icp.Hexagram.from_three_coins()
```

## 可重复的结果
随机起卦的方法可以传入 `rng`，相同的种子得到相同的卦。
```python
from random import Random

hexagram = icp.Hexagram.from_three_coins(rng=Random(42))
hexagram = icp.Hexagram.from_yarrow_stalks(rng=Random(42))
```

## 按时间（八字）起卦
这是八字起卦。《梅花易数》的年月日时起卦见[梅花易数起卦](plum_blossom.md)。

IChingPy 先把 datetime 对象转换成 [FourPillars](../api/model/four_pillars.md)（八字/四柱），再用四柱起卦。
```python
from datetime import datetime 

hexagram = icp.Hexagram.from_datetime(datetime.now())
```

也可以使用任意时间
```python
hexagram = icp.Hexagram.from_datetime(datetime(2020, 1, 1, 12, 0, 0, 0))
```


## 自定义卦象：从二进制输入
可以用"二进制"输入创建任意卦象
```python
hexagram = icp.Hexagram.from_binary([1, 1, 1, 0, 0, 0])
```

- 0：CHANGING_YIN，阴爻，动（老阴/太阴）
- 1：STATIC_YANG，阳爻（少阳）
- 2：STATIC_YIN，阴爻（少阴）
- 3：CHANGING_YANG，阳爻，动（老阳/太阳）

数字的含义见 [LineStatus](../api/enum/line_status.md)。
## 互卦
`get_nuclear()` 以二至四爻为内卦、三至五爻为外卦，得到互卦。互卦的爻都是静爻。
```python
hexagram = icp.Hexagram.from_binary([1, 2, 1, 1, 1, 2])  # 泽火革
nuclear = hexagram.get_nuclear()
nuclear.outer.name, nuclear.inner.name  # ('乾', '巽')，天风姤
nuclear.inner.phase  # FivePhase.WOOD
icp.FivePhase.FIRE.relation_to(icp.FivePhase.METAL)  # PhaseRelation.OVERCOMES (火克金)
```
