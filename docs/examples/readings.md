# 解卦与排盘

`interpret()` 返回完整的只读结果，不会修改卦象，因此同一个卦可以同时解卦和排盘。

```python
from datetime import datetime

import ichingpy as icp

dt = datetime(2026, 12, 16, 12)
hexagram = icp.Hexagram.from_datetime(dt)
pillars = icp.FourPillars.from_datetime(dt)

reading = icp.IChingDivinationEngine().interpret(hexagram)
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
```

## 周易解卦

```python
for text in reading.judgement:
    print(text.hexagram, text.line, text.text, text.is_main)
```

`judgement` 是根据动爻数量选出的断语。`line` 为 `None` 时表示卦辞；`is_main` 为 `False` 时，以另一条为主。

### 英文经文

英文经文用理雅各（James Legge）的英译本 *The Yî King*（《东方圣书》第十六卷，牛津，1882 年），已进入公有领域。`text` 取自其经文（卦辞、爻辞），`image` 取自其附录二象传（大象、小象）。录文来自 sacred-texts.com，所改正的少数录文错误列在 `data/iching_en.json` 的 `source` 中。括号内的词是理雅各在原文之外补足文意所加。

卦名用带声调的汉语拼音，因此履（10）与旅（56）同为 Lǚ。爻名直译中文：初九为 First Nine，九二为 Nine Two，上六为 Top Six，用九为 Use of Nine。

```python
icp.set_language("en")  # every engine created without a language (未指定语言的引擎都随之切换)
reading = icp.IChingDivinationEngine().interpret(icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1]))
print(reading.name, "->", reading.transformed.name)  # Qián -> Gòu
print(reading.judgement[0].line, reading.judgement[0].text)
# First Nine In the first (or lowest) NINE, undivided, (we see its subject as) the dragon lying hid (in the deep). It is not the time for active doing.
icp.set_language("zh")

english = icp.IChingDivinationEngine(language="en")  # keeps English whatever the display language (固定用英文)
```

## 六爻排盘

```python
print(chart.render())
print(chart.render(lang="en"))

for line in chart.lines:  # from the bottom line (从初爻开始)
    print(line.branch.label, line.relative.label, line.is_void)
```

六神和空亡需要 `day_pillar`。不传入时，`spirit` 和 `is_void` 为 `None`。

### 伏神

本卦缺某一六亲时，取本宫首卦同位之爻为伏神，伏于本卦该爻之下。`line.hidden` 为伏神的干支与六亲，`render()` 将其显示在六神之后的一列。伏神不需要日柱或月柱。

每个卦的外卦都有土爻，而其余四种五行在每个本宫首卦中各只出现一次，所以缺失的六亲总是恰好伏于一爻之下。

### 月建与日辰

传入 `month_pillar` 后，每爻有：

- `strength`：其五行在月令中的旺衰（旺相休囚死）
- `is_month_broken`：是否被月建所冲（月破）

同时传入 `month_pillar` 和 `day_pillar` 后，被日辰所冲（日冲）之爻有 `day_clash`：

- `DayClash.HIDDEN_MOVEMENT`（暗动）：旺相的静爻
- `DayClash.DAY_BREAK`（日破）：休囚的静爻
- `DayClash.CLASH_FILLED`（冲实）：旬空的静爻，不论旺衰（冲空则实）
- `DayClash.SCATTERED`（冲散）：休囚的动爻。旺相的动爻没有 `day_clash`。

`chart.transformed` 的各爻没有 `day_clash`。

```python
for line in chart.lines:
    print(line.branch.label, line.strength, line.is_month_broken, line.day_clash)
```

### 旬空：真空与假空

同时传入两柱后，旬空之爻有 `void_kind`：确实作空论的为 `VoidKind.TRUE_VOID`（真空），空而不作空论的为 `VoidKind.FALSE_VOID`（假空）。依《增删卜易》旬空章："旺不为空，动不为空，动而化空，伏而旺相，皆不为空，有日建动爻生扶者，亦不为空。月破为空，有气不动亦为空，伏而被克亦为空，真空为空。"旬空之爻按以下顺序判断：

1. 动爻为假空（动不为空）
2. 被日冲而冲实者为假空
3. 月破者为真空（月破为空）
4. 在月令为旺者为假空（旺不为空）
5. 日辰或动爻生之或与之五行相同者为假空（有日建动爻生扶者，亦不为空）
6. 其余为真空（有气不动亦为空）

原文没有给出各条的先后，此处的顺序是本库的取舍。在 `chart.transformed` 中，动爻位置上的空爻为假空（动而化空）。伏神也有 `is_void`、`strength`、`is_month_broken` 和 `void_kind`：旬空的伏神旺相者为假空（伏而旺相），否则为真空。`render()` 在行末、日冲之前标出真空或假空。

此处"真空"取广义，即确实为空。《增删卜易》另有狭义的真空，指五行在月令中为死的空爻（"春土夏金秋是木，三冬逢火是真空"），这些爻在此同样判为真空。

出空、填实是对时间的推断，不属于排盘，故不实现。

### 动变、合冲与十二长生

传入 `day_pillar` 后，每爻有 `day_stage`，即对日辰的十二长生。默认只报长生、帝旺、墓、绝，依《增删卜易》生旺墓绝章："余得验者，只验生旺墓绝，其余不验。"被日辰或月建所合（六合）之爻有 `day_combination` 或 `month_combination`：静爻为合起，动爻为合绊（"静而逢合，谓之合起；动而逢合，谓之合绊"）。`combined_by` 列出地支与之相合的动爻。

动爻另有以下字段，均相对其变爻而言：

- `change_relation`：变爻生之或克之为回头生、回头克，此外还有比和、我生、我克
- `progression`：化进神或化退神（进神退神章）
- `change_stage`：本爻五行在变爻地支上的十二长生阶段，如化墓、化绝
- `recitation`：变爻地支与本爻相冲为反吟，地支相同为伏吟
- `changes_into_combination`：变爻地支是否与本爻相合（化扶、化合）

卦有：

- `harmony`：初与四、二与五、三与上两两相冲为六冲，两两相合为六合。六冲变六合等由 `chart.harmony` 和 `chart.transformed.harmony` 判断
- `inner_recitation` 和 `outer_recitation`：内卦、外卦有动爻时，该卦的反吟或伏吟
- `three_harmonies`：动爻所成的三合局，即三合章的四种情形：三爻皆动；两爻动、一爻静；初爻与三爻动，加一变爻；四爻与六爻动，加一变爻
- `lone_line`：只有一爻动为独发，只有一爻静为独静
- `inner_outer_moving`：内外卦是否都有动爻（内外竞发，千金赋："内外竞发，事必翻腾"）
- `chaotic_moving`：乱动。千金赋说"卦中动爻少者，吉凶自有条理……若内卦外卦纷纷乱动，则吉凶不定"，但没有给出动爻数，所以本库以内外卦俱动且动爻不少于 `SixLinesRules.chaotic_moving_lines`（默认 4，即无论哪几爻动，内外卦都必然有动爻的最少数目）为乱动

一爻既被冲又被合时有 `clash_combination`。`clashes` 和 `combinations` 列出冲与合各自的来源（`RelationSource`）：本爻所化之变爻（回头冲、化合）、他爻之动（`clashed_by`、`combined_by`）、日辰或月建。`kind`（`ClashCombination`）按冲、合哪一方离本爻更近来定，由近及远即上列顺序：

- 冲更近为冲中逢合。六冲章，午月丙辰日得恒之豫："世爻酉金，化卯相冲……幸辰日合之，冲中逢合"；童试章："世与父爻，动而逢冲，若得日月动爻相合者，谓之冲中逢合"
- 合更近为合处逢冲。千金赋"合遭破以无功"句："旧注爻相合……若日月动爻冲克者，则为合处逢冲"
- 远近相同为冲合并见，实际上即日与月各占其一。原书未分先后

远近的次序是本库对这三段原文的归纳。恒之豫中，冲来自本爻之变，合来自日辰；千金赋中，爻与爻相合，冲来自日、月或动爻。童试章没有说冲从何来，若单读童试章，凡动爻逢冲、又得日月动爻相合者皆为冲中逢合；本库则把只被日或月所冲、而有另一动爻来合之爻判为合处逢冲，把日冲月合或月冲日合之爻判为冲合并见。

`render()` 在爻后标出动变：回头生或回头克、化进神或化退神、所化的长生阶段、反吟或伏吟、化扶，并在行末标出冲中逢合或合处逢冲。其余字段见 `to_dict()`。

```python
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
for line in chart.lines:
    print(line.branch.label, line.day_stage, line.change_relation, line.progression, line.recitation)
print(chart.harmony, chart.inner_recitation, chart.outer_recitation, chart.lone_line)
```

### 用神、元神、忌神、仇神与飞伏

向 `interpret()` 传入 `useful_god`，指定代表所占之事的六亲，或 `icp.HexagramRole.SUBJECT`（世）、`OBJECT`（应）。何事取何六亲见《增删卜易》用神章（父母主父母、文书，官鬼主功名及妻占夫，妻财主财物，等等），由调用者决定。

- `chart.useful_god`：用神的六亲、五行及所在：卦中（上卦）、日辰、月建或伏神。`candidates` 列出所有带用神的爻，并注明来源（`UsefulOrigin`）：本卦之爻（本卦）、别的六亲的动爻所化出之爻（变出）或伏神（伏藏）。多于一个即两现，如两现章豫之归妹，第三个子孙即初爻所化之巳火。静爻的变爻并不存在，因此从不计入。`chosen` 为所取之爻，规则无法区分时为 `None`；`positions` 为其中本卦之爻的位置
- `line.god`：用神、元神（生用神者）、忌神（克用神者）或仇神（克元神、生忌神者），依用神元神忌神仇神章。伏神也有此字段
- `line.god_state`：元神或忌神在两柱俱全时，元神忌神衰旺章中使其能生克（`able`）、不能生克（`unable`）的情形，以及结论 `outcome`（`RuleOutcome`）：有效、无效、规则冲突（两类情形并存，原书未分先后）或依据不足（无一情形）。引擎不设通用的优先级或打分，只在原文或卦例有据时裁决冲突（`resolution`，`RuleResolution`）：元神忌神同动则接续相生（元忌同动，接续相生，依大过之鼎），元神有效、忌神无效。元神无一能生之情形者为无效（`NOT_STRONG`，"元神虽生用神，须要旺相，方能生得用神"）。`is_able` 为 `True`、`False` 或 `None`（不确定）
- `hidden.flying_relation`：飞生伏、飞克伏、伏生飞（泄气）、伏克飞或比和（飞伏神章），每个排盘都有
- `hidden.emergence`、`hidden.obstruction`、`hidden.outcome` 和 `hidden.can_emerge`：两柱俱全时，伏神有用的六种情形、伏神终不得出的五种情形及其结论，同样分为上述四种。终不得出的情形不能单独压过有用的情形：如该章酉月丙辰日得地风升，所伏午火休囚无气，但其飞神丑土旬空，至午日而出（空下伏神，易于引拔，`RuleResolution.VOID_FLYING`）
- `line.change_day_clash`：动爻的变爻是否逢日冲（变爻逢日冲）。这只是事实。化散是判断（`GodCondition.CHANGES_INTO_SCATTER`）：动散章说"旺相者，冲之不散；有气者，冲之不散"，所以默认只有无气的变爻才算化散。变爻被月建所冲为化破

原书没有定义"休囚无气"（见于衰而又绝、伏神和化散），所以 `SixLinesDivinationEngine.has_qi` 是工程上的近似。一爻满足以下任一条件即为有气：旺相；月令有其余气（月令余气：辰月木、未月火、戌月金、丑月水）；日辰与之五行相同或生之；日辰或月建与之相合；于日辰为长生或帝旺；本身有气的生扶者与之五行相同或生之（有效生扶）；化出生之之爻（回头生）。

`render()` 在世或应之后显示 `god`。应期和旬空之爻出空的日期未实现：原书按事类和卦例给出，而没有可以计算的通则。卦身未实现。

```python
chart = icp.SixLinesDivinationEngine().interpret(
    hexagram, day_pillar=pillars.day, month_pillar=pillars.month, useful_god=icp.SixRelative.WEALTH
)
print(chart.useful_god.source, chart.useful_god.candidates, chart.useful_god.chosen)
for line in chart.lines:
    print(line.branch.label, line.god, line.god_state and line.god_state.outcome, line.hidden and line.hidden.outcome)
```

### 流派

各家对部分情形看法不同。默认依《增删卜易》，可用 `SixLinesRules` 修改：

```python
rules = icp.SixLinesRules(
    strong=frozenset({icp.SeasonalStrength.PROSPEROUS, icp.SeasonalStrength.STRONG}),  # 旺相为强（默认）
    month_break_is_weak=True,  # 月破之爻不论五行旺衰，皆为弱（默认）
    void_day_clash=icp.VoidDayClash.FILLED,  # 旬空之爻逢日冲为冲实（默认）
    scatter=icp.ScatterRule.WEAK,  # 动爻休囚逢日冲为冲散（默认）
    void_strong=frozenset({icp.SeasonalStrength.PROSPEROUS}),  # 旺不为空（默认）
    earth_growth=icp.EarthGrowth.WITH_WATER,  # 水土同宫，土长生在申（默认）
    growth_stages=frozenset(icp.GrowthStage),  # 报全部十二长生（默认只报生旺墓绝）
    trigram_reversal=icp.TrigramReversal.BRANCH_CLASH,  # 内外卦反吟以爻支相冲论（默认）
    useful_choice=icp.UsefulChoice.CLASSICAL,  # 两现依古法取旺、动、不破、不空、不伤者（默认）
    absent_useful=icp.AbsentUseful.DAY_MONTH_THEN_HIDDEN,  # 用神不上卦先取日月，后取伏神（默认）
    chaotic_moving_lines=4,  # 内外卦俱动且至少四爻动为乱动（默认；2 则内外竞发即乱动）
)
chart = icp.SixLinesDivinationEngine(rules).interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
```

- `strong`：在暗动、冲散和旬空伏神中算作强的旺衰，即旺相为强的范围
- `month_break_is_weak`：只影响土爻，因为辰戌、丑未相冲而五行相同。设为 `False` 时，戌月的辰爻按五行为强，所以戌日冲之为暗动
- `void_day_clash`：`FILLED` 为冲实。`BY_STRENGTH` 把旬空之爻当作普通静爻（暗动或日破），`IGNORED` 不论日冲，没有 `day_clash`。只有天干为戊、己的日子，日支才会冲到空亡之支
- `scatter`：`WEAK` 使休囚的动爻冲散，旺衰的判断与日破相同；变爻则只有无气时才化散（见 `has_qi`）。《增删卜易》说休囚者也很少冲散（"休囚者，间有冲散，亦千百中之一二耳"），所以 `NEVER` 严格依此，一律不散。`EXCEPT_MONTH_BRANCH` 依《易冒》，除地支为月建者外，动爻逢日冲皆散："动爻遇日辰相冲，苟非月建，则谓之散。"
- `earth_growth`：`WITH_WATER` 使土用水的十二长生（长生在申），即水土同宫，依生旺墓绝章："故知土长生于申"。`WITH_FIRE` 使土用火的十二长生（长生在寅），即火土同宫
- `growth_stages`：报出的十二长生阶段，其余为 `None`
- `trigram_reversal`：`BRANCH_CLASH` 以一卦三爻地支与所变之卦三爻地支相冲为反吟，与《增删卜易》反伏章的所有卦例相合（升变观、观变坤、巽变观、比之井、临之中孚）。`DIRECTION` 依《卜筮正宗》，以两卦后天方位相对为反吟（乾巽、坎离、艮坤、震兑）。伏吟两种方法相同：所变之卦地支与本卦相同，只有乾、震如此
- `useful_choice`：用神两现时，`CLASSICAL` 依两现章所引古法，先取旺相，再取动爻，再取不破、不空、不伤之爻："舍其休囚而用旺相，舍其静爻而用动爻，舍其月破而用不破，舍其旬空而用不空，舍其被伤而用不伤"。`VOID_OR_BROKEN` 先取旬空之爻，再取月破之爻，这是野鹤在同章所述的经验（"常舍其不空而用旬空，舍其不破而用月破"）；该章三个卦例都取此爻断应期。能伤爻者为日辰、月建、他爻之动，或本爻的变爻（回头克）。变出之爻是静爻，只有日辰和月建能伤它
- `absent_useful`：卦中无用神时，`DAY_MONTH_THEN_HIDDEN` 先看日辰，地支五行与用神相同则取日辰，其次取月建，再次取伏神，依飞伏神章："凡卦，用神不现者，即以日月为用神。倘日月非用神，须于本宫首卦寻之"。`HIDDEN` 一律取伏神
- `chaotic_moving_lines`：内外卦俱动时，构成乱动的最少动爻数。原书没有给出数目。4 是无论哪几爻动、内外卦都必然有动爻的最少数目；设为 2 则凡内外竞发皆为乱动
- `void_strong`：使旬空静爻成为假空的旺衰。《增删卜易》只说旺，并说仅仅有气的爻仍为空（有气不动亦为空）。若以旺相论，加入相

`chart.transformed` 是变卦的排盘，没有动爻时为 `None`。变卦的六亲按本卦的卦宫计算，不装世应、六神和伏神，也不论日冲，但各爻有 `strength`、`is_month_broken`，动爻位置上还有 `void_kind`。

### 引文

《增删卜易》引文依[劝学网](https://www.quanxue.cn/qt_mingxiang/zengshanpyindex.html)录本，其底本为民国三十年上海锦章书局《考证增删卜易》。各网上录本互有出入，也可能与印本不同；部分 docstring 注明了另一录本的不同读法。《卜筮正宗》引文核对过其反吟卦定例的网上录本。《易冒》与增删黄金策千金赋的引文未核对原文。

## 导出

两种结果都可以用 `to_dict()` 导出，见[导出为 JSON](export.md)。
