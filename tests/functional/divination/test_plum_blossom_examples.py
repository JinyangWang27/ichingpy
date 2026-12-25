"""The worked examples (占例) of 《梅花易数》卷一, cast from the book's own numbers.

The passages are quoted from the Wikisource transcription of the book, converted to simplified characters, the same
text as `data/plum_blossom_images_zh.json`. Where the book reads the chart, the test checks the facts it rests on:
the hexagrams, body and use, the relations to the body, the strength by season, the parties and support, and the
images (类象) it names. The book's judgments of good or bad fortune are not tested, since the library makes none.
The facts of its timing (应期) are tested in `test_plum_blossom_omens_timing.py`.

The examples cast from what is seen or heard (后天) take the thing as the upper trigram, the direction as the lower
trigram, and the moving line from the sum of both numbers and the hour: "以物为上卦，方位为下卦，合物卦之数与方卦之数
加时数以取动爻" (物卦起例). That is `PlumBlossomCaster.from_thing()`. 邻夜扣门借物占 counts sounds (先天), which is
`PlumBlossomCaster.from_numbers()` with `PlumBlossomRules.numbers_add_hour`.
"""

from dataclasses import dataclass

import pytest

from ichingpy import (
    BodyUseRelation,
    EarthlyBranch,
    ImageCategory,
    PartyBalance,
    PhaseRelation,
    PlumBlossomCaster,
    PlumBlossomChart,
    PlumBlossomDivinationEngine,
    PlumBlossomRules,
    SeasonalStrength,
    SeasonalVigor,
    SupportSide,
    TrigramImage,
    TrigramRole,
)
from ichingpy.divination.plum_blossom_chart import hexagram_name

ADD_HOUR = PlumBlossomRules(numbers_add_hour=True)
# 先天 numbers of the trigrams
QIAN, DUI, LI, ZHEN, XUN, KAN, GEN, KUN = range(1, 9)
BODY, USE = TrigramRole.BODY, TrigramRole.USE
BODY_NUCLEAR, USE_NUCLEAR, TRANSFORMED_USE = (
    TrigramRole.BODY_NUCLEAR,
    TrigramRole.USE_NUCLEAR,
    TrigramRole.TRANSFORMED_USE,
)


def plum_viewing() -> PlumBlossomChart:
    # 观梅占: "辰年十二月十七日申时".
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    return PlumBlossomDivinationEngine().interpret(cast)


def peony() -> PlumBlossomChart:
    # 牡丹占: "巳年三月十六日卯时".
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Si, 3, 16, EarthlyBranch.Mao)
    return PlumBlossomDivinationEngine().interpret(cast)


def numbers(upper: int, lower: int, hour: EarthlyBranch | None = None) -> PlumBlossomChart:
    if hour is None:
        cast = PlumBlossomCaster().from_numbers(upper, lower)
    else:
        cast = PlumBlossomCaster(ADD_HOUR).from_numbers(upper, lower, hour=hour)
    return PlumBlossomDivinationEngine().interpret(cast)


def seen(thing: int, direction: int, hour: EarthlyBranch) -> PlumBlossomChart:
    # 后天端法: the thing above, the direction below, the hour added to the moving line.
    return PlumBlossomDivinationEngine().interpret(PlumBlossomCaster().from_thing(thing, direction, hour))


def knock() -> PlumBlossomChart:
    # 邻夜扣门借物占: "以一声属乾为上卦，以五声属巽为下卦，又以一乾五巽共六数，加酉时数共得十六数".
    return numbers(QIAN, XUN, EarthlyBranch.You)


def today() -> PlumBlossomChart:
    # 今日动静如何: "今日动" counts 八 (坤) and "静如何" 五 (巽); "又以八五总为十三数".
    return numbers(KUN, XUN)


def west_grove() -> PlumBlossomChart:
    # 西林寺牌额占: "以西字七画为艮，作上卦；以林八画为坤，作下卦。以上七画下八画总十五画".
    return numbers(7, 8)


def west_grove_amended() -> PlumBlossomChart:
    # 西林寺牌额占: "若添「林」字两勾，则十画，除八得二为兑卦，合上艮，是为山泽损。第五爻变".
    return numbers(7, 10)


def old_man() -> PlumBlossomChart:
    # 老人有忧色占: "己丑日卯时", "以老人属乾为上卦，巽方为下卦", "又以乾一巽五之数，加卯时四数".
    return seen(QIAN, XUN, EarthlyBranch.Mao)


def youth() -> PlumBlossomChart:
    # 少年有喜色占: "壬申日午时", "以少年属艮为上卦，离为下卦", "以艮七离三加午时七".
    return seen(GEN, LI, EarthlyBranch.Wu)


def ox() -> PlumBlossomChart:
    # 牛哀鸣占: "癸卯日午时", "牛属坤，为上卦，坎方为下卦。坎六坤八，加午时七".
    return seen(KUN, KAN, EarthlyBranch.Wu)


def rooster() -> PlumBlossomChart:
    # 鸡悲鸣占: "甲申日卯时", "鸡属巽，为上卦，乾方为下卦", "以巽五乾一共六数，加卯时四数".
    return seen(XUN, QIAN, EarthlyBranch.Mao)


def branch() -> PlumBlossomChart:
    # 枯枝坠地占: "戊子日辰时", "槁木为离，作上卦，兑方为下卦", "以兑二离三，加辰时五数".
    return seen(LI, DUI, EarthlyBranch.Chen)


@dataclass(frozen=True)
class Example:
    name: str
    chart: PlumBlossomChart
    moving_line: int
    hexagrams: tuple[str, str, str]
    """The original, nuclear and transformed hexagrams."""
    trigrams: tuple[str, str, str, str, str]
    """The body, the use, the body nuclear, the use nuclear and the transformed use."""
    relations: tuple[str, str, str, str]
    """How the use, the body nuclear, the use nuclear and the transformed use relate to the body."""


EXAMPLES = [
    # "余一为动爻，是为泽火革。初爻变咸，互见乾巽"
    Example(
        "观梅占",
        plum_viewing(),
        1,
        ("革", "姤", "咸"),
        ("兑", "离", "乾", "巽", "艮"),
        ("克体", "比和", "体克", "生体"),
    ),
    # "得天风姤", "得五爻动，变鼎卦，互见重乾"
    Example("牡丹占", peony(), 5, ("姤", "乾", "鼎"), ("巽", "乾", "乾", "乾", "离"), ("克体", "克体", "克体", "体生")),
    # "二六一十二，得天风姤。第四爻变巽卦，互见重乾"
    Example(
        "邻夜扣门借物占",
        knock(),
        4,
        ("姤", "乾", "巽"),
        ("巽", "乾", "乾", "乾", "巽"),
        ("克体", "克体", "克体", "比和"),
    ),
    # "余得一数，为地风升。初爻动，变泰卦，互见震、兑"
    Example(
        "今日动静如何",
        today(),
        1,
        ("升", "归妹", "泰"),
        ("坤", "巽", "震", "兑", "乾"),
        ("克体", "克体", "体生", "体生"),
    ),
    # "余数得三，是山地剥卦。第三爻动，变艮，互见重坤"
    Example(
        "西林寺牌额占",
        west_grove(),
        3,
        ("剥", "坤", "艮"),
        ("艮", "坤", "坤", "坤", "艮"),
        ("比和", "比和", "比和", "比和"),
    ),
    # "是为山泽损。第五爻变，动为中孚卦，互卦见坤、震"
    Example(
        "西林寺牌额占 (添勾)",
        west_grove_amended(),
        5,
        ("损", "复", "中孚"),
        ("兑", "艮", "震", "坤", "巽"),
        ("生体", "体克", "生体", "体克"),
    ),
    # "是为天风姤之九四", "互卦又见重乾"
    Example(
        "老人有忧色占",
        old_man(),
        4,
        ("姤", "乾", "巽"),
        ("巽", "乾", "乾", "乾", "巽"),
        ("克体", "克体", "克体", "比和"),
    ),
    # "得山火贲", "余五为动爻", "卦则贲之家人，互见震、坎"
    Example(
        "少年有喜色占",
        youth(),
        5,
        ("贲", "解", "家人"),
        ("离", "艮", "坎", "震", "巽"),
        ("体生", "克体", "生体", "生体"),
    ),
    # "三爻动得地水师之三爻", "卦则师变升，互坤、震"
    Example("牛哀鸣占", ox(), 3, ("师", "复", "升"), ("坤", "坎", "坤", "震", "巽"), ("体克", "比和", "克体", "克体")),
    # "得风天小畜", "是为小畜之六四", "卦则小畜之乾，互见离、兑"
    Example(
        "鸡悲鸣占", rooster(), 4, ("小畜", "睽", "乾"), ("乾", "巽", "兑", "离", "乾"), ("体克", "比和", "克体", "比和")
    ),
    # "得火泽睽", "卦火泽睽变损，互见坎、离", "是睽之九四"
    Example(
        "枯枝坠地占",
        branch(),
        4,
        ("睽", "既济", "损"),
        ("兑", "离", "离", "坎", "艮"),
        ("克体", "克体", "体生", "生体"),
    ),
]


def names(chart: PlumBlossomChart) -> tuple[str, str, str, str, str]:
    return (
        chart.body.name,
        chart.use.name,
        chart.body_nuclear.name,
        chart.use_nuclear.name,
        chart.transformed_use.name,
    )


def relations(chart: PlumBlossomChart) -> tuple[str, str, str, str]:
    return (
        chart.use_relation.label,
        chart.body_nuclear_relation.label,
        chart.use_nuclear_relation.label,
        chart.transformed_use_relation.label,
    )


def image(chart: PlumBlossomChart, role: TrigramRole) -> TrigramImage:
    return chart.images[role]


@pytest.mark.parametrize("example", EXAMPLES, ids=[example.name for example in EXAMPLES])
def test_example_chart(example: Example) -> None:
    chart = example.chart
    assert chart.moving_line == example.moving_line
    assert tuple(hexagram_name(h) for h in (chart.original, chart.nuclear, chart.transformed)) == example.hexagrams
    assert names(chart) == example.trigrams
    assert relations(chart) == example.relations
    assert [image.trigram for image in chart.images.values()] == list(example.trigrams)


def test_plum_viewing() -> None:
    """观梅占: "右兑金为体，离火克之。互中巽木，复三起离火，则克体之卦气盛。兑为少女，因知女子之被伤，而互中巽木，
    又逢乾金兑金克之，则巽木被伤，而巽为股，故有伤股之应。幸变为艮土，兑金得生".

    Other online copies, quoted in `PlumBlossomSupport`, read "复生离火" for "复三起离火". The use nuclear 巽木
    generates the use 离火 (生用): that is the 盛 of "克体之卦气盛", not a strength by season, since in 十二月 (丑, an
    earth month) 离 is 休 and 巽 is 囚. The metal of 乾 and 兑 overcomes 巽, and the transformed use 艮土 generates the
    body (生体). By season, only 艮 is flourishing (盛).
    """
    chart = plum_viewing()
    assert chart.use_relation is BodyUseRelation.OVERCOMES
    assert [m.side for m in chart.support.members] == [SupportSide.NEITHER, SupportSide.USE, SupportSide.BODY]
    assert chart.support.use_support == (USE_NUCLEAR,)
    assert chart.support.body_support == (TRANSFORMED_USE,)
    assert chart.body.phase.relation_to(chart.use_nuclear.phase) is PhaseRelation.OVERCOMES
    assert chart.body_nuclear.phase.relation_to(chart.use_nuclear.phase) is PhaseRelation.OVERCOMES
    assert chart.parties.body_party == (BODY_NUCLEAR,)
    assert chart.parties.balance is PartyBalance.BODY
    assert chart.seasonal_qi is not None
    assert [(q.trigram, q.strength, q.vigor) for q in chart.seasonal_qi] == [
        ("兑", SeasonalStrength.STRONG, SeasonalVigor.NEITHER),
        ("离", SeasonalStrength.RESTING, SeasonalVigor.NEITHER),
        ("乾", SeasonalStrength.STRONG, SeasonalVigor.NEITHER),
        ("巽", SeasonalStrength.IMPRISONED, SeasonalVigor.NEITHER),
        ("艮", SeasonalStrength.PROSPEROUS, SeasonalVigor.FLOURISHING),
    ]
    # "兑为少女", "巽为股"
    assert "少女" in image(chart, BODY).get(ImageCategory.PERSON)
    assert "少女" in image(chart, BODY).cast_things
    assert "股" in image(chart, USE_NUCLEAR).get(ImageCategory.BODY)
    assert "股" in image(chart, USE_NUCLEAR).cast_things


def test_peony() -> None:
    """牡丹占: "巽木为体，乾金克之，互卦又见重乾，克体之卦多矣，卦中无生意，固知牡丹必为践毁。所谓马者，乾为马也。
    午时者，离明之象".

    The use and both nuclear trigrams are 乾, so three trigrams overcome the body, they are all in the use's party, and
    nothing generates the body. 三月 is 辰, an earth month. The book reads 午 from the transformed use 离, whose
    时序 includes 午; the library computes no timing.
    """
    chart = peony()
    assert [r.label for r in (chart.use_relation, chart.body_nuclear_relation, chart.use_nuclear_relation)] == [
        "克体"
    ] * 3
    assert chart.parties.use_party == (BODY_NUCLEAR, USE_NUCLEAR)
    assert chart.parties.balance is PartyBalance.USE
    assert chart.support.body_support == ()
    assert chart.support.use_support == ()
    assert chart.month is EarthlyBranch.Chen
    assert chart.seasonal_qi is not None
    assert [(q.trigram, q.strength) for q in chart.seasonal_qi] == [
        ("巽", SeasonalStrength.IMPRISONED),
        ("乾", SeasonalStrength.STRONG),
        ("乾", SeasonalStrength.STRONG),
        ("乾", SeasonalStrength.STRONG),
        ("离", SeasonalStrength.RESTING),
    ]
    assert all(q.vigor is SeasonalVigor.NEITHER for q in chart.seasonal_qi)
    assert "马" in image(chart, USE).get(ImageCategory.ANIMAL)
    assert any("午" in item for item in image(chart, TRANSFORMED_USE).get(ImageCategory.TIME))


def test_knock_at_night() -> None:
    """邻夜扣门借物占: "卦中三乾金，二巽木，为金木之物也，又以乾金短，而巽木长，是借斧也".

    The five trigrams are three 乾 and two 巽. The book reads 长 from 巽, which lists 长物.
    """
    chart = knock()
    trigrams = names(chart)
    assert (trigrams.count("乾"), trigrams.count("巽")) == (3, 2)
    assert "长物" in image(chart, BODY).get(ImageCategory.OBJECT)
    assert "长物" in image(chart, BODY).things


def test_today() -> None:
    """今日动静如何: "卦中兑为口，坤为腹，为口腹之事", "客不多者，坤土独立，无同类之卦气也。酒不醉，卦中无坎。
    味止黍鸡者，坤为黍稷耳。盖卦无相生之义". 卷二 卦断遗论: "得地风升，初爻动，用克体卦，俱无饮食矣".

    The body 坤 has no party, no 坎 is among the trigrams, and nothing generates the body.
    """
    chart = today()
    assert chart.use_relation is BodyUseRelation.OVERCOMES
    assert chart.parties.body_party == ()
    assert "坎" not in names(chart)
    assert chart.support.body_support == ()
    assert "口" in image(chart, USE_NUCLEAR).get(ImageCategory.CONDUCT)
    assert "腹" in image(chart, BODY).get(ImageCategory.BODY)
    assert "黍稷" in image(chart, BODY).cast_things


def test_west_grove_temple() -> None:
    """西林寺牌额占: "寺者，纯阳之所居，今卦得重阴之爻". 卷二 卦断遗论: "如起例中西林寺额得山地剥，体用互变，
    俱比和，则为吉，而乃不吉，何也？……此理甚明，不必拘体用也".

    Every trigram is earth, so every relation is 比和 and every trigram is in both parties. The book reads the
    chart by its pure yin lines instead, which the library does not do.
    """
    chart = west_grove()
    assert all(label == "比和" for label in relations(chart))
    assert chart.parties.body_party == chart.parties.use_party == (BODY_NUCLEAR, USE_NUCLEAR, TRANSFORMED_USE)
    assert chart.parties.balance is PartyBalance.EVEN
    assert chart.support.body_support == ()


def test_west_grove_temple_amended() -> None:
    """西林寺牌额占: "若添「林」字两勾，则十画，除八得二为兑卦，合上艮，是为山泽损。第五爻变，动为中孚卦，互卦见坤、
    震，损者益之，用互俱生体，为吉卦".

    The use 艮土 and the use nuclear 坤土 both generate the body 兑金. 坤 also has the use's phase, so it is in the
    use's party: a trigram can be both a party member and support, and the book reads its support.
    """
    chart = west_grove_amended()
    assert chart.use_relation is BodyUseRelation.GENERATES
    assert chart.support.body_support == (USE_NUCLEAR,)
    assert chart.support.use_support == ()
    assert chart.parties.use_party == (USE_NUCLEAR,)
    assert chart.parties.balance is PartyBalance.USE


def test_old_man_with_worry() -> None:
    """老人有忧色占: "以卦论之，巽木为体，乾金克之，互卦又见重乾，俱是克体，并无生气".

    The transformed use 巽 has the body's phase and joins the body's party, but nothing generates the body. The book
    takes the upper trigram from the old man: "以老人属乾", and 巽方 gives the lower trigram.
    """
    chart = old_man()
    assert chart.parties.use_party == (BODY_NUCLEAR, USE_NUCLEAR)
    assert chart.parties.body_party == (TRANSFORMED_USE,)
    assert chart.support.body_support == ()
    assert "老人" in image(chart, USE).get(ImageCategory.PERSON)
    assert "老人" in image(chart, USE).cast_things
    assert image(chart, BODY).get(ImageCategory.DIRECTION) == ("东南",)


def test_youth_with_joy() -> None:
    """少年有喜色占: "卦则贲之家人，互见震、坎，离为体，互变俱生之". 卷二 卦断遗论: "又有用不生体，互变生之而吉者，
    若少年有喜色，占得山火贲是也".

    The use 艮土 does not generate the body 离火, which generates it (体生). The use nuclear 震木 and the transformed
    use 巽木 generate the body, while the body nuclear 坎水 overcomes it. Neither party has a member: the book reads
    support here, not parties. The book takes 艮 from the youth ("以少年属艮"); 艮 lists 少男.
    """
    chart = youth()
    assert chart.use_relation is BodyUseRelation.GENERATED_BY
    assert chart.support.body_support == (USE_NUCLEAR, TRANSFORMED_USE)
    assert chart.body_nuclear_relation is BodyUseRelation.OVERCOMES
    assert chart.parties.balance is PartyBalance.NONE
    assert "少男" in image(chart, USE).get(ImageCategory.PERSON)
    assert "少男" in image(chart, USE).cast_things
    assert image(chart, BODY).get(ImageCategory.DIRECTION) == ("南",)


def test_ox_lowing() -> None:
    """牛哀鸣占: "卦则师变升，互坤、震，乃坤为体，互变俱克之，并无生气". 卷二 卦断遗论: "又有用不生体，互变俱克之而
    凶者，如牛哀鸣占得地水师是也", "互变俱克，愈见其凶。虽用爻不克，不能掩其凶也".

    The use 坎水 does not overcome the body 坤土, which overcomes it (体克). The use nuclear 震木 and the transformed
    use 巽木 overcome the body, and nothing generates it. The body nuclear 坤 is in the body's party.
    """
    chart = ox()
    assert chart.use_relation is BodyUseRelation.OVERCOME_BY
    assert chart.use_nuclear_relation is chart.transformed_use_relation is BodyUseRelation.OVERCOMES
    assert chart.parties.body_party == (BODY_NUCLEAR,)
    assert chart.support.body_support == ()
    assert chart.support.use_support == ()
    assert "牛" in image(chart, BODY).get(ImageCategory.ANIMAL)
    assert "牛" in image(chart, BODY).cast_things
    assert image(chart, USE).get(ImageCategory.DIRECTION) == ("北方",)


def test_rooster_crying() -> None:
    """鸡悲鸣占: "卦则小畜之乾，互见离、兑。乾金为体，离火克之。卦中巽木离火，有烹饪之象".

    The use nuclear 离火 overcomes the body 乾金, and the body nuclear 兑金 and the transformed use 乾 are in the
    body's party.
    """
    chart = rooster()
    assert chart.use_nuclear_relation is BodyUseRelation.OVERCOMES
    assert chart.parties.body_party == (BODY_NUCLEAR, TRANSFORMED_USE)
    assert {"巽", "离"} <= set(names(chart))
    assert "鸡" in image(chart, USE).get(ImageCategory.ANIMAL)
    assert "鸡" in image(chart, USE).cast_things
    assert image(chart, BODY).get(ImageCategory.DIRECTION) == ("西北",)


def test_branch_falling() -> None:
    """枯枝坠地占: "卦火泽睽变损，互见坎、离，兑金为体，离火克之".

    The use 离火 and the body nuclear 离火 overcome the body 兑金. The book takes 离 from the dry wood ("槁木为离").
    """
    chart = branch()
    assert chart.use_relation is chart.body_nuclear_relation is BodyUseRelation.OVERCOMES
    assert "槁木" in image(chart, USE).cast_things
    assert "槁木" in image(chart, USE).things
    assert image(chart, BODY).get(ImageCategory.DIRECTION) == ("西方",)
