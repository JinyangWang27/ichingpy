# Export to JSON (导出为 JSON)

`to_dict()` returns plain values that can be passed to `json.dumps()`. It is available on `SexagenaryCycle`, `FourPillars`, `Trigram` and `Hexagram`.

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

Use `name` or `value` in programs, and `label` for display. The result does not depend on the display language.

程序中请使用 `name` 或 `value`，显示时使用 `label`。结果不受显示语言影响。

`Hexagram.to_dict()` has these fields:

- `lines`: the six lines, starting from the bottom (六爻，从初爻开始)
- `inner`, `outer`: the two trigrams (内卦、外卦)
- `transformed`: the transformed hexagram, or `None` if no line changes (变卦，没有动爻时为 `None`)

Interpretations are not included. [Readings and charts](readings.md) and [Plum Blossom charts](plum_blossom.md) have
their own `to_dict()`.

不包含卦辞、装卦和梅花易数排卦结果，它们由[解卦与排盘](readings.md)和[梅花易数](plum_blossom.md)的 `to_dict()` 导出。
