# Plum Blossom (梅花易数)

`PlumBlossomCaster` casts a hexagram as in 《梅花易数》. It supports the time cast (年月日时起卦) and casts from two
or three numbers. The other casts of the book, such as from characters (字占), sounds (声音占) or things seen
(物数占), are not supported yet.

`PlumBlossomCaster` 按《梅花易数》起卦，目前支持年月日时起卦和两数、三数起卦，字占、声音占、物数占等尚未支持。

Every cast has exactly one moving line. The cast records how it was made, and `hexagram` gives the original
hexagram (本卦).

## From the time (年月日时起卦)
The year branch number (子 is 1), the lunar month and day and the hour branch number give the hexagram:

- upper trigram (上卦): (year + month + day) mod 8
- lower trigram (下卦): (year + month + day + hour) mod 8
- moving line (动爻): (year + month + day + hour) mod 6

A remainder of 0 counts as 8 or 6. The example 观梅占 of the book, 辰年十二月十七日申时, is 16 January 2025 at 16:00:

```python
from datetime import datetime

import ichingpy as icp

cast = icp.PlumBlossomCaster().from_datetime(datetime(2025, 1, 16, 16, 0))
cast.numbers  # (5, 12, 17, 9)
cast.upper_trigram.name, cast.lower_trigram.name, cast.moving_line  # ('兑', '离', 1)
hexagram = cast.hexagram  # 革 -> 咸
hexagram.get_nuclear()  # 姤
```

The same cast from a lunar date:
```python
cast = icp.PlumBlossomCaster().from_lunar(icp.EarthlyBranch.Chen, 12, 17, icp.EarthlyBranch.Shen)
```

## From numbers (报数起卦)
The first number gives the upper trigram and the second the lower trigram. Two numbers take the moving line from
their sum. Three numbers take it from the sum of all three by default, or from the third alone.

```python
cast = icp.PlumBlossomCaster().from_numbers(28, 36)  # 震 over 震, moving line 4
rules = icp.PlumBlossomRules(three_number_line=icp.ThreeNumberLine.THIRD)
cast = icp.PlumBlossomCaster(rules).from_numbers(7, 5, 3)  # 艮 over 巽, moving line 3
```

## Body and use (体用与生克)
`PlumBlossomDivinationEngine` makes the chart of a cast: the original, nuclear and transformed hexagrams (本互变),
the body and use trigrams (体用), and how each of the other trigrams relates to the body (比和, 生体, 体生, 克体,
体克). The trigram with the moving line is the use (用卦) and the other is the body (体卦). The nuclear trigram on the
body's side is the body nuclear (体互), the one on the use's side the use nuclear (用互), and the trigram of the
transformed hexagram on the use's side the transformed use (变卦).

`PlumBlossomDivinationEngine` 排出本卦、互卦、变卦，定体用，并给出用卦、体互、用互、变卦与体卦的五行生克。

For 观梅占:
```python
cast = icp.PlumBlossomCaster().from_lunar(icp.EarthlyBranch.Chen, 12, 17, icp.EarthlyBranch.Shen)
chart = icp.PlumBlossomDivinationEngine().interpret(cast)
chart.body.name, chart.body.phase.label  # ('兑', '金')
chart.use.name, chart.use_relation.label  # ('离', '克体')
chart.body_nuclear.name, chart.body_nuclear_relation.label  # ('乾', '比和')
chart.use_nuclear.name, chart.use_nuclear_relation.label  # ('巽', '体克')
chart.transformed_use.name, chart.transformed_use_relation.label  # ('艮', '生体')
chart.to_dict()  # ready for JSON
```

| Trigram | 观梅占 | Relation to the body |
| --- | --- | --- |
| `body` (体卦) | 兑金 | |
| `use` (用卦) | 离火 | 克体 |
| `body_nuclear` (体互) | 乾金 | 比和 |
| `use_nuclear` (用互) | 巽木 | 体克 |
| `transformed_use` (变卦) | 艮土 | 生体 |

A hexagram cast another way can also be charted, if it has exactly one moving line: body and use are not defined
for more or fewer. The hexagrams and trigrams are made anew on each access, so changing one does not change the
chart. The images (类象) are below; outside omens (外应) and timing (应期) are not included yet.

## Strength by season, the parties and support (卦气旺衰、体党用党与生体生用)
`chart.seasonal_qi` gives the strength of the body, the use, the body nuclear, the use nuclear and the transformed use
in the month of the cast: the strength of its phase (旺相休囚死) and whether 《梅花易数》 calls it flourishing (盛) or
declining (衰). 体用总诀 says "体之卦气，宜盛不宜衰", with "盛者，如春震巽、秋乾兑、夏离、冬坎，四季之月坤艮是也". The
month is the lunar month of a time cast by default (正月 is 寅, 十二月 is 丑); give `month` to `interpret()` for another
month or for a number cast. Without a month, `seasonal_qi` is None.

`chart.parties` gives the body's and the use's parties (体党, 用党) among the body nuclear, the use nuclear and the
transformed use: "体党多而体势盛，用党多则体势衰。如卦体是金，而互变皆金，则是体之党多". Each member records how its
phase relates to the body's and the use's, and `balance` says which party is larger. When both are the same size, the
book gives no rule, so the balance is `PartyBalance.EVEN` and no side is chosen. The library makes no judgment of good
or bad fortune.

`chart.seasonal_qi` 给出体、用、体互、用互、变卦在月令中的旺相休囚死及书中所说的盛衰；`chart.parties` 给出体党、用党
及每一卦与体用的生克依据，党数相当时不作判断。

For 观梅占, in 十二月 (丑, an earth month):
```python
chart = icp.PlumBlossomDivinationEngine().interpret(cast)
chart.month.label  # '丑'
[(q.trigram, q.strength.label, q.vigor.label) for q in chart.seasonal_qi]
# [('兑', '相', '不盛不衰'), ('离', '休', '不盛不衰'), ('乾', '相', '不盛不衰'), ('巽', '囚', '不盛不衰'), ('艮', '旺', '盛')]
[(m.trigram, m.side.label) for m in chart.parties.members]  # [('乾', '体党'), ('巽', '非党'), ('艮', '非党')]
chart.parties.balance.label  # '体党多'
```

`chart.support` gives the trigrams among the same three whose phase generates the body (生体) or the use (生用).
The book keeps this apart from the parties: a party has the same phase ("如卦体是金，而互变皆金，则是体之党多"), while
its examples speak of generating trigrams on their own. In 观梅占 the use nuclear 巽木 strengthens the use 离火, which
overcomes the body ("互中巽木，复生离火，则克体之卦气盛"; the Wikisource transcription has 复三起离火), and the transformed use 艮土 helps the body ("变为艮土，兑金得生").
In 西林寺牌额占 the use nuclear 坤 is in the use's party and still generates the body ("用互俱生体"). There is no
balance of support: 体用论 counts the trigrams that generate the body ("生体多者则愈吉"), so `body_support` can be
counted, together with `use_relation` for the use itself, but the book gives no rule for weighing the support of the body against that of the use.

`chart.support` 给出生体、生用的互卦和变卦。党只算比和，生体生用另列，两者可以同时成立。
```python
[(m.trigram, m.side.label) for m in chart.support.members]  # [('乾', '不生体用'), ('巽', '生用'), ('艮', '生体')]
[role.label for role in chart.support.body_support]  # ['变卦']
[role.label for role in chart.support.use_support]  # ['用互']
```

## Images (八卦类象)
`TrigramImage` gives what each trigram stands for, as 《梅花易数》卷一 lists it, and `chart.images` gives the images of
the five trigrams of a chart. The book has three lists:

- `cast_things`: 八卦万物属类 in 物卦起例, the things that give the upper trigram when a cast starts from what is
  seen ("以物为上卦"), as 老人 gives 乾 and 牛 gives 坤.
- `things`: 八卦类象.
- `categories`: the later 八卦万物属类, by `ImageCategory` (天时, 地理, 人物, 人事, 身体, 时序, 动物, 静物 and so on).
  Some categories, such as 婚姻 or 求名, are the book's readings for a matter of inquiry, often by season. They are
  the book's text, and the library does not apply them.

`TrigramImage` 按《梅花易数》卷一列出八卦类象：物卦起例的八卦万物属类、八卦类象，以及分门类的八卦万物属类。库只给出
书中所列，不取象，不断卦。

The library does not choose which image fits a question, and it reads nothing from the images. In 观梅占 the book
takes 兑为少女 from the body and 巽为股 from the use nuclear:

```python
chart = icp.PlumBlossomDivinationEngine().interpret(cast)
chart.images[icp.TrigramRole.BODY].get(icp.ImageCategory.PERSON)  # ('少女', '妾', '歌妓', '伶人', '译人', '巫师')
chart.images[icp.TrigramRole.USE_NUCLEAR].get(icp.ImageCategory.BODY)  # ('肱', '股', '气', '风疾')
icp.TrigramImage.of("乾").cast_things[:7]  # ('天', '父', '老人', '官贵', '头', '骨', '马')
chart.to_dict(images=True)["images"]  # the images by role; left out of to_dict() by default
```

The text is from the Wikisource transcription of the book, an online copy, taken from a copy of its raw text on
GitHub and converted to simplified characters. `TrigramImage.source()` names it and lists what was changed: items are
split at 、 and 。 outside parentheses, empty items are dropped, and doubtful readings are kept as transcribed. The
book lists no 动物 for 坎 and no 姓字 for 艮, so `get()` returns an empty tuple for them. The text is Chinese only,
whatever the display language. The book ends the list with "右万物之象，庶事之多不止于此。占者宜各以其类而推之耳".

## Rules (规则)
Where schools differ, `PlumBlossomRules` chooses:

| Rule | Default | Other choice |
| --- | --- | --- |
| `year_boundary` | 春节换年 (lunar year, as in the book) | 立春换年 |
| `leap_month` | 闰月按本月 | 闰月按下月 |
| `day_boundary` | 子初换日 (23:00, as for `FourPillars`) | 子正换日 (midnight) |
| `three_number_line` | 总数取爻 | 第三数取爻 |
| `numbers_add_hour` | `False` | `True` adds the hour branch number to the moving line |
| `pure_nuclear` | 互其变卦 (乾为天 and 坤为地 take the nuclear hexagram of the transformed hexagram) | 乾坤自互 |
| `month_basis` | 农历月 (the lunar month of the cast) | 节气月 (the month branch of the four pillars) |
| `declining_season` | 受克为衰 (衰 is 死, as in 体用总诀) | 泄气为衰 (衰 is 休, as in 八卦旺衰) |

The book defines 衰 twice. 体用总诀 has "衰者，春坤艮、秋震巽、夏乾兑、冬离、四季之月坎是也", where the month overcomes the
trigram (死). The list 八卦旺衰 has "乾、兑旺于秋，衰于冬；震、巽旺于春，衰于夏；坤、艮旺于四季，衰于秋", where the trigram
generates the month (休). The book also does not say whether its seasons start with the lunar months or with the 节.
Both month bases take the whole months 辰, 未, 戌 and 丑 as the earth months, not the last 18 days of each season.

`Hexagram.from_datetime()` is a different method (八字起卦): it uses the branches of the four pillars, with the month
branch and the 立春 year. It is unchanged.
