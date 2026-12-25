"""Outside omens (外应) and the timing of the outcome (应期) in Plum Blossom (梅花易数).

The passages are quoted from the Wikisource transcription of 《梅花易数》, converted to simplified characters. The tests
check the facts the book reads the timing from (the cast total, the whole chart total, the qi of each trigram and its
stage) and how each omen relates to the body, not the book's judgments.
"""

import json
from fractions import Fraction
from itertools import product

import pytest

from ichingpy import (
    BodyUseRelation,
    CastMethod,
    EarthlyBranch,
    FivePhase,
    HeavenlyStem,
    Hexagram,
    OmenBearing,
    OmenForce,
    OmenKind,
    PlumBlossomCast,
    PlumBlossomCaster,
    PlumBlossomChart,
    PlumBlossomDivinationEngine,
    PlumBlossomOmen,
    PlumBlossomRules,
    Posture,
    PureNuclear,
    ThreeNumberLine,
    TimingBranches,
    TimingStage,
    Trigram,
    TrigramRole,
)
from ichingpy.divination.plum_blossom_chart import hexagram_name
from ichingpy.enum.palace import Palace

B = EarthlyBranch
ADD_HOUR = PlumBlossomRules(numbers_add_hour=True)
THIRD = PlumBlossomRules(three_number_line=ThreeNumberLine.THIRD)
BY_TRIGRAM = PlumBlossomRules(timing_branches=TimingBranches.BY_TRIGRAM)
QIAN, DUI, LI, ZHEN, XUN, KAN, GEN, KUN = range(1, 9)
ROLES = list(TrigramRole)


def hexagram_of(upper: int, lower: int, moving: int) -> Hexagram:
    # With the third number alone, the numbers give the trigrams and the moving line directly.
    return PlumBlossomCaster(THIRD).from_numbers(upper, lower, moving).hexagram


def chart_of(upper: int, lower: int, moving: int, rules: PlumBlossomRules | None = None) -> PlumBlossomChart:
    """A chart made from a hexagram, so it has no cast and no cast total."""
    return PlumBlossomDivinationEngine(rules).interpret(hexagram_of(upper, lower, moving))


def seen(
    thing: int,
    direction: int,
    hour: EarthlyBranch,
    posture: Posture | None = None,
) -> PlumBlossomChart:
    """A cast from what is seen (后天): the thing above, the direction below and the hour added to the moving line."""
    cast = PlumBlossomCaster().from_thing(thing, direction, hour)
    return PlumBlossomDivinationEngine().interpret(cast, posture=posture)


def qi_of(chart: PlumBlossomChart, role: TrigramRole) -> tuple[str, BodyUseRelation | None, tuple[EarthlyBranch, ...]]:
    item = next(q for q in chart.timing.qi if q.role is role)
    return item.trigram, item.relation, item.branches


# 端法: "又凡占卜，克应之期看自己之动静，以决事之迟速，故行则应速，以逐成卦之数，中分而取其半也。坐则事应迟，当倍其
# 成卦之数而定之也。立则半迟半速，止以成卦之数定之可也".


def test_old_man() -> None:
    """老人有忧色占: "以乾一巽五之数，加卯时四数，总十数", "且时在途行，其应速。逐以成卦之数中分而取其半",
    "汝于五日内谨慎出入，恐有重祸"."""
    chart = seen(QIAN, XUN, B.Mao, Posture.WALKING)
    assert chart.timing.cast_total == 10
    assert chart.timing.cast_count == 5
    assert chart.timing.posture is Posture.WALKING


@pytest.mark.parametrize(
    "name, thing, direction, hour, total",
    [
        # 少年有喜色占: "以艮七离三加午时七，总十七数", "子于十七日内必有聘币之喜"
        ("少年有喜色占", GEN, LI, B.Wu, 17),
        # 牛哀鸣占: "坎六坤八，加午时七，共二十一数", "此牛二十一日内必遭屠杀。后二十日，人果买此牛"
        ("牛哀鸣占", KUN, KAN, B.Wu, 21),
        # 鸡悲鸣占: "以巽五乾一共六数，加卯时四数，总十数", "此鸡十日当烹"
        ("鸡悲鸣占", XUN, QIAN, B.Mao, 10),
        # 枯枝坠地占: "以兑二离三，加辰时五数，总十数", "此树十日当伐"
        ("枯枝坠地占", LI, DUI, B.Chen, 10),
    ],
)
def test_book_counts_are_the_cast_total(name: str, thing: int, direction: int, hour: EarthlyBranch, total: int) -> None:
    """The book gives no posture in these examples, and its count is the cast total, as for standing (立)."""
    chart = seen(thing, direction, hour, Posture.STANDING)
    assert chart.timing.cast_total == total
    assert chart.timing.cast_count == total


def test_withered_branch_walking() -> None:
    """枯枝坠地占 was cast while walking ("偶行至中途"), but the book counts ten days, the whole total. The rule of 端法
    would give half: the library applies the rule and the difference stays visible."""
    chart = seen(LI, DUI, B.Chen, Posture.WALKING)
    assert chart.timing.cast_total == 10
    assert chart.timing.cast_count == 5


def test_time_cast_totals() -> None:
    # 观梅占: "又上下总四十三数，以六除"; 牡丹占: "又以总计二十九数，以六除之".
    caster = PlumBlossomCaster()
    assert caster.from_lunar(B.Chen, 12, 17, B.Shen).total == 43
    assert caster.from_lunar(B.Si, 3, 16, B.Mao).total == 29


def test_from_thing() -> None:
    """物卦起例: "以物为上卦，方位为下卦，合物卦之数与方卦之数加时数以取动爻"."""
    cast = PlumBlossomCaster().from_thing("乾", "巽", B.Mao)
    assert (cast.method, cast.numbers, cast.upper, cast.lower, cast.moving_line) == (
        CastMethod.THING_DIRECTION,
        (QIAN, XUN),
        QIAN,
        XUN,
        4,
    )
    assert cast.added_hour is B.Mao and cast.is_posterior and cast.total == 10
    assert cast.to_dict()["is_posterior"] is True
    assert PlumBlossomCaster().from_thing(QIAN, XUN, B.Mao) == cast
    for thing, direction in product(range(1, 9), range(1, 9)):
        for hour in B:
            same = PlumBlossomCaster(ADD_HOUR).from_numbers(thing, direction, hour=hour)
            posterior = PlumBlossomCaster().from_thing(thing, direction, hour)
            assert same.hexagram.to_dict() == posterior.hexagram.to_dict()
            assert same.total == posterior.total
    assert PlumBlossomCaster().from_thing(Trigram.from_pre_trigram_number(QIAN), "巽", B.Mao) == cast
    for bad in (0, 9, True, "天"):
        with pytest.raises(ValueError):
            PlumBlossomCaster().from_thing(bad, 1, B.Zi)
    with pytest.raises(ValueError):
        PlumBlossomCaster().from_thing(1, 1.5, B.Zi)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="EarthlyBranch"):
        PlumBlossomCaster().from_thing(1, 1, 4)  # type: ignore[arg-type]


def test_thing_direction_cast_is_checked() -> None:
    with pytest.raises(ValueError, match="adds the hour"):
        PlumBlossomCast(method=CastMethod.THING_DIRECTION, numbers=(1, 5), upper=1, lower=5, moving_line=6)
    with pytest.raises(ValueError, match="do not match"):
        PlumBlossomCast(
            method=CastMethod.THING_DIRECTION, numbers=(1, 5), upper=1, lower=5, moving_line=3, added_hour=B.Mao
        )
    with pytest.raises(ValueError, match="do not match"):
        PlumBlossomCast(
            method=CastMethod.THING_DIRECTION, numbers=(9, 5), upper=1, lower=5, moving_line=4, added_hour=B.Mao
        )


def test_cast_total_of_numbers() -> None:
    assert PlumBlossomCaster().from_numbers(7, 8).total == 15
    assert PlumBlossomCaster(THIRD).from_numbers(4, 5, 6).total == 15
    assert PlumBlossomCaster(ADD_HOUR).from_numbers(1, 5, hour=B.Mao).total == 10
    assert PlumBlossomCaster(ADD_HOUR).from_numbers(1, 5, hour=B.Mao).to_dict()["total"] == 10


@pytest.mark.parametrize(
    "posture, count",
    [
        (Posture.WALKING, Fraction(17, 2)),
        (Posture.STANDING, Fraction(17)),
        (Posture.SITTING, Fraction(34)),
        (Posture.RUNNING, None),
        (Posture.LYING, None),
        (None, None),
    ],
)
def test_posture(posture: Posture | None, count: Fraction | None) -> None:
    chart = seen(GEN, LI, B.Wu, posture)
    assert chart.timing.cast_total == 17
    assert chart.timing.cast_count == count
    assert chart.timing.to_dict()["cast_count"] == (None if count is None else str(count))


def test_posture_only_for_posterior_casts() -> None:
    """先天后天论: "后天则以卦数加时数，总之而分行卧坐立之迟速，以为事应之期", while
    "先天之卦，定事应之期，则取之卦气"."""
    plum = PlumBlossomCaster().from_lunar(B.Chen, 12, 17, B.Shen)
    numbers = PlumBlossomCaster().from_numbers(7, 8)
    # 邻夜扣门借物占 adds the hour but is 先天: "以上并是先得数，以数起卦，所谓先天之数也".
    knock = PlumBlossomCaster(ADD_HOUR).from_numbers(QIAN, XUN, hour=B.You)
    three = PlumBlossomCaster(ADD_HOUR).from_numbers(1, 2, 3, hour=B.Zi)
    for cast, total in ((plum, 43), (numbers, 15), (knock, 16), (three, 7)):
        chart = PlumBlossomDivinationEngine().interpret(cast, posture=Posture.SITTING)
        assert not cast.is_posterior
        assert (chart.timing.cast_total, chart.timing.posterior, chart.timing.cast_count) == (total, False, None)
    assert seen(QIAN, XUN, B.Mao, Posture.SITTING).timing.posterior is True


def test_posture_factors() -> None:
    assert [p.factor for p in Posture] == [Fraction(1, 2), 1, 2, None, None]
    assert [p.label for p in Posture] == ["行", "立", "坐", "走", "卧"]


def test_no_cast_total_from_a_hexagram() -> None:
    chart = PlumBlossomDivinationEngine().interpret(hexagram_of(QIAN, XUN, 4), posture=Posture.WALKING)
    assert chart.timing.cast_total is None
    assert chart.timing.cast_count is None
    assert chart.timing.posture is Posture.WALKING


# 屋宅之占诀 and 起卦加数例: "寅年十二月初一日午时，有数家起造……若寅年三数、十二与一，共十六，加王姓四画，得二十数，去八
# 一十六，得四，震为上卦；又加午时，七数，总二十七数，去三八二十四，得三，离为下卦".


def house_cast_total(surname_strokes: int) -> int:
    """The cast total of 起卦加数例: the year, the month, the day, the strokes of the surname and the hour."""
    return 3 + 12 + 1 + surname_strokes + 7


def house(surname_strokes: int) -> PlumBlossomChart:
    """The house of a family cast from 寅年十二月初一日午时 with the strokes of its surname, as 起卦加数例 does it."""
    lower_total = house_cast_total(surname_strokes)
    upper_total = lower_total - 7
    upper, lower, moving = (upper_total - 1) % 8 + 1, (lower_total - 1) % 8 + 1, (lower_total - 1) % 6 + 1
    return chart_of(upper, lower, moving)


@pytest.mark.parametrize(
    "surname, strokes, hexagrams, nuclear, total, cast_total",
    [
        # "其田姓加以田字六画，得水风井，变升，互见离、兑", "二十九年后，此屋当毁。盖二十九年者，全卦之成数也"
        ("田", 6, ("井", "升"), {"离", "兑"}, 29, 29),
        # "得丰变震，互见兑、巽" (the moving line is the third: "余三为初爻" in the transcription),
        # "二十二年复为火所焚"
        ("王", 4, ("丰", "震"), {"兑", "巽"}, 22, 27),
        # "其韩姓加入二十一画之数，得益变中孚，互见艮、坤", "三十一年之后，遇申酉年，此居当毁"
        ("韩", 21, ("益", "中孚"), {"艮", "坤"}, 31, 44),
    ],
)
def test_house_whole_chart_total(
    surname: str, strokes: int, hexagrams: tuple[str, str], nuclear: set[str], total: int, cast_total: int
) -> None:
    """The cast totals are 29, 27 and 44: only the whole chart total fits all three houses."""
    chart = house(strokes)
    assert house_cast_total(strokes) == cast_total
    assert (hexagram_name(chart.original), hexagram_name(chart.transformed)) == hexagrams
    assert {chart.nuclear.outer.name, chart.nuclear.inner.name} == nuclear
    assert chart.whole_chart_total == total
    assert chart.timing.whole_chart_total == total
    assert chart.timing.cast_total is None


def test_house_tian_qi() -> None:
    """井之升: "巽木为体，用卦坎水生也，虽兑金克木", "然有兑金，酉年月日，亦当有损失之忧。亥子水年月日，当有进益",
    "寅卯年当大快意，比和之气也"."""
    chart = house(6)
    assert qi_of(chart, TrigramRole.BODY) == ("巽", None, (B.Yin, B.Mao))
    assert qi_of(chart, TrigramRole.USE) == ("坎", BodyUseRelation.GENERATES, (B.Hai, B.Zi))
    assert qi_of(chart, TrigramRole.BODY_NUCLEAR) == ("兑", BodyUseRelation.OVERCOMES, (B.Shen, B.You))
    # By the trigram's own direction 兑 is 酉, the book's "酉年月日"; 坎 is 子 only, where the book has 亥子.
    by_trigram = house_with(6, BY_TRIGRAM)
    assert qi_of(by_trigram, TrigramRole.BODY_NUCLEAR)[2] == (B.You,)
    assert qi_of(by_trigram, TrigramRole.USE)[2] == (B.Zi,)


def house_with(surname_strokes: int, rules: PlumBlossomRules) -> PlumBlossomChart:
    chart = house(surname_strokes)
    return PlumBlossomDivinationEngine(rules).interpret(chart.original)


def test_house_wang_qi() -> None:
    """丰之震: "震木为体，离为用卦……用火泄体之气，破耗资财。每遇火年月日，主见此事", "亦逢寅、卯，为体卦得局之时也"."""
    chart = house(4)
    assert qi_of(chart, TrigramRole.BODY) == ("震", None, (B.Yin, B.Mao))
    assert qi_of(chart, TrigramRole.USE) == ("离", BodyUseRelation.GENERATED_BY, (B.Si, B.Wu))


def test_house_han_qi() -> None:
    """益之中孚: "巽体，互见艮、坤，变兑克本。此居必有官讼，见于酉年月日。申酉年连见病患，所喜用卦其震与巽体比和"."""
    chart = house(21)
    assert qi_of(chart, TrigramRole.TRANSFORMED_USE) == ("兑", BodyUseRelation.OVERCOMES, (B.Shen, B.You))
    assert qi_of(chart, TrigramRole.USE) == ("震", BodyUseRelation.SAME, (B.Yin, B.Mao))
    assert chart.timing.with_relation(BodyUseRelation.OVERCOMES)[0].role is TrigramRole.TRANSFORMED_USE


def test_peony_noon() -> None:
    """牡丹占: "此花明日午时，当为马所践毁", "午时者，离明之象". 离 is the transformed use (姤之鼎)."""
    cast = PlumBlossomCaster().from_lunar(B.Si, 3, 16, B.Mao)
    for rules in (PlumBlossomRules(), BY_TRIGRAM):
        chart = PlumBlossomDivinationEngine(rules).interpret(cast)
        trigram, relation, branches = qi_of(chart, TrigramRole.TRANSFORMED_USE)
        assert trigram == "离"
        assert relation is BodyUseRelation.GENERATED_BY
        assert B.Wu in branches
    assert qi_of(PlumBlossomDivinationEngine(BY_TRIGRAM).interpret(cast), TrigramRole.TRANSFORMED_USE)[2] == (B.Wu,)


def test_seeking_office_and_illness() -> None:
    """占卜克应之诀: "如问求名则乾为体，看卦中有坤、艮，则断其辰、戌、丑、未之土月日", and "若问病而乾卦为体，则看卦中有
    离……则其体死于巳午火日"."""
    office = chart_of(KUN, QIAN, 6)  # 泰, the use 坤 above
    assert qi_of(office, TrigramRole.USE) == ("坤", BodyUseRelation.GENERATES, (B.Chen, B.Xu, B.Chou, B.Wei))
    illness = chart_of(LI, QIAN, 6)  # 大有, the use 离 above
    assert qi_of(illness, TrigramRole.USE) == ("离", BodyUseRelation.OVERCOMES, (B.Si, B.Wu))


def test_obstruction_days() -> None:
    """占卦诀: "便看克体卦气阻于几日，若乾克体，阻一日，兑克体，阻二日之类推之"."""
    by_qian = chart_of(QIAN, ZHEN, 6)  # 无妄, the use 乾 above the body 震
    by_dui = chart_of(DUI, ZHEN, 6)  # 随, the use 兑 above the body 震
    assert [(q.trigram, q.number) for q in by_qian.timing.with_relation(BodyUseRelation.OVERCOMES)][0] == ("乾", 1)
    assert [(q.trigram, q.number) for q in by_dui.timing.with_relation(BodyUseRelation.OVERCOMES)][0] == ("兑", 2)


def test_pure_whole_chart_total() -> None:
    """For 乾为天 the nuclear hexagram follows `PlumBlossomRules.pure_nuclear`, and so does the whole chart total."""
    transformed = chart_of(QIAN, QIAN, 3)  # 乾之履, nuclear of 履 is 家人 (巽, 离)
    assert transformed.whole_chart_total == 1 + 1 + 5 + 3 + 1 + 2
    original = chart_of(QIAN, QIAN, 3, PlumBlossomRules(pure_nuclear=PureNuclear.ORIGINAL))
    assert original.whole_chart_total == 1 + 1 + 1 + 1 + 1 + 2


def test_stems() -> None:
    """先天后天论: "如乾、兑则应如庚、辛及申金之日……如震、巽当应于甲、乙及支木之日"."""
    chart = chart_of(QIAN, ZHEN, 6)
    assert [s.label for s in chart.timing.qi[0].stems] == ["甲", "乙"]
    assert [s.label for s in chart.timing.qi[1].stems] == ["庚", "辛"]
    stems = {q.phase: "".join(s.label for s in q.stems) for n in range(1, 9) for q in chart_of(n, n, 1).timing.qi}
    assert stems == {
        FivePhase.WOOD: "甲乙",
        FivePhase.FIRE: "丙丁",
        FivePhase.EARTH: "戊己",
        FivePhase.METAL: "庚辛",
        FivePhase.WATER: "壬癸",
    }


def test_stages() -> None:
    """体用互变之诀: "故曰用为占之即应，互为中间之应，变为事占之终应"."""
    chart = chart_of(DUI, LI, 1)
    stages = [q.stage for q in chart.timing.qi]
    assert stages == [None, TimingStage.IMMEDIATE, TimingStage.MIDDLE, TimingStage.MIDDLE, TimingStage.FINAL]
    assert [q.role for q in chart.timing.qi] == ROLES
    assert chart.timing.qi[0].relation is None


@pytest.mark.parametrize("upper, lower, moving", list(product(range(1, 9), range(1, 9), range(1, 7))))
def test_every_chart(upper: int, lower: int, moving: int) -> None:
    chart = chart_of(upper, lower, moving)
    timing = chart.timing
    trigrams = (chart.original, chart.nuclear, chart.transformed)
    numbers = [t.pre_trigram_number for h in trigrams for t in (h.outer, h.inner)]
    assert timing.whole_chart_total == sum(numbers)
    assert 6 <= timing.whole_chart_total <= 48
    for item, (role, trigram) in zip(timing.qi, zip(ROLES, chart._trigrams(), strict=True), strict=True):
        assert item.role is role is trigram[0]
        assert item.number == trigram[1].pre_trigram_number
        assert item.phase is trigram[1].phase
        expected = None if role is TrigramRole.BODY else BodyUseRelation.of(chart.body.phase, item.phase)
        assert item.relation is expected
        assert all(branch.phase is item.phase for branch in item.branches)


def test_timing_branches() -> None:
    by_phase = {phase: PHASES[phase] for phase in FivePhase}
    for number in range(1, 9):
        trigram = Trigram.from_pre_trigram_number(number)
        chart = chart_of(number, number, 1)
        assert chart.timing.qi[0].branches == by_phase[trigram.phase]
        assert chart.timing.branch_basis is TimingBranches.BY_PHASE
    expected = {"乾": "戌亥", "兑": "酉", "离": "午", "震": "卯", "巽": "辰巳", "坎": "子", "艮": "丑寅", "坤": "未申"}
    for number in range(1, 9):
        chart = chart_of(number, number, 1, BY_TRIGRAM)
        body = chart.timing.qi[0]
        assert "".join(b.label for b in body.branches) == expected[body.trigram]
        assert chart.timing.branch_basis is TimingBranches.BY_TRIGRAM
    assert PlumBlossomRules().timing_branches is TimingBranches.BY_PHASE


PHASES = {
    FivePhase.WOOD: (B.Yin, B.Mao),
    FivePhase.FIRE: (B.Si, B.Wu),
    FivePhase.METAL: (B.Shen, B.You),
    FivePhase.WATER: (B.Hai, B.Zi),
    FivePhase.EARTH: (B.Chen, B.Xu, B.Chou, B.Wei),
}


# 外应: "外应者，外卦之应也。占卜之际，偶见外物之来者，即看其物属何卦……并看其卦与体卦生克比和之理，以决吉凶".


@pytest.mark.parametrize(
    "body, omen, relation",
    [
        # 内外论: "金银为世宝，三要为吉者，若震、巽为体，则金克木，反为不吉"
        (ZHEN, PlumBlossomOmen(phase=FivePhase.METAL, kind=OmenKind.OBJECT, thing="金银"), BodyUseRelation.OVERCOMES),
        # "兵刃为世凶，三要为凶者，若坎为体，则金生水，反为不凶"
        (KAN, PlumBlossomOmen(phase=FivePhase.METAL, kind=OmenKind.OBJECT, thing="兵刃"), BodyUseRelation.GENERATES),
        # "占产见男子，谓有生子兆，设坎为体，少男为艮土，土克水，产反不吉"
        (KAN, PlumBlossomOmen.of("艮", kind=OmenKind.PERSON, thing="少男"), BodyUseRelation.OVERCOMES),
        # "占疾见棺必死，若遇离体，则木生火而反吉"
        (LI, PlumBlossomOmen(phase=FivePhase.WOOD, kind=OmenKind.OBJECT, thing="棺"), BodyUseRelation.GENERATES),
    ],
)
def test_omens_inside_and_outside(body: int, omen: PlumBlossomOmen, relation: BodyUseRelation) -> None:
    # The body is the lower trigram when the moving line is above.
    chart = PlumBlossomDivinationEngine().interpret(hexagram_of(KUN, body, 6), omens=[omen])
    assert chart.body.pre_trigram_number == body
    (reading,) = chart.omen_readings
    assert reading.omen is omen
    assert reading.relation is relation


def test_weather_omens() -> None:
    """复明天时之应: "晴霁日中，为离之时，坤、兑为体则吉。雨雪为坎之时，震、巽为体则吉，离为体则不吉"."""
    rain = PlumBlossomOmen.of("坎", kind=OmenKind.WEATHER, thing="雨")
    sun = PlumBlossomOmen.of(Trigram.from_pre_trigram_number(LI), kind=OmenKind.WEATHER, thing="晴")
    wood = PlumBlossomDivinationEngine().interpret(hexagram_of(KUN, ZHEN, 6), omens=(rain, sun))
    fire = PlumBlossomDivinationEngine().interpret(hexagram_of(KUN, LI, 6), omens=(rain, sun))
    earth = PlumBlossomDivinationEngine().interpret(hexagram_of(QIAN, KUN, 6), omens=(rain, sun))
    assert [r.relation for r in wood.omen_readings] == [BodyUseRelation.GENERATES, BodyUseRelation.GENERATED_BY]
    assert [r.relation for r in fire.omen_readings] == [BodyUseRelation.OVERCOMES, BodyUseRelation.SAME]
    assert [r.relation for r in earth.omen_readings] == [BodyUseRelation.OVERCOME_BY, BodyUseRelation.GENERATES]


def test_omen_of() -> None:
    assert PlumBlossomOmen.of("乾").trigram == "乾"
    assert PlumBlossomOmen.of("坤").phase is FivePhase.EARTH
    assert PlumBlossomOmen.of(Trigram.from_pre_trigram_number(LI)).trigram == "离"
    omen = PlumBlossomOmen.of(
        "乾", thing="马", kind=OmenKind.ANIMAL, bearing=OmenBearing.APPROACHING, moving=True, force=OmenForce.REAL
    )
    assert (omen.kind, omen.thing, omen.bearing, omen.moving, omen.force) == (
        OmenKind.ANIMAL,
        "马",
        OmenBearing.APPROACHING,
        True,
        OmenForce.REAL,
    )
    with pytest.raises(ValueError, match="not the name of a trigram"):
        PlumBlossomOmen.of("天")
    with pytest.raises(ValueError, match="phase of 乾"):
        PlumBlossomOmen(phase=FivePhase.WOOD, trigram="乾")
    with pytest.raises(ValueError, match="not the name of a trigram"):
        PlumBlossomOmen(phase=FivePhase.WOOD, trigram="木")


def test_omens_are_checked() -> None:
    hexagram = hexagram_of(KUN, ZHEN, 6)
    omen = PlumBlossomOmen.of("乾")
    with pytest.raises(TypeError, match="PlumBlossomOmen"):
        PlumBlossomDivinationEngine().interpret(hexagram, omens=omen)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="PlumBlossomOmen"):
        PlumBlossomDivinationEngine().interpret(hexagram, omens="乾")  # type: ignore[arg-type]
    chart = PlumBlossomChart(statuses=tuple(line.status for line in hexagram.lines), omens=[omen])  # type: ignore[arg-type]
    assert chart.omens == (omen,)
    hash(chart)


def test_colour_has_a_phase_only() -> None:
    """复明五色之应: "五色不论卦象，但以所见之色推五行。青碧绿色属木，红紫赤色属火，白属金，黑属水，黄属土"."""
    omen = PlumBlossomOmen(phase=FivePhase.FIRE, kind=OmenKind.COLOUR, thing="红")
    assert omen.trigram is None
    assert omen.to_dict()["trigram"] is None


def test_omens_to_dict_and_order() -> None:
    omens = [
        PlumBlossomOmen.of("坎", thing="挑水", bearing=OmenBearing.LEAVING, moving=True, force=OmenForce.REAL),
        PlumBlossomOmen(phase=FivePhase.EARTH, kind=OmenKind.DAY, thing="未日"),
    ]
    chart = PlumBlossomDivinationEngine().interpret(hexagram_of(KUN, ZHEN, 6), omens=iter(omens))
    assert chart.omens == tuple(omens)
    data = chart.to_dict()["omens"]
    json.dumps(chart.to_dict(), ensure_ascii=False)
    assert data[0] == {
        "kind": OmenKind.OUTSIDE.to_dict(),
        "thing": "挑水",
        "trigram": Palace.WATER.to_dict(),
        "phase": FivePhase.WATER.to_dict(),
        "bearing": OmenBearing.LEAVING.to_dict(),
        "moving": True,
        "force": OmenForce.REAL.to_dict(),
        "relation": BodyUseRelation.GENERATES.to_dict(),
        "phase_relation": BodyUseRelation.GENERATES.phase_relation.to_dict(),
    }
    assert data[1]["relation"] == BodyUseRelation.OVERCOME_BY.to_dict()
    assert data[1]["bearing"] is None and data[1]["moving"] is None and data[1]["force"] is None


def test_no_omens() -> None:
    """静占: "凡占在静室，无所闻见，则无外卦，即不论外卦"."""
    chart = chart_of(DUI, LI, 1)
    assert chart.omens == ()
    assert chart.omen_readings == ()
    assert chart.to_dict()["omens"] == []


def test_timing_to_dict() -> None:
    chart = seen(QIAN, XUN, B.Mao, Posture.WALKING)
    data = chart.to_dict()["timing"]
    assert data["cast_total"] == 10
    assert data["cast_count"] == "5"
    assert data["posture"] == Posture.WALKING.to_dict()
    assert data["whole_chart_total"] == chart.whole_chart_total
    assert data["branch_basis"] == TimingBranches.BY_PHASE.to_dict()
    assert data["qi"][0] == {
        "role": TrigramRole.BODY.to_dict(),
        "trigram": "巽",
        "phase": FivePhase.WOOD.to_dict(),
        "number": XUN,
        "relation": None,
        "stage": None,
        "branches": [B.Yin.to_dict(), B.Mao.to_dict()],
        "stems": [HeavenlyStem.Jia.to_dict(), HeavenlyStem.Yi.to_dict()],
    }
    assert data["qi"][1]["stage"] == TimingStage.IMMEDIATE.to_dict()
    assert data["qi"][1]["relation"] == BodyUseRelation.OVERCOMES.to_dict()
    none = chart_of(QIAN, XUN, 4).to_dict()["timing"]
    assert none["cast_total"] is None and none["cast_count"] is None and none["posture"] is None
    assert none["posterior"] is False
