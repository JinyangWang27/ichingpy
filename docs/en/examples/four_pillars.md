# Datetime to FourPillars (公历时间转八字)

IChingPy enables the conversion from a datetime object (Gregorian calendar) into a FourPillars object (格里历年月日时转换成八字/四柱). 

```python
from datetime import datetime

import ichingpy as icp
ba_zi = icp.FourPillars.from_datetime(datetime(2000, 7, 15, 11, 0, 0))
ba_zi.get_pillars()
#> 庚辰年 癸未月 甲戌日 庚午时
```

A FourPillars object has its string representation
```python
ba_zi
#> 庚辰 癸未 甲戌 庚午
```

The year pillar changes at the exact moment of the Beginning of Spring (Lichun), and the month pillar at the exact moment of each month's first solar term. The times come from [lunar-lite](https://pypi.org/project/lunar-lite/).

年柱在立春的准确时刻更换，月柱在每个节的准确时刻更换。节气时刻由 [lunar-lite](https://pypi.org/project/lunar-lite/) 计算。

For example, in 2025 the Beginning of Spring is on February 3rd at 22:10, not on the usual February 4th.

例如，2025年立春在2月3日22:10，而不是平时的2月4日：
```python
>>> icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 0, 0))
甲辰 丁丑 癸卯 癸亥
>>> icp.FourPillars.from_datetime(datetime(2025, 2, 3, 22, 30, 0))
乙巳 戊寅 癸卯 癸亥
```

## Day boundary (换日)

The day pillar changes at 23:00, the start of the Zi hour.

日柱在23:00（子时开始）更换：
```python
>>> icp.FourPillars.from_datetime(datetime(2026, 12, 16, 22, 30, 0))
丙午 庚子 甲子 乙亥
>>> icp.FourPillars.from_datetime(datetime(2026, 12, 16, 23, 30, 0))
丙午 庚子 乙丑 丙子
```

## Time zones (时区)

A datetime without a time zone is Beijing time (UTC+8). A datetime with a time zone is converted to Beijing time first. To use local clock time or true solar time instead, pass that time without a time zone.

没有时区的时间按北京时间（UTC+8）处理，带时区的时间会先换算成北京时间。如需使用当地时间或真太阳时，请传入不带时区的相应时间。

## Dates before 15 October 1582 (1582年10月15日以前)

Python's datetime uses the Gregorian calendar for all years, so convert Julian calendar dates to Gregorian before calling. Solar terms are calculated from the position of the sun; calendars published at the time may have used other dates.

Python 的 datetime 在所有年份都使用格里历，因此儒略历日期需要先换算成格里历。节气按太阳的位置计算，可能与当时颁行的历书不同。

## month_adjust

*month_adjust* moves the month pillar by a number of months, and in February also the year pillar. It was needed when the solar terms were approximate, and normally is not needed now. Remove it from existing code unless you want to override the calculated month.

*month_adjust* 用来调整月柱（2月时年柱也会一起调整）。以前节气日期是近似值，所以需要它，现在一般不再需要。除非想改变计算出的月柱，否则请从现有代码中删除。
