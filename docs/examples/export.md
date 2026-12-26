# 导出为 JSON

`to_dict()` 返回可以直接传给 `json.dumps()` 的普通数据，适用于 `SexagenaryCycle`、`FourPillars`、`Trigram` 和 `Hexagram`。

```python
import json
from datetime import datetime

import ichingpy as icp

pillars = icp.FourPillars.from_datetime(datetime(2026, 12, 16, 12))
print(json.dumps(pillars.to_dict()["day"], ensure_ascii=False, indent=2))
```
```json
{
  "name": "JiaZi",
  "value": 1,
  "label": "甲子",
  "stem": {
    "name": "Jia",
    "value": 1,
    "label": "甲"
  },
  "branch": {
    "name": "Zi",
    "value": 1,
    "label": "子"
  }
}
```

程序中请使用 `name` 或 `value`，显示时使用 `label`。结果不受显示语言影响。

`Hexagram.to_dict()` 包含以下字段：

- `lines`：六爻，从初爻开始
- `inner`、`outer`：内卦、外卦
- `transformed`：变卦，没有动爻时为 `None`

不包含卦辞、装卦和梅花易数排盘结果，它们由[解卦与排盘](readings.md)和[梅花易数](plum_blossom.md)的 `to_dict()` 导出。
