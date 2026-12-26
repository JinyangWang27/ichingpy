# 梅花易数

`PlumBlossomCaster` 按《梅花易数》起卦，目前支持年月日时起卦、两数三数起卦和后天端法（物卦方卦）起卦。书中的其他起卦法，如字占、声音占、物数占，尚未支持。

每次起卦恰有一个动爻。起卦结果记录了起卦的方式，`hexagram` 给出本卦。

## 年月日时起卦
由年支数（子为 1）、农历月、农历日和时支数得卦：

- 上卦：(年 + 月 + 日) 除以 8 的余数
- 下卦：(年 + 月 + 日 + 时) 除以 8 的余数
- 动爻：(年 + 月 + 日 + 时) 除以 6 的余数

余数为 0 时取 8 或 6。书中观梅占为辰年十二月十七日申时，即 2025 年 1 月 16 日 16:00：

```python
from datetime import datetime

import ichingpy as icp

cast = icp.PlumBlossomCaster().from_datetime(datetime(2025, 1, 16, 16, 0))
cast.numbers  # (5, 12, 17, 9)
cast.upper_trigram.name, cast.lower_trigram.name, cast.moving_line  # ('兑', '离', 1)
hexagram = cast.hexagram  # 革 -> 咸
hexagram.get_nuclear()  # 姤
```

用农历日期起同一卦：
```python
cast = icp.PlumBlossomCaster().from_lunar(icp.EarthlyBranch.Chen, 12, 17, icp.EarthlyBranch.Shen)
```

## 报数起卦
第一个数定上卦，第二个数定下卦。两数起卦以两数之和定动爻。三数起卦默认以三数之和定动爻，也可只用第三个数。

```python
cast = icp.PlumBlossomCaster().from_numbers(28, 36)  # 震 over 震, moving line 4
rules = icp.PlumBlossomRules(three_number_line=icp.ThreeNumberLine.THIRD)
cast = icp.PlumBlossomCaster(rules).from_numbers(7, 5, 3)  # 艮 over 巽, moving line 3
```

## 后天端法
所见之物的卦为上卦，其方位之卦为下卦，动爻由两卦的先天数加时数而定："以物为上卦，方位为下卦，合物卦之数与方卦之数加时数以取动爻"（物卦起例）。某物、某方位属何卦由调用者决定。老人有忧色占中，老人（乾）往巽方行：

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)  # 姤, moving line 4
cast.total, cast.is_posterior  # (10, True)
```

先有卦而后有数，所以这是后天起卦；其他起卦法都从数开始（先天）。书中两者的应期算法不同（见下文应期）。后天起卦必须有时辰（"后天起卦定爻必加时而后可"），各卦按先天数计，先天后天论取先天数而不取洛书数（"今人多以坎一、坤二……之数为用"）；不支持洛书数。

## 体用与生克
`PlumBlossomDivinationEngine` 排出一次起卦的结果：本卦、互卦、变卦（本互变），体卦与用卦（体用），以及其余各卦与体卦的关系（比和、生体、体生、克体、体克）。有动爻的经卦为用卦，另一经卦为体卦。体卦一侧的互卦经卦为体互，用卦一侧的为用互，变卦在用卦一侧的经卦也称变卦。

观梅占：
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

| 经卦 | 观梅占 | 与体卦的关系 |
| --- | --- | --- |
| `body`（体卦） | 兑金 | |
| `use`（用卦） | 离火 | 克体 |
| `body_nuclear`（体互） | 乾金 | 比和 |
| `use_nuclear`（用互） | 巽木 | 体克 |
| `transformed_use`（变卦） | 艮土 | 生体 |

用其他方法起的卦，只要恰有一个动爻，也可以排盘：动爻多于或少于一个时，体用没有定义。卦和经卦在每次访问时重新生成，因此修改它们不会改变排盘。卦气旺衰、体党用党、八卦类象、外应和应期见下文。

## 卦气旺衰、体党用党与生体生用
`chart.seasonal_qi` 给出体卦、用卦、体互、用互和变卦在起卦之月的旺衰：其五行的旺相休囚死，以及《梅花易数》所说的盛或衰。体用总诀说"体之卦气宜盛不宜衰"（维基文库录本断作"刻应变卦为事之终。应体之卦气"，此处将"应"读入上句，作"变卦为事之终应"），又说"盛者如春震、巽、秋乾、兑，夏离，冬坎，四季之月坤、艮是也"。年月日时起卦默认取起卦的农历月（正月为寅，十二月为丑）；如需其他月份，或报数起卦，可向 `interpret()` 传入 `month`。没有月份时，`seasonal_qi` 为 None。

`chart.parties` 给出体互、用互、变卦中的体党和用党："体党多而体势盛，用党多则体势衰。如卦体是金，而互变皆金，则是体之党多"。每个成员记录其五行与体卦、用卦五行的关系，`balance` 说明哪一党多。两党相当时，书中没有规则，所以 `balance` 为 `PartyBalance.EVEN`，不偏向任何一方。本库不断吉凶。

观梅占，十二月（丑，土月）：
```python
chart = icp.PlumBlossomDivinationEngine().interpret(cast)
chart.month.label  # '丑'
[(q.trigram, q.strength.label, q.vigor.label) for q in chart.seasonal_qi]
# [('兑', '相', '不盛不衰'), ('离', '休', '不盛不衰'), ('乾', '相', '不盛不衰'), ('巽', '囚', '不盛不衰'), ('艮', '旺', '盛')]
[(m.trigram, m.side.label) for m in chart.parties.members]  # [('乾', '体党'), ('巽', '非党'), ('艮', '非党')]
chart.parties.balance.label  # '体党多'
```

`chart.support` 给出同样这三卦中五行生体（生体）或生用（生用）之卦。书中将此与党分开：党是五行相同（"如卦体是金，而互变皆金，则是体之党多"），而其卦例单独论及相生之卦。观梅占中，用互巽木生助用卦离火，离火克体（"互中巽木，复三起离火，则克体之卦气盛"；其他网上录本"复三起离火"作"复生离火"），变卦艮土生体（"变为艮土，兑金得生"）。西林寺牌额占中，用互坤属用党，却仍生体（"用互俱生体"）。生扶没有多寡的比较：体用论只数生体之卦（"生体多者则愈吉"），所以 `body_support` 可以计数，并结合用卦本身的 `use_relation`，但书中没有给出体卦所得生扶与用卦所得生扶如何权衡的规则。

```python
[(m.trigram, m.side.label) for m in chart.support.members]  # [('乾', '不生体用'), ('巽', '生用'), ('艮', '生体')]
[role.label for role in chart.support.body_support]  # ['变卦']
[role.label for role in chart.support.use_support]  # ['用互']
```

## 八卦类象
`TrigramImage` 给出《梅花易数》卷一所列各卦所象之物，`chart.images` 给出排盘中五卦的类象。书中有三份列表：

- `cast_things`：物卦起例中的八卦万物属类，即从所见之物起卦时定上卦之物（"以物为上卦"），如老人为乾、牛为坤。
- `things`：八卦类象。
- `categories`：其后的八卦万物属类，按 `ImageCategory` 分门（天时、地理、人物、人事、身体、时序、动物、静物等）。有些门类，如婚姻、求名，是书中对所占之事的断语，常分四季而论。它们是书中原文，本库不加应用。

本库不选择哪一象切合所问，也不从类象中作任何解读。观梅占中，书中从体卦取兑为少女，从用互取巽为股：

```python
chart = icp.PlumBlossomDivinationEngine().interpret(cast)
chart.images[icp.TrigramRole.BODY].get(icp.ImageCategory.PERSON)  # ('少女', '妾', '歌妓', '伶人', '译人', '巫师')
chart.images[icp.TrigramRole.USE_NUCLEAR].get(icp.ImageCategory.BODY)  # ('肱', '股', '气', '风疾')
icp.TrigramImage.of("乾").cast_things[:7]  # ('天', '父', '老人', '官贵', '头', '骨', '马')
chart.to_dict(images=True)["images"]  # the images by role; left out of to_dict() by default
```

文本来自维基文库的录本（一个网上版本），取自 GitHub 上该录本原始文本的副本，并转换为简体字。`TrigramImage.source()` 注明出处并列出所作的改动：在括号之外以"、"和"。"拆分条目，删去空条目，存疑的读法保留录文原样。书中坎没有列动物，艮没有列姓字，所以 `get()` 对它们返回空元组。无论显示语言为何，文本都只有汉语。书中在列表末尾说："右万物之象，庶事之多不止于此。占者宜各以其类而推之耳"。

## 外应
外应是起卦时遇到的事物，按其所属之卦或五行来读，与体卦的关系如同另一个用卦。《梅花易数》卷三占卜十应诀："外应者，外卦之应也。占卜之际，偶见外物之来者，即看其物属何卦。如火得离、水得坎之类……并看其卦与体卦生克比和之理，以决吉凶"。某物属何卦由读者判断；`TrigramImage` 列出书中的类象。颜色只论五行（"五色不论卦象"）。

`PlumBlossomOmen` 记录所观察到的外应：种类（`OmenKind`：外应、天时、地理、人事、方卦、动物、静物、声音、五色、日应）、所见之物、所属之卦或五行、是向起卦者而来还是离去（向背）、是否在动（动静），以及是真物还是只有其形色（真生真克）。`chart.omen_readings` 给出每个外应与体卦的关系。其余各项书中如下论之，本库不据此作判断：

- 向背："其克体之卦，器物方来，其祸将至，去则祸散。其生体之卦，器物方来则吉，去则吉已过矣。其他应兆皆然"。
- 动静："动而吉者，应吉之速；动而凶者，应凶之速；不动而应者，吉凶之末见也"（维基文库录本作"末"，疑为"未"）。
- 真生真克："真火能克金，形色则不能克"，不能克者作用轻微（"不能克则不顺而已"）；灯是真火，但微弱："微细而轻，小不利耳"。

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)  # 老人有忧色占, 姤之巽
omens = [
    icp.PlumBlossomOmen.of("乾", kind=icp.OmenKind.PERSON, thing="老人", bearing=icp.OmenBearing.APPROACHING, moving=True),
    icp.PlumBlossomOmen(phase=icp.FivePhase.WATER, kind=icp.OmenKind.COLOUR, thing="黑衣"),
]
chart = icp.PlumBlossomDivinationEngine().interpret(cast, omens=omens)  # 巽 is the body
[(r.omen.thing, r.relation.label) for r in chart.omen_readings]  # [('老人', '克体'), ('黑衣', '生体')]
```

未涵盖：按其内容而非所属之卦来读的外应（言语、写字，以及"鸦报灾，鹊报喜"之类的征兆）；以及复明方卦之应中，以方位参照用卦（"而以用卦参详"）、按来向论卦气盛衰（"水从坤、艮来，则坎之卦气衰"），和方位克某卦则不以该卦论的规则（"震、巽之方，不论坤、艮"）。没有外应时只看卦，如静占所说："凡占在静室，无所闻见，则无外卦，即不论外卦"。

## 应期
`chart.timing` 给出书中推断应期的四种方法。它们是候选，各附其规则，而不是单一答案。各数没有单位：书中速应之事以日计，长久之事以月或年计（"远者，以全卦之数为年期；近者，以全卦之数为月期。又近者，以全卦为日期也"）。

- `cast_total`：成卦之数；`cast_count` 再按起卦者的姿态（端法）计算："行则应速，以逐成卦之数，中分而取其半也。坐则事应迟，当倍其成卦之数而定之也。立则半迟半速，止以成卦之数定之可也"。`Posture` 中行为 1/2，立为 1，坐为 2；书中没有给出走和卧的数（"走则愈速，卧则愈迟"）。卷二先天后天论只把此法用于物卦方卦起卦（后天，"后天则以卦数加时数，总之而分行卧坐立之迟速"），而报数或年月日时起卦（先天）则看卦气（"先天之卦，定事应之期，则取之卦气"）。所以只有用 `from_thing()` 起的卦才给出 `cast_count`，加时数的先天卦（如邻夜扣门借物占）不给。老人有忧色占中，成卦之数为 10，老人是在路上遇见的，所以为五日。其他卦例都直接用成卦之数（少年 17、牛 21、鸡 10、枯枝 10），尽管枯枝坠地占是在行走中起卦的（"偶行至中途"）。
- `whole_chart_total`：全卦之数，用于房屋等长久之事。占卜克应之诀只说"于体用互变之中，视全卦之数"，但书中三所房屋的卦例都与本卦、互卦、变卦六个经卦的先天数之和相合，其中体卦计了两次：井之升 29 年，丰之震 22 年，益之中孚 31 年。只取体用互变五卦则得 24、18、26，成卦之数则为 29、27、44。万物赋或以本卦的两经卦论全卦（"应远，则全卦相同……假如天地否卦，上天一而下地八"），这与房屋的卦例不合。乾为天、坤为地依 `PlumBlossomRules.pure_nuclear`。
- `qi`：各卦卦气所值的日、月、年的地支和天干（卦气之日），及其与体卦的关系："看卦中有生体之卦，则事应于生体卦气之日；有克体之卦，则事败于克体卦气之日"。`number` 是其先天数，用于克体之卦阻滞好事的日数（"若乾克体，阻一日，兑克体，阻二日之类推之"），以及万物赋中应事的日数（"巽五日而坤八日，离三朝而坎六朝"）。各五行的天干即十天干所配，与先天后天论所用相同："乾、兑则应如庚、辛及申金之日"。
- `stage`：用卦为即时之应，互卦为中间之应，变卦为最终之应（"用为占之即应，互为中间之应，变为事占之终应"）。

```python
cast = icp.PlumBlossomCaster().from_thing("乾", "巽", icp.EarthlyBranch.Mao)  # 老人有忧色占
chart = icp.PlumBlossomDivinationEngine().interpret(cast, posture=icp.Posture.WALKING)
chart.timing.cast_total, chart.timing.cast_count  # (10, Fraction(5, 1))
chart.timing.to_dict()["cast_count"]  # '5'; an odd total halved gives a fraction such as '17/2'
[(q.trigram, q.relation and q.relation.label, "".join(b.label for b in q.branches)) for q in chart.timing.qi]
# [('巽', None, '寅卯'), ('乾', '克体', '申酉'), ('乾', '克体', '申酉'), ('乾', '克体', '申酉'), ('巽', '比和', '寅卯')]
```

井之升，田家屋宅（屋宅之占诀），全卦之数为 29，所列地支中有书中对用卦坎所说的"亥子水年月日，当有进益"，对体卦巽所说的"寅卯年当大快意，比和之气也"，以及书中对兑的警示：

```python
third = icp.PlumBlossomRules(three_number_line=icp.ThreeNumberLine.THIRD)
hexagram = icp.PlumBlossomCaster(third).from_numbers(6, 5, 5).hexagram  # 井, line 5 moving
chart = icp.PlumBlossomDivinationEngine().interpret(hexagram)
chart.whole_chart_total  # 29
[(q.trigram, q.relation and q.relation.label, "".join(b.label for b in q.branches)) for q in chart.timing.qi]
# [('巽', None, '寅卯'), ('坎', '生体', '亥子'), ('兑', '克体', '申酉'), ('离', '体生', '巳午'), ('坤', '体克', '辰戌丑未')]
```

书中以两种方式指明卦气的地支。克应之诀按五行（"看卦中有坤、艮，则断其辰、戌、丑、未之土月日"），占卦诀按卦（"于八卦时序类决其日时"）；屋宅之占诀对兑说"酉年月日"，对坎却说"亥子水年月日"。生产占以时序定卦气（"于八卦时序之类次之"），而多数卦例按五行论，时序中艮和坤也有按五行的条目（"土年月日时"、"辰戌丑未月"）。先天后天论两种都有（"乾、兑则应如庚、辛及申金之日，或坤为戌、亥之日时，兑为酉日时……或震取卯，巽取辰之类"），其中坤为戌亥，而戌亥是乾的地支，可能是原文"乾"字之误。`PlumBlossomRules.timing_branches` 可作选择，默认按五行。观梅占和牡丹占中，书中从卦象而非从数读出时间（"午时者，离明之象"，取自姤之鼎的变卦离），所以本库不选定单一的数或时间，而是全部列出。

未涵盖：时序中的数（乾为"一四九年月日时"）；排盘中没有任何一卦属于的五行之年，书中仍会论及，如丰之震："虽不见坎，终是利水年"；以及远期应验时合先天、后天卦数（"卦数时类，应近而不能决诸远者，必合先后之卦数取诀可也"）。

## 规则
流派不同之处由 `PlumBlossomRules` 选择：

| 规则 | 默认 | 另一选择 |
| --- | --- | --- |
| `year_boundary` | 春节换年（农历年，同书中） | 立春换年 |
| `leap_month` | 闰月按本月 | 闰月按下月 |
| `day_boundary` | 子初换日（23:00，同 `FourPillars`） | 子正换日（午夜） |
| `three_number_line` | 总数取爻 | 第三数取爻 |
| `numbers_add_hour` | `False` | `True` 时动爻加上时支数 |
| `pure_nuclear` | 互其变卦（乾为天、坤为地取变卦的互卦） | 乾坤自互 |
| `month_basis` | 农历月（起卦的农历月） | 节气月（四柱的月支） |
| `declining_season` | 受克为衰（衰为死，同体用总诀） | 泄气为衰（衰为休，同其他网上录本中的八卦旺衰表） |
| `timing_branches` | 五行取支（卦之五行的地支，同克应之诀） | 卦位取支（卦之方位的地支，同时序） |

维基文库录本中，衰总是指被月令所克之卦（死）：体用总诀有"衰者，春坤、艮，秋震、巽，夏乾兑，冬离，四季之月坎是也"，卷一卦气衰和衰旺论所列之卦相同。其他网上录本有一份八卦旺衰表，"乾、兑旺于秋，衰于冬；震、巽旺于春，衰于夏；坤、艮旺于四季，衰于秋"，其中衰为生月令之卦（休）。维基文库录本中没有这份表，`GENERATES_SEASON` 依此表。书中也没有说四季是从农历月开始还是从节开始。两种月份依据都把辰、未、戌、丑整月作为土月，而不是每季最后 18 天。

`Hexagram.from_datetime()` 是另一种方法（八字起卦）：它用四柱的地支，取月支，并以立春换年。此方法不变。
