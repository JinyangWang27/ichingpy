# Plum Blossom (梅花易数)

`PlumBlossomCaster` casts a hexagram as in 《梅花易数》. It supports the time cast (年月日时起卦), casts from two
or three numbers, and the cast from a thing and its direction (后天端法). The other casts of the book, such as from
characters (字占), sounds (声音占) or the number of things seen (物数占), are not supported yet.

`PlumBlossomCaster` 按《梅花易数》起卦，目前支持年月日时起卦、两数三数起卦和后天端法（物卦方卦）起卦，字占、声音占、
物数占等尚未支持。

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

## From a thing and its direction (后天端法)
The trigram of a thing seen is the upper trigram and the trigram of its direction the lower trigram, and the moving
line is their 先天 numbers and the hour: "以物为上卦，方位为下卦，合物卦之数与方卦之数加时数以取动爻" (物卦起例). Which
trigram a thing or a direction belongs to is the caller's choice. In 老人有忧色占 an old man (乾) goes toward 巽:

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)  # 姤, moving line 4
cast.total, cast.is_posterior  # (10, True)
```

The trigrams come before the numbers, so this is a 后天 cast; the others start from numbers (先天). The book times
the two differently (see the timing of the outcome below). The hour is required ("后天起卦定爻必加时而后可"), and the
trigrams count by their 先天 numbers, which 先天后天论 chooses over the 洛书 numbers ("今人多以坎一、坤二……之数为用");
the 洛书 numbering is not supported.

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
chart. The strength by season, the parties, the images (类象), the outside omens (外应) and the timing (应期) are
below.

## Strength by season, the parties and support (卦气旺衰、体党用党与生体生用)
`chart.seasonal_qi` gives the strength of the body, the use, the body nuclear, the use nuclear and the transformed use
in the month of the cast: the strength of its phase (旺相休囚死) and whether 《梅花易数》 calls it flourishing (盛) or
declining (衰). 体用总诀 says "体之卦气宜盛不宜衰" (the Wikisource transcription punctuates "刻应变卦为事之终。应体之卦气"; the 应 is
read here as ending the clause before, 变卦为事之终应), with "盛者如春震、巽、秋乾、兑，夏离，冬坎，四季之月坤、艮是也". The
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
overcomes the body ("互中巽木，复三起离火，则克体之卦气盛"; other online copies read 复生离火 for 复三起离火), and
the transformed use 艮土 helps the body ("变为艮土，兑金得生").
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

## Outside omens (外应)
An outside omen is something met during the cast, read by its trigram or its phase and related to the body like a
further use trigram. 《梅花易数》卷三 占卜十应诀: "外应者，外卦之应也。占卜之际，偶见外物之来者，即看其物属何卦。如火
得离、水得坎之类……并看其卦与体卦生克比和之理，以决吉凶". Which trigram a thing belongs to is the reader's call;
`TrigramImage` lists the book's images. A colour has a phase only ("五色不论卦象").

`PlumBlossomOmen` records an omen as observed: its kind (`OmenKind`: 外应, 天时, 地理, 人事, 方卦, 动物, 静物, 声音,
五色, 日应), what it was, its trigram or phase, whether it came toward the one who casts or went away (向背), whether
it moved (动静) and whether it was the real thing or only its form (真生真克). `chart.omen_readings` gives how each
omen relates to the body. The book reads the rest so, and the library makes no judgment from it:

- 向背: "其克体之卦，器物方来，其祸将至，去则祸散。其生体之卦，器物方来则吉，去则吉已过矣。其他应兆皆然".
- 动静: "动而吉者，应吉之速；动而凶者，应凶之速；不动而应者，吉凶之末见也" (末 in the Wikisource transcription,
  likely 未).
- 真生真克: "真火能克金，形色则不能克", where what cannot overcome acts only lightly ("不能克则不顺而已"), and a lamp
  is real fire but slight: "微细而轻，小不利耳".

`PlumBlossomOmen` 记录外应：种类、所见之物、所属之卦或五行、向背、动静、真形。`chart.omen_readings` 给出每个外应与体卦的
生克比和，不作吉凶判断。

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)  # 老人有忧色占, 姤之巽
omens = [
    icp.PlumBlossomOmen.of("乾", kind=icp.OmenKind.PERSON, thing="老人", bearing=icp.OmenBearing.APPROACHING, moving=True),
    icp.PlumBlossomOmen(phase=icp.FivePhase.WATER, kind=icp.OmenKind.COLOUR, thing="黑衣"),
]
chart = icp.PlumBlossomDivinationEngine().interpret(cast, omens=omens)  # 巽 is the body
[(r.omen.thing, r.relation.label) for r in chart.omen_readings]  # [('老人', '克体'), ('黑衣', '生体')]
```

Not covered: omens read by what they say rather than by a trigram (言语, 写字, and signs such as "鸦报灾，鹊报喜"); and
from 复明方卦之应, the reading of the direction against the use trigram ("而以用卦参详"), the strength of a trigram by
the direction it comes from ("水从坤、艮来，则坎之卦气衰"), and the rule that a direction which overcomes a trigram is
not counted for it ("震、巽之方，不论坤、艮").
With no omen the chart is read from the hexagrams alone, as 静占 says: "凡占在静室，无所闻见，则无外卦，即不论外卦".

## Timing of the outcome (应期)
`chart.timing` gives four of the ways the book reads the timing. They are candidates, each with its rule, not one
answer. The counts have no unit: the book counts days for what passes soon and months or years for what lasts
("远者，以全卦之数为年期；近者，以全卦之数为月期。又近者，以全卦为日期也").

- `cast_total`: the cast total (成卦之数), and `cast_count` for the posture of the one who casts (端法):
  "行则应速，以逐成卦之数，中分而取其半也。坐则事应迟，当倍其成卦之数而定之也。立则半迟半速，止以成卦之数定之可也".
  `Posture` gives 1/2 for 行, 1 for 立 and 2 for 坐; the book gives no number for 走 and 卧 ("走则愈速，卧则愈迟").
  卷二 先天后天论 keeps the rule to a cast from a thing and its direction (后天,
  "后天则以卦数加时数，总之而分行卧坐立之迟速"), and reads a cast from numbers or the time (先天) by the qi of the
  trigrams ("先天之卦，定事应之期，则取之卦气"). So `cast_count` is given only for a cast made by `from_thing()`, not
  for a 先天 cast that adds the hour such as 邻夜扣门借物占. In 老人有忧色占 the total is 10 and the old man was met on
  the road, so five days. The other examples count the total itself (少年 17, 牛 21, 鸡 10, 枯枝 10), although
  枯枝坠地占 was cast while walking ("偶行至中途").
- `whole_chart_total`: the whole chart total (全卦之数), for lasting things such as a house. 占卜克应之诀 says only
  "于体用互变之中，视全卦之数", but its three houses fit the sum of the 先天 numbers of the six trigrams of the
  original, nuclear and transformed hexagrams, which counts the body twice: 井之升 29 years, 丰之震 22, 益之中孚 31.
  The five trigrams of 体用互变 alone give 24, 18 and 26, and the cast totals are 29, 27 and 44. 万物赋 may read 全卦
  by the two trigrams of the original hexagram ("应远，则全卦相同……假如天地否卦，上天一而下地八"), which does not fit
  the houses. For 乾为天 and 坤为地 it follows `PlumBlossomRules.pure_nuclear`.
- `qi`: the branches and stems of the days, months and years of each trigram's qi (卦气之日) with its relation to
  the body: "看卦中有生体之卦，则事应于生体卦气之日；有克体之卦，则事败于克体卦气之日". `number` is its 先天 number,
  for the days a trigram that overcomes the body holds a good matter back ("若乾克体，阻一日，兑克体，阻二日之类推之")
  and for the days of an outcome in 万物赋 ("巽五日而坤八日，离三朝而坎六朝"). The stems of each phase are those of
  十天干, as 先天后天论 uses them: "乾、兑则应如庚、辛及申金之日".
- `stage`: the use at once, the nuclear trigrams in the middle, the transformed use at the end
  ("用为占之即应，互为中间之应，变为事占之终应").

`chart.timing` 给出成卦之数（行立坐只用于后天物卦方卦起卦）、全卦之数、各卦卦气所值地支和天干及其与体卦的生克、
用互变的先后。只列候选和依据，不定单一应期，年月日由读者按事之久暂选取。

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)  # 老人有忧色占
chart = icp.PlumBlossomDivinationEngine().interpret(cast, posture=icp.Posture.WALKING)
chart.timing.cast_total, chart.timing.cast_count  # (10, Fraction(5, 1))
chart.timing.to_dict()["cast_count"]  # '5'; an odd total halved gives a fraction such as '17/2'
[(q.trigram, q.relation and q.relation.label, "".join(b.label for b in q.branches)) for q in chart.timing.qi]
# [('巽', None, '寅卯'), ('乾', '克体', '申酉'), ('乾', '克体', '申酉'), ('乾', '克体', '申酉'), ('巽', '比和', '寅卯')]
```

For 井之升, the house of the 田 family (屋宅之占诀), the whole chart total is 29, and the branches include the book's
"亥子水年月日，当有进益" for the use 坎, "寅卯年当大快意，比和之气也" for the body 巽, and its warning for 兑:

```python
third = icp.PlumBlossomRules(three_number_line=icp.ThreeNumberLine.THIRD)
hexagram = icp.PlumBlossomCaster(third).from_numbers(6, 5, 5).hexagram  # 井, line 5 moving
chart = icp.PlumBlossomDivinationEngine().interpret(hexagram)
chart.whole_chart_total  # 29
[(q.trigram, q.relation and q.relation.label, "".join(b.label for b in q.branches)) for q in chart.timing.qi]
# [('巽', None, '寅卯'), ('坎', '生体', '亥子'), ('兑', '克体', '申酉'), ('离', '体生', '巳午'), ('坤', '体克', '辰戌丑未')]
```

The book names the branches of a trigram's qi in two ways. 克应之诀 reads them by phase
("看卦中有坤、艮，则断其辰、戌、丑、未之土月日"), and 占卦诀 by the trigram ("于八卦时序类决其日时"); 屋宅之占诀 has
"酉年月日" for 兑 but "亥子水年月日" for 坎. 生产占 defines the qi of a trigram by 时序 ("于八卦时序之类次之"), while
most worked readings go by phase, and 时序 also has entries by phase for 艮 and 坤 ("土年月日时", "辰戌丑未月").
先天后天论 gives both ("乾、兑则应如庚、辛及申金之日，或坤为戌、亥之日时，兑为酉日时……或震取卯，巽取辰之类"), with
戌亥, the branches of 乾, for 坤, probably an error of the text for 乾. `PlumBlossomRules.timing_branches` chooses, by
phase by default. For 观梅占 and 牡丹占 the book reads the time from the trigrams rather than a count
("午时者，离明之象", from the transformed use 离 of 姤之鼎), so the library does not pick one count or one time: it lists them.

Not covered: the numbers in 时序 ("一四九年月日时" for 乾); the years of a phase that no trigram of the chart has,
which the book still reads, as in 丰之震: "虽不见坎，终是利水年"; and joining the 先天 and 后天 numbers for a far
outcome ("卦数时类，应近而不能决诸远者，必合先后之卦数取诀可也").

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
| `declining_season` | 受克为衰 (衰 is 死, as in 体用总诀) | 泄气为衰 (衰 is 休, as in the list 八卦旺衰 in other online copies) |
| `timing_branches` | 五行取支 (the branches of the trigram's phase, as in 克应之诀) | 卦位取支 (the branches of the trigram's direction, as in 时序) |

In the Wikisource transcription 衰 is always the trigram that the month overcomes (死): 体用总诀 has
"衰者，春坤、艮，秋震、巽，夏乾兑，冬离，四季之月坎是也", and 卷一 卦气衰 and 衰旺论 list the same trigrams. Other online copies
have a list 八卦旺衰, "乾、兑旺于秋，衰于冬；震、巽旺于春，衰于夏；坤、艮旺于四季，衰于秋", where the trigram generates the
month (休). It is not in the Wikisource transcription, and `GENERATES_SEASON` follows it.
The book also does not say whether its seasons start with the lunar months or with the 节.
Both month bases take the whole months 辰, 未, 戌 and 丑 as the earth months, not the last 18 days of each season.

`Hexagram.from_datetime()` is a different method (八字起卦): it uses the branches of the four pillars, with the month
branch and the 立春 year. It is unchanged.
