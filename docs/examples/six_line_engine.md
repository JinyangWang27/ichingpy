# 六爻占卜


创建一个天风姤卦
```python
import ichingpy as icp
gou = icp.Hexagram.from_binary([2, 1, 1, 1, 1, 1]) 
```

创建一个干支装卦器，默认显示语言为汉语。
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

`execute()` 会改变卦象的显示内容。如需另行生成只读的排盘，并带六神和空亡，见[解卦与排盘](readings.md)。
