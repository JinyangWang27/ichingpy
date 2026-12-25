import json
from collections import Counter
from itertools import product

import pytest

from ichingpy import (
    BodyUseRelation,
    EarthlyBranch,
    FivePhase,
    Hexagram,
    Line,
    LineStatus,
    PhaseRelation,
    PlumBlossomCaster,
    PlumBlossomChart,
    PlumBlossomDivinationEngine,
    PlumBlossomRules,
    PureNuclear,
    ThreeNumberLine,
    Trigram,
    TrigramPosition,
)
from ichingpy.divination.plum_blossom_chart import hexagram_name

# Every original hexagram with one moving line: (upper 先天 number, lower 先天 number, moving line)
SINGLE_MOVING = list(product(range(1, 9), range(1, 9), range(1, 7)))
THIRD = PlumBlossomRules(three_number_line=ThreeNumberLine.THIRD)


def chart_of(upper: int, lower: int, moving: int, rules: PlumBlossomRules | None = None) -> PlumBlossomChart:
    # With the third number alone, the numbers give the trigrams and the moving line directly.
    cast = PlumBlossomCaster(THIRD).from_numbers(upper, lower, moving)
    return PlumBlossomDivinationEngine(rules).interpret(cast)


def statuses(hexagram: Hexagram) -> tuple[LineStatus, ...]:
    return tuple(line.status for line in hexagram.lines)


def yang(trigram: Trigram) -> tuple[bool, ...]:
    return tuple(line.is_yang for line in trigram.lines)


def test_plum_viewing() -> None:
    # 观梅占 in 《梅花易数》卷一: 辰年十二月十七日申时, 革 with the first line moving.
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    chart = PlumBlossomDivinationEngine().interpret(cast)
    assert chart.cast is cast
    assert chart.moving_line == 1
    assert [hexagram_name(h) for h in (chart.original, chart.nuclear, chart.transformed)] == ["革", "姤", "咸"]
    assert chart.body_position is TrigramPosition.UPPER
    assert chart.use_position is TrigramPosition.LOWER
    assert not chart.nuclear_of_transformed

    expected = [
        (chart.body, "兑", FivePhase.METAL, None),
        (chart.use, "离", FivePhase.FIRE, (chart.use_relation, BodyUseRelation.OVERCOMES, "克体")),
        (chart.body_nuclear, "乾", FivePhase.METAL, (chart.body_nuclear_relation, BodyUseRelation.SAME, "比和")),
        (chart.use_nuclear, "巽", FivePhase.WOOD, (chart.use_nuclear_relation, BodyUseRelation.OVERCOME_BY, "体克")),
        (
            chart.transformed_use,
            "艮",
            FivePhase.EARTH,
            (chart.transformed_use_relation, BodyUseRelation.GENERATES, "生体"),
        ),
    ]
    for trigram, name, phase, relation in expected:
        assert trigram.name == name
        assert trigram.phase is phase
        if relation is not None:
            assert relation[0] is relation[1]
            assert relation[0].label == relation[2]


def test_plum_viewing_to_dict() -> None:
    cast = PlumBlossomCaster().from_lunar(EarthlyBranch.Chen, 12, 17, EarthlyBranch.Shen)
    result = PlumBlossomDivinationEngine().interpret(cast).to_dict()
    assert json.loads(json.dumps(result, ensure_ascii=False)) == result
    assert result["cast"] == cast.to_dict()
    assert result["moving_line"] == 1
    assert [result[key]["name"] for key in ("original", "nuclear", "transformed")] == ["革", "姤", "咸"]
    assert result["original"]["upper"]["label"] == "兑"
    assert result["original"]["lines"][0]["name"] == "CHANGING_YANG"
    assert result["nuclear_of_transformed"] is False
    assert result["body"] == {
        "position": {"name": "UPPER", "value": 1, "label": "上卦"},
        "trigram": {"name": "LAKE", "value": 2, "label": "兑"},
        "phase": {"name": "METAL", "value": 1, "label": "金"},
    }
    assert result["use"]["position"]["label"] == "下卦"
    assert result["use"]["relation"] == {"name": "OVERCOMES", "value": 4, "label": "克体"}
    assert result["use"]["phase_relation"] == {"name": "OVERCOMES", "value": 4, "label": "我克"}
    assert [result[key]["relation"]["label"] for key in ("body_nuclear", "use_nuclear", "transformed_use")] == [
        "比和",
        "体克",
        "生体",
    ]


@pytest.mark.parametrize("upper, lower, moving", SINGLE_MOVING)
def test_single_moving_line_structure(upper: int, lower: int, moving: int) -> None:
    chart = chart_of(upper, lower, moving)
    original, nuclear, transformed = chart.original, chart.nuclear, chart.transformed
    assert chart.moving_line == moving
    assert original.outer.pre_trigram_number == upper
    assert original.inner.pre_trigram_number == lower
    assert [line.is_transform for line in original.lines] == [i == moving for i in range(1, 7)]

    # Body and use: the use trigram holds the moving line, the body does not.
    use_upper = moving > 3
    assert chart.use_position is (TrigramPosition.UPPER if use_upper else TrigramPosition.LOWER)
    assert chart.body_position is chart.use_position.other
    assert chart.body.pre_trigram_number == (lower if use_upper else upper)
    assert chart.use.pre_trigram_number == (upper if use_upper else lower)
    assert not any(line.is_transform for line in chart.body.lines)
    assert sum(line.is_transform for line in chart.use.lines) == 1

    # The transformed hexagram changes only the moving line, so it keeps the body.
    assert not any(line.is_transform for line in transformed.lines)
    changed = [a.is_yang != b.is_yang for a, b in zip(original.lines, transformed.lines)]
    assert changed == [i == moving for i in range(1, 7)]
    body_side = transformed.inner if use_upper else transformed.outer
    assert yang(body_side) == yang(chart.body)
    assert yang(chart.transformed_use) != yang(chart.use)

    # The nuclear hexagram is lines 2 to 4 and 3 to 5, of the transformed hexagram for 乾为天 and 坤为地.
    pure = upper == lower and upper in (1, 8)
    assert chart.nuclear_of_transformed is pure
    source = transformed if pure else original
    values = [line.is_yang for line in source.lines]
    assert yang(nuclear.inner) == tuple(values[1:4])
    assert yang(nuclear.outer) == tuple(values[2:5])
    assert not any(line.is_transform for line in nuclear.lines)
    assert yang(chart.body_nuclear) == yang(nuclear.inner if use_upper else nuclear.outer)
    assert yang(chart.use_nuclear) == yang(nuclear.outer if use_upper else nuclear.inner)

    # Each relation is that of the trigram's phase to the body's phase.
    body = chart.body.phase
    for trigram, relation in (
        (chart.use, chart.use_relation),
        (chart.body_nuclear, chart.body_nuclear_relation),
        (chart.use_nuclear, chart.use_nuclear_relation),
        (chart.transformed_use, chart.transformed_use_relation),
    ):
        assert relation.phase_relation is trigram.phase.relation_to(body)


def test_single_moving_line_counts() -> None:
    charts = [chart_of(*case) for case in SINGLE_MOVING]
    assert len({statuses(chart.original) for chart in charts}) == 384
    assert sum(chart.nuclear_of_transformed for chart in charts) == 12
    assert Counter(chart.body_position for chart in charts) == {TrigramPosition.UPPER: 192, TrigramPosition.LOWER: 192}
    # The 64 hexagrams have 16 nuclear hexagrams, each from 4 hexagrams; 乾 and 坤 take theirs from 12 others.
    assert len({hexagram_name(chart.nuclear) for chart in charts}) == 16


@pytest.mark.parametrize("trigram, moving", product([1, 8], range(1, 7)))
def test_pure_nuclear(trigram: int, moving: int) -> None:
    transformed = chart_of(trigram, trigram, moving)
    original = chart_of(trigram, trigram, moving, PlumBlossomRules(pure_nuclear=PureNuclear.ORIGINAL))
    assert transformed.nuclear_of_transformed
    assert not original.nuclear_of_transformed
    assert hexagram_name(original.nuclear) == ("乾" if trigram == 1 else "坤")
    assert statuses(transformed.nuclear) == statuses(transformed.transformed.get_nuclear())
    assert original.to_dict()["nuclear_of_transformed"] is False


def test_pure_nuclear_examples() -> None:
    # 乾 with the second line moving becomes 同人, whose nuclear hexagram is 姤; 坤 with the fifth becomes 比 (剥).
    assert hexagram_name(chart_of(1, 1, 2).nuclear) == "姤"
    assert hexagram_name(chart_of(8, 8, 5).transformed) == "比"
    assert hexagram_name(chart_of(8, 8, 5).nuclear) == "剥"


def test_other_hexagrams_ignore_pure_nuclear() -> None:
    rules = PlumBlossomRules(pure_nuclear=PureNuclear.ORIGINAL)
    for case in SINGLE_MOVING:
        if case[0] != case[1] or case[0] not in (1, 8):
            assert statuses(chart_of(*case).nuclear) == statuses(chart_of(*case, rules).nuclear)


def test_interpret_hexagram() -> None:
    lines = [Line(status=LineStatus.STATIC_YANG) for _ in range(6)]
    lines[4] = Line(status=LineStatus.CHANGING_YANG)
    hexagram = Hexagram.from_lines(lines)
    chart = PlumBlossomDivinationEngine().interpret(hexagram)
    assert chart.cast is None
    assert chart.to_dict()["cast"] is None
    assert chart.moving_line == 5
    assert hexagram_name(chart.transformed) == "大有"
    assert chart.use.name == "乾" and chart.transformed_use.name == "离"
    assert chart.transformed_use_relation is BodyUseRelation.OVERCOMES
    assert hexagram.lines[4].status is LineStatus.CHANGING_YANG  # the hexagram is not changed


@pytest.mark.parametrize("moving", [0, 2, 6])
def test_interpret_needs_one_moving_line(moving: int) -> None:
    lines = [Line(status=LineStatus.CHANGING_YIN if i < moving else LineStatus.STATIC_YIN) for i in range(6)]
    with pytest.raises(ValueError, match="exactly one moving line"):
        PlumBlossomDivinationEngine().interpret(Hexagram.from_lines(lines))


def test_chart_validation() -> None:
    with pytest.raises(ValueError, match="six lines"):
        PlumBlossomChart(statuses=(LineStatus.CHANGING_YANG,))
    cast = PlumBlossomCaster().from_numbers(1, 1)
    other = tuple(line.status for line in PlumBlossomCaster().from_numbers(1, 2).hexagram.lines)
    with pytest.raises(ValueError, match="not those of its cast"):
        PlumBlossomChart(statuses=other, cast=cast)


def test_chart_returns_new_objects() -> None:
    chart = chart_of(2, 3, 1)
    original = chart.original
    original.inner.lines[0] = Line(status=LineStatus.STATIC_YIN)
    chart.body.lines[0] = Line(status=LineStatus.STATIC_YIN)
    assert chart.original.lines[0].status is LineStatus.CHANGING_YANG
    assert chart.body.name == "兑"
    assert chart.original.interpretation is None


@pytest.mark.parametrize("body, other", list(product(FivePhase, FivePhase)))
def test_body_use_relation(body: FivePhase, other: FivePhase) -> None:
    relation = BodyUseRelation.of(body, other)
    assert relation.phase_relation is other.relation_to(body)
    assert relation.name == relation.phase_relation.name


def test_body_use_relation_labels() -> None:
    assert {relation.phase_relation: relation.label for relation in BodyUseRelation} == {
        PhaseRelation.SAME: "比和",
        PhaseRelation.GENERATES: "生体",
        PhaseRelation.GENERATED_BY: "体生",
        PhaseRelation.OVERCOMES: "克体",
        PhaseRelation.OVERCOME_BY: "体克",
    }
    assert BodyUseRelation.of(FivePhase.METAL, FivePhase.EARTH) is BodyUseRelation.GENERATES  # 土生金
    assert BodyUseRelation.of(FivePhase.METAL, FivePhase.WATER) is BodyUseRelation.GENERATED_BY  # 金生水


def test_trigram_position() -> None:
    assert [TrigramPosition.of_line(line) for line in range(1, 7)] == [TrigramPosition.LOWER] * 3 + [
        TrigramPosition.UPPER
    ] * 3
    assert TrigramPosition.UPPER.other is TrigramPosition.LOWER
    assert TrigramPosition.LOWER.other is TrigramPosition.UPPER
    for line in (0, 7):
        with pytest.raises(ValueError, match="from 1 to 6"):
            TrigramPosition.of_line(line)
