# 公历时间转八字

IChingPy 可以把 datetime 对象（格里历）转换成 FourPillars 对象，即把年月日时转换成八字（四柱）。

```python
from datetime import datetime

import ichingpy as icp
ba_zi = icp.FourPillars.from_datetime(datetime(2000, 7, 15, 11, 0, 0))
ba_zi.get_pillars()
#> 庚辰年 癸未月 甲戌日 庚午时
```

FourPillars 对象有自己的字符串表示形式
```python
ba_zi
#> 庚辰 癸未 甲戌 庚午
```

年柱在立春的准确时刻更换，月柱在每个节的准确时刻更换。节气时刻由 [lunar-lite](https://pypi.org/project/lunar-lite/) 计算。

例如，2025年立春在2月3日22:10，而不是平时的2月4日：
```python
>>> icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 0, 0))
甲辰 丁丑 癸卯 癸亥
>>> icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 30, 0))
乙巳 戊寅 癸卯 癸亥
```

## 换日

日柱在23:00（子时开始）更换：
```python
>>> icp.FourPillars.from_datetime(datetime(2026, 12, 16, 22, 30, 0))
丙午 庚子 甲子 乙亥
>>> icp.FourPillars.from_datetime(datetime(2026, 12, 16, 23, 30, 0))
丙午 庚子 乙丑 丙子
```

## 时区

没有时区的时间按北京时间（UTC+8）处理，带时区的时间会先换算成北京时间。如需使用当地时间或真太阳时，请传入不带时区的相应时间。

## 1582年10月15日以前

Python 的 datetime 在所有年份都使用格里历，因此儒略历日期需要先换算成格里历。节气按太阳的位置计算，可能与当时颁行的历书不同。

## month_adjust

*month_adjust* 将月柱移动若干个月（2月时年柱也会一起调整）。以前节气日期是近似值，所以需要它，现在一般不再需要。除非想改变计算出的月柱，否则请从现有代码中删除。
