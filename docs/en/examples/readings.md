# Readings and charts (解卦与排盘)

`interpret()` returns a complete, read-only result and does not change the hexagram, so one hexagram can have both results.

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

## I-Ching reading (解卦)

```python
for text in reading.judgement:
    print(text.hexagram, text.line, text.text, text.is_main)
```

`judgement` has the texts that decide the judgement, depending on the number of changing lines. `line` is `None` for the text of a hexagram. `is_main` is `False` if another text is more important.

`judgement` 是根据动爻数量选出的断语。`line` 为 `None` 时表示卦辞；`is_main` 为 `False` 时，以另一条为主。

### English texts (英文经文)

The English texts are James Legge's translation, *The Yî King* (The Sacred Books of the East, vol. XVI, Oxford, 1882), which is in the public domain. `text` comes from Legge's Text (卦辞, 爻辞) and `image` from his Appendix II, the Treatise on the Symbolism (大象, 小象). The transcription is from sacred-texts.com; `source` in `data/iching_en.json` lists the few transcription errors that were corrected. Words in parentheses are Legge's own additions to the Chinese.

Hexagram names are in Hanyu Pinyin with tone marks, so 履 (10) and 旅 (56) are both Lǚ. Line names translate the Chinese: 初九 is First Nine, 九二 is Nine Two, 上六 is Top Six and 用九 is Use of Nine.

英文经文用理雅各（James Legge）1882 年《易经》英译（东方圣书第十六卷），已进入公有领域。`text` 取自其经文（卦辞、爻辞），`image` 取自其附录二象传（大象、小象）。录文来自 sacred-texts.com，所改正的少数录文错误列在 `data/iching_en.json` 的 `source` 中。括号内的词是理雅各为补足文意所加。卦名用带声调的汉语拼音，因此履（10）与旅（56）同为 Lǚ。爻名直译中文：初九为 First Nine，九二为 Nine Two，上六为 Top Six，用九为 Use of Nine。

```python
icp.set_language("en")  # every engine created without a language (未指定语言的引擎都随之切换)
reading = icp.IChingDivinationEngine().interpret(icp.Hexagram.from_binary([3, 1, 1, 1, 1, 1]))
print(reading.name, "->", reading.transformed.name)  # Qián -> Gòu
print(reading.judgement[0].line, reading.judgement[0].text)
# First Nine In the first (or lowest) NINE, undivided, (we see its subject as) the dragon lying hid (in the deep). It is not the time for active doing.
icp.set_language("zh")

english = icp.IChingDivinationEngine(language="en")  # keeps English whatever the display language (固定用英文)
```

## Six Lines chart (六爻排盘)

```python
print(chart.render())
print(chart.render(lang="en"))

for line in chart.lines:  # from the bottom line (从初爻开始)
    print(line.branch.label, line.relative.label, line.is_void)
```

The spirits (六神) and void lines (空亡) need `day_pillar`. Without it, `spirit` and `is_void` are `None`.

六神和空亡需要 `day_pillar`。不传入时，`spirit` 和 `is_void` 为 `None`。

### Hidden lines (伏神)

When a relative (六亲) is missing from the hexagram, it is taken from the first hexagram of the palace (本宫首卦) and hides under the line at the same position. `line.hidden` has its stem, branch and relative, and `render()` shows it in a column after the spirits. Hidden lines need no pillar.

本卦缺某一六亲时，取本宫首卦（八纯卦）同位之爻为伏神，伏于本卦该爻之下。`line.hidden` 为伏神的干支与六亲，`render()` 将其显示在六神之后的一列。伏神不需要日月。

Every hexagram has an earth line in its outer trigram, and the other four phases appear once in each first hexagram, so a missing relative always hides under exactly one line.

每个卦的外卦都有土爻，而八纯卦中其余四行各只出现一次，所以缺失的六亲总是只伏于一爻之下。

### The month and the day (月建与日辰)

With `month_pillar`, each line has:

- `strength`: the strength of its phase in the month (旺相休囚死)
- `is_month_broken`: whether the month branch clashes it (月破)

With both `month_pillar` and `day_pillar`, a line that the day branch clashes (日冲) has `day_clash`:

- `DayClash.HIDDEN_MOVEMENT` (暗动): a strong static line
- `DayClash.DAY_BREAK` (日破): a weak static line
- `DayClash.CLASH_FILLED` (冲实): a void static line, whatever its strength (冲空则实)
- `DayClash.SCATTERED` (冲散): a weak changing line. A strong changing line has no `day_clash`.

The lines of `chart.transformed` have no `day_clash`.

传入 `month_pillar` 后，每爻有 `strength`（旺相休囚死）和 `is_month_broken`（月破）。同时传入 `month_pillar` 和 `day_pillar` 后，被日辰所冲之爻有 `day_clash`：静爻旺相为暗动，休囚为日破，旬空为冲实（冲空则实，不论旺衰）；动爻休囚为冲散，旺相则不散。变卦各爻没有 `day_clash`。

```python
for line in chart.lines:
    print(line.branch.label, line.strength, line.is_month_broken, line.day_clash)
```

### Void lines: 真空 and 假空 (旬空)

With both pillars, a void line has `void_kind`: `VoidKind.TRUE_VOID` (真空) if it really counts as void, or `VoidKind.FALSE_VOID` (假空) if it is void in name only. This follows 《增删卜易》旬空章: "旺不为空，动不为空，动而化空，伏而旺相，皆不为空，有日建动爻生扶者，亦不为空。月破为空，有气不动亦为空，伏而被克亦为空，真空为空。" A void line is, in this order:

1. 假空 if it is changing (动不为空)
2. 假空 if the day clash fills it (冲实)
3. 真空 if the month breaks it (月破为空)
4. 假空 if it is 旺 in the month (旺不为空)
5. 假空 if the day or a changing line generates it or has its phase (有日建动爻生扶者，亦不为空)
6. 真空 otherwise (有气不动亦为空)

The text gives no order between these cases; this is the order used. In `chart.transformed`, a void line at a changing position is 假空 (动而化空). A hidden line (伏神) also has `is_void`, `strength`, `is_month_broken` and `void_kind`: a void hidden line is 假空 if it is strong (伏而旺相), and 真空 otherwise. `render()` shows 真空 or 假空 at the end of the line, before the day clash.

同时传入两柱后，旬空之爻有 `void_kind`：真空或假空。依《增删卜易》旬空章，按以上顺序判断：动爻为假空；冲实为假空；月破为真空；旺为假空；日辰或动爻生扶为假空；其余为真空（有气不动亦为空）。原文没有给出各条的先后，此处的顺序是本库的取舍。变卦中动爻所化的空爻为假空（动而化空）。伏神也有 `is_void`、`strength`、`is_month_broken` 和 `void_kind`：伏而旺相为假空，否则为真空。

真空 here means "really void". 增删卜易 also uses 真空 in a narrow sense, for a void line whose phase is dead (死) in the month ("春土夏金秋是木，三冬逢火是真空"); those lines are 真空 here too.

此处"真空"取广义，即确实为空。《增删卜易》另有狭义的真空（春土夏金秋是木，三冬逢火是真空），在此同样判为真空。

The end of a void (出空, 填实) is a prediction of when, not a part of the chart, so it is not included.

出空、填实是应期的推断，不属于排盘，故不实现。

### Changes, combinations and stages of growth (动变、合冲与十二长生)

With `day_pillar`, each line has `day_stage`: its stage of growth (十二长生) against the day branch. By default only 长生, 帝旺, 墓 and 绝 are reported, after 《增删卜易》生旺墓绝章: "余得验者，只验生旺墓绝，其余不验。" A line that the day or month branch combines (六合) has `day_combination` or `month_combination`: 合起 if it is static and 合绊 if it is changing ("静而逢合，谓之合起；动而逢合，谓之合绊"). `combined_by` lists the changing lines whose branch combines it.

A changing line also has, against its changed line (变爻):

- `change_relation`: 回头生 or 回头克 if the changed line generates or overcomes it, and also 比和, 我生 or 我克
- `progression`: 化进神 or 化退神 (进神退神章)
- `change_stage`: the stage of growth of its phase at the changed branch, such as 化墓 or 化绝
- `recitation`: 反吟 if the changed branch clashes it, 伏吟 if it is the same branch
- `changes_into_combination`: whether the changed branch combines it (化扶, 化合)

The chart has:

- `harmony`: 六冲 if each line clashes the line three above it, 六合 if each combines it. 六冲变六合 and the like are read from `chart.harmony` and `chart.transformed.harmony`
- `inner_recitation` and `outer_recitation`: 反吟 or 伏吟 of the inner and outer trigram, if a line of the trigram changes
- `three_harmonies`: the harmonies (三合局) formed by changing lines, in the four cases of 三合章: three changing lines; two changing lines and a static line; lines 1 and 3 changing, with a changed line; lines 4 and 6 changing, with a changed line
- `lone_line`: 独发 if only one line changes, 独静 if only one line is static
- `inner_outer_moving`: whether both trigrams have a changing line (内外竞发, 千金赋: "内外竞发，事必翻腾")
- `chaotic_moving`: 乱动. 千金赋 says "卦中动爻少者，吉凶自有条理……若内卦外卦纷纷乱动，则吉凶不定", but gives no number, so a chart is 乱动 when both trigrams move and at least `SixLinesRules.chaotic_moving_lines` lines change (4 by default, the fewest with which both trigrams always move)

A line that is both clashed (冲) and combined (合) has `clash_combination`. `clashes` and `combinations` list where each comes from (`RelationSource`): the line's own changed line (回头冲, 化合), another changing line (`clashed_by`, `combined_by`), the day, or the month. `kind` (`ClashCombination`) is decided by which relation is nearer the line, in that order:

- 冲中逢合 if the clash is nearer. 六冲章, 午月丙辰日得恒之豫: "世爻酉金，化卯相冲……幸辰日合之，冲中逢合"; 童试章: "世与父爻，动而逢冲，若得日月动爻相合者，谓之冲中逢合"
- 合处逢冲 if the combination is nearer. 千金赋 on "合遭破以无功": "旧注爻相合……若日月动爻冲克者，则为合处逢冲"
- 冲合并见 if both are equally far, which in practice means one from the day and one from the month. The book does not say which came first

The order of nearness is this library's reading of the three passages. In 恒之豫 the clash is the line's own change and the combination is the day's; in 千金赋 the lines combine each other and the clash comes from the day, the month or a changing line. 童试章 does not say where the clash comes from, so read alone it would call every changing line that is clashed and then combined by the day, the month or a changing line 冲中逢合; here a line that only the day or the month clashes is 合处逢冲 if another changing line combines it, and 冲合并见 if the day clashes it and only the month combines it, or the other way round.

`render()` shows the marks of a change after the line: 回头生 or 回头克, 化进神 or 化退神, the stage it changes into, 反吟 or 伏吟, and 化扶, and at the end 冲中逢合 or 合处逢冲. The other fields are in `to_dict()`.

传入 `day_pillar` 后，每爻有 `day_stage`，即对日辰的十二长生。默认只报长生、帝旺、墓、绝（生旺墓绝章："余得验者，只验生旺墓绝，其余不验"）。被日、月所合之爻有 `day_combination`、`month_combination`：静爻为合起，动爻为合绊；`combined_by` 是与之相合的动爻。动爻另有：`change_relation`（回头生、回头克等）、`progression`（化进神、化退神）、`change_stage`（化墓、化绝等）、`recitation`（爻反吟、爻伏吟）、`changes_into_combination`（化合）。卦有 `harmony`（六冲、六合；六冲变六合等由本卦与变卦的 `harmony` 判断）、`inner_recitation` 和 `outer_recitation`（内外卦反吟、伏吟）、`three_harmonies`（三合章的四种成局）和 `lone_line`（独发、独静），以及 `inner_outer_moving`（内外竞发）和 `chaotic_moving`（乱动）。千金赋只说"内卦外卦纷纷乱动"，没有给出动爻数，本库以内外卦俱动且动爻不少于 `SixLinesRules.chaotic_moving_lines`（默认 4，即无论哪几爻动，内外卦都必然有动爻的最少数目）为乱动。

一爻既被冲又被合时有 `clash_combination`：`clashes`、`combinations` 列出冲与合的来源（`RelationSource`：本爻所化之变爻、他爻之动、日辰、月建），`kind`（`ClashCombination`）按哪一方离本爻更近来定，由近及远依次为变爻、动爻、日月。冲在先为冲中逢合（六冲章恒之豫"世爻酉金，化卯相冲……幸辰日合之"；童试章"动而逢冲，若得日月动爻相合者"），合在先为合处逢冲（千金赋"爻相合……若日月动爻冲克者"），远近相同（实际只有日与月各占其一）原书未分先后，记为冲合并见。远近的次序是本库对这三段原文的归纳。童试章未言冲自何来，若只依童试章，凡动而逢冲又得日月动爻相合者皆为冲中逢合，与本库取舍不尽相同（唯日、月冲而他爻动来合者，本库为合处逢冲；唯日冲月合或月冲日合者，本库为冲合并见）。`render()` 在行末标出冲中逢合或合处逢冲。

```python
chart = icp.SixLinesDivinationEngine().interpret(hexagram, day_pillar=pillars.day, month_pillar=pillars.month)
for line in chart.lines:
    print(line.branch.label, line.day_stage, line.change_relation, line.progression, line.recitation)
print(chart.harmony, chart.inner_recitation, chart.outer_recitation, chart.lone_line)
```

### The useful god (用神、元神、忌神、仇神与飞伏)

Pass `useful_god` to `interpret()` to name the relative (六亲) that stands for the matter, or `icp.HexagramRole.SUBJECT` (世) or `OBJECT` (应). Which matter needs which relative is listed in 《增删卜易》用神章 (父母 for parents and documents, 官鬼 for office and a wife asking about her husband, 妻财 for wealth, and so on) and is left to you.

- `chart.useful_god`: the relative, its phase, and where it is: on the lines (上卦), the day (日辰), the month (月建) or a hidden line (伏神). `candidates` lists every line that has it, each with its origin (`UsefulOrigin`): a line of the cast (本卦), a line that a changing line of another relative changes into (变出), or the hidden line (伏藏). More than one is 两现, as in 两现章's 豫之归妹, where the third 子孙 is the 巳火 that 初爻 changes into. The changed lines of static lines do not exist, so they never count. `chosen` is the line to take, or `None` if the rule cannot tell them apart, and `positions` are the positions of the lines of the cast
- `line.god`: 用神, 元神 (generates the useful god), 忌神 (overcomes it) or 仇神 (overcomes the 元神 and generates the 忌神), after 用神元神忌神仇神章. Hidden lines have it too
- `line.god_state`: for a 元神 or 忌神, with both pillars, the cases of 元神忌神衰旺章 that make it able or unable to act (`able`, `unable`), and the `outcome` (`RuleOutcome`): 有效, 无效, 规则冲突 (cases on both sides; the book gives no order) or 依据不足 (no case). The engine has no general priority or scoring. A conflict is settled only where the book's own text or example does it (`resolution`, `RuleResolution`): a 元神 and a 忌神 that both move generate in turn (元忌同动，接续相生, after 大过之鼎), so the 元神 is 有效 and the 忌神 无效. A 元神 with no case of 能生 is 无效 (`NOT_STRONG`, "元神虽生用神，须要旺相，方能生得用神"). `is_able` is `True`, `False` or `None` (不确定)
- `hidden.flying_relation`: 飞生伏, 飞克伏, 伏生飞 (泄气), 伏克飞 or 比和 (飞伏神章), in every chart
- `hidden.emergence`, `hidden.obstruction`, `hidden.outcome` and `hidden.can_emerge`: with both pillars, the six cases of 伏神有用 and the five of 伏神终不得出, and what they come to, in the same four outcomes. A case of 终不得出 does not outweigh a case of 有用 by itself: in the chapter's example 酉月丙辰日得地风升, the hidden 午火 is 休囚无气 but its flying line 丑 is void, and it comes out on a 午 day (空下伏神，易于引拔, `RuleResolution.VOID_FLYING`)
- `line.change_day_clash`: whether the day clashes the changed line of a changing line (变爻逢日冲). This is the plain fact. 化散 is a judgment (`GodCondition.CHANGES_INTO_SCATTER`): 动散章 says "旺相者，冲之不散；有气者，冲之不散", so by default only a changed line without strength is scattered. 化破 is a changed line clashed by the month

休囚无气 (in 衰而又绝, 伏神 and 化散) is not defined in the book, so `SixLinesDivinationEngine.has_qi` is an engineering approximation: a line has strength (有气) if it is 旺相, the month keeps some of its phase (月令余气: 木 in 辰, 火 in 未, 金 in 戌, 水 in 丑), the day has or generates its phase, the day or the month combines it, it is at 长生 or 帝旺 on the day, a supporter that itself has strength has or generates its phase (有效生扶), or it changes into a line that generates it (回头生).

`render()` shows `god` after 世 or 应. 应期 and the day a void line comes out (出空) are not implemented: the book gives them by kind of matter and by example, not as a rule that can be computed. 卦身 is not implemented.

`interpret()` 传入 `useful_god`（六亲，或 `icp.HexagramRole.SUBJECT` 世、`OBJECT` 应）即取用神。何事取何爻见《增删卜易》用神章，由调用者决定。`chart.useful_god` 给出用神的五行与所在：上卦、日辰、月建或伏神；`positions` 多于一个即两现，`chosen` 为所取之爻，无法区分时为 `None`。`candidates` 列出所有用神，并注明来源（`UsefulOrigin`）：本卦、动爻变出（动爻本身不是用神而化出用神，如两现章豫之归妹，初爻未土化出之巳火即三现之一）、伏藏；静爻无变爻，不计变卦之爻。每爻（含伏神）有 `god`：用神、元神、忌神、仇神。两柱俱全时，元神、忌神有 `god_state`，列出元神忌神衰旺章中能生能克、不能生不能克的情形，以及结论 `outcome`：有效、无效、规则冲突（两类情形并存，原书未分先后）、依据不足（无一情形）。引擎不设通用的优先级或打分，只在原文或卦例有据时裁决冲突（`resolution`）：元神忌神同动则接续相生（大过之鼎），元神有效、忌神无效。元神无一能生之情形者，依"元神虽生用神，须要旺相，方能生得用神"判为无效。伏神有 `flying_relation`（飞来生伏、飞来克伏、伏去生飞等），两柱俱全时另有 `emergence`（伏神有用者六）、`obstruction`（伏神终不得出者五）及同样四种结论；终不得出不一票否决，如飞伏神章酉月丙辰日得地风升，午火休囚无气而丑土飞神旬空，伏神易出，应午日（空下伏神，易于引拔）。动爻另有 `change_day_clash`，即变爻逢日冲这一事实；化散是判断，依动散章"旺相者，冲之不散；有气者，冲之不散"，默认只有无气之变爻逢日冲才算化散；化破为变爻逢月冲。原书未定义"休囚无气"，`has_qi` 为工程近似：旺相、月令余气（辰月木、未月火、戌月金、丑月水）、日辰比扶生扶、日月合扶、长生帝旺于日、有效生扶（生扶者本身有气）、回头生，有其一即为有气。应期、出空日期原书按事类举例而无可计算的通则，未实现；卦身未实现。

```python
chart = icp.SixLinesDivinationEngine().interpret(
    hexagram, day_pillar=pillars.day, month_pillar=pillars.month, useful_god=icp.SixRelative.WEALTH
)
print(chart.useful_god.source, chart.useful_god.candidates, chart.useful_god.chosen)
for line in chart.lines:
    print(line.branch.label, line.god, line.god_state and line.god_state.outcome, line.hidden and line.hidden.outcome)
```

### Schools (流派)

Schools differ on some cases. The defaults follow 增删卜易, and `SixLinesRules` changes them:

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

- `strong`: the strengths that count as strong for 暗动, 冲散 and hidden void lines (旺相为强的范围)
- `month_break_is_weak`: only matters for earth lines, since 辰戌 and 丑未 clash but have the same phase. With `False`, a 辰 line in a 戌 month is strong by phase, so a 戌 day moves it (只影响土爻：辰戌、丑未相冲而五行相同)
- `void_day_clash`: `FILLED` gives 冲实. `BY_STRENGTH` treats a void line like any other static line (暗动 or 日破), and `IGNORED` gives it no `day_clash`. The day can clash a void branch only on days with stem 戊 or 己 (`BY_STRENGTH` 旬空之爻照常论暗动日破，`IGNORED` 不论日冲；只有戊、己日的日支会冲到空亡之支)
- `scatter`: `WEAK` scatters a weak changing line, decided as for 日破, and a changed line only without strength (化散, see `has_qi`). 增删卜易 says even these are rarely scattered (休囚者，间有冲散，亦千百中之一二耳), so `NEVER` follows it strictly. `EXCEPT_MONTH_BRANCH` scatters every changing line unless its branch is the month branch, after 《易冒》: "动爻遇日辰相冲，苟非月建，则谓之散。" (`WEAK` 休囚者散；`NEVER` 不散；`EXCEPT_MONTH_BRANCH` 依《易冒》，非月建者皆散)
- `earth_growth`: `WITH_WATER` gives 土 the stages of 水 (长生在申), after 生旺墓绝章: "故知土长生于申". `WITH_FIRE` gives it those of 火 (长生在寅) (水土同宫或火土同宫)
- `growth_stages`: the stages of growth that are reported; the others are `None` (报哪些长生阶段)
- `trigram_reversal`: `BRANCH_CLASH` reverses a trigram (反吟) when its three branches clash those of the trigram it changes into, which fits every example of 《增删卜易》反伏章 (升变观, 观变坤, 巽变观, 比之井, 临之中孚). `DIRECTION` reverses it when the two trigrams are opposite in the later heaven order (乾巽, 坎离, 艮坤, 震兑), after 《卜筮正宗》. 伏吟 is the same either way: the trigram changes into one with the same branches, which only 乾 and 震 do (`BRANCH_CLASH` 爻支相冲为反吟；`DIRECTION` 依《卜筮正宗》以后天方位相冲为反吟)
- `useful_choice`: of a useful god on more than one line (两现), `CLASSICAL` takes the strong, then the changing, then the unbroken, the not void and the unhurt line, after the old method that 两现章 quotes: "舍其休囚而用旺相，舍其静爻而用动爻，舍其月破而用不破，舍其旬空而用不空，舍其被伤而用不伤". `VOID_OR_BROKEN` first takes a void line, then a line broken by the month, which is 野鹤's own experience in the same chapter ("常舍其不空而用旬空，舍其不破而用月破"); all three examples of the chapter take that line to tell when. A line is hurt by the day, the month, another changing line, or its own changed line (回头克). A changed line (变出) is static, and only the day and the month hurt it (`CLASSICAL` 古法；`VOID_OR_BROKEN` 野鹤取空取破，多用于应期)
- `absent_useful`: when no line has the useful god, `DAY_MONTH_THEN_HIDDEN` takes the day if its branch has the useful god's phase, then the month, then the hidden line, after 飞伏神章: "凡卦，用神不现者，即以日月为用神。倘日月非用神，须于本宫首卦寻之". `HIDDEN` always takes the hidden line (`HIDDEN` 一律取伏神)
- `chaotic_moving_lines`: the fewest changing lines, with both trigrams moving, that make 乱动. The book gives no number. 4 is the fewest with which both trigrams always move; 2 counts every 内外竞发 as 乱动 (乱动的最少动爻数，原书未定)
- `void_strong`: the strengths that make a static void line 假空. 增删卜易 names only 旺, and says a line that merely has some strength is still void (有气不动亦为空). Add 相 to read 旺 as 旺相 (旺不为空；若以旺相论，加入相)

`chart.transformed` is the chart of the transformed hexagram, or `None` if no line changes. Its relatives (六亲) use the palace of the original hexagram, and it has no roles (世应), spirits, hidden lines or day clash. Its lines do have `strength`, `is_month_broken` and, at changing positions, `void_kind`.

`chart.transformed` 是变卦的排盘，没有动爻时为 `None`。变卦的六亲按本卦的卦宫计算，不装世应、六神和伏神，也不论日冲，但有旺相休囚死、月破，以及动爻所化空爻的假空。

### Quotations (引文)

Quotations of 《增删卜易》 follow the online transcription of [劝学网](https://www.quanxue.cn/qt_mingxiang/zengshanpyindex.html), whose base text is the 1941 Shanghai 锦章书局 edition 《考证增删卜易》. Online copies differ from each other in places and may differ from print; some docstrings give the reading of another online copy where it differs. Quotations of 《卜筮正宗》 were checked against an online transcription of its 反吟卦定例. Quotations of 《易冒》 and of 增删黄金策千金赋 are not checked against a source text.

《增删卜易》引文依[劝学网](https://www.quanxue.cn/qt_mingxiang/zengshanpyindex.html)录本，其底本为民国三十年上海锦章书局《考证增删卜易》。各网上录本互有出入，也可能与印本不同；部分 docstring 注明了另一录本的不同读法。《卜筮正宗》引文核对过其反吟卦定例的网上录本。《易冒》与增删黄金策千金赋的引文未核对原文。

## Export (导出)

Both results have `to_dict()`. See [Export to JSON](export.md).

两种结果都可以用 `to_dict()` 导出，见[导出为 JSON](export.md)。
