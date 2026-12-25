from collections import Counter
from itertools import product

import pytest

from ichingpy.enum.change_relation import ChangeRelation
from ichingpy.enum.five_phase import FivePhase
from ichingpy.enum.phase_relation import PhaseRelation

PAIRS = list(product(FivePhase, FivePhase))

INVERSE = {
    PhaseRelation.SAME: PhaseRelation.SAME,
    PhaseRelation.GENERATES: PhaseRelation.GENERATED_BY,
    PhaseRelation.GENERATED_BY: PhaseRelation.GENERATES,
    PhaseRelation.OVERCOMES: PhaseRelation.OVERCOME_BY,
    PhaseRelation.OVERCOME_BY: PhaseRelation.OVERCOMES,
}


@pytest.mark.parametrize("phase, other", PAIRS)
def test_relation_to_matches_generates_and_overcomes(phase: FivePhase, other: FivePhase) -> None:
    expected = {
        PhaseRelation.SAME: phase == other,
        PhaseRelation.GENERATES: phase.generates == other,
        PhaseRelation.GENERATED_BY: phase.generated_by == other,
        PhaseRelation.OVERCOMES: phase.overcomes == other,
        PhaseRelation.OVERCOME_BY: phase.overcome_by == other,
    }
    assert sum(expected.values()) == 1
    assert expected[phase.relation_to(other)]
    assert other.relation_to(phase) is INVERSE[phase.relation_to(other)]


def test_relation_to_counts() -> None:
    assert Counter(phase.relation_to(other) for phase, other in PAIRS) == {relation: 5 for relation in PhaseRelation}


@pytest.mark.parametrize(
    "phase, other, relation",
    [
        (FivePhase.WOOD, FivePhase.FIRE, PhaseRelation.GENERATES),  # 木生火
        (FivePhase.FIRE, FivePhase.WOOD, PhaseRelation.GENERATED_BY),
        (FivePhase.METAL, FivePhase.WOOD, PhaseRelation.OVERCOMES),  # 金克木
        (FivePhase.WOOD, FivePhase.METAL, PhaseRelation.OVERCOME_BY),
        (FivePhase.EARTH, FivePhase.EARTH, PhaseRelation.SAME),
        # 观梅占: 用卦离火克体卦兑金, 变用艮土生体
        (FivePhase.FIRE, FivePhase.METAL, PhaseRelation.OVERCOMES),
        (FivePhase.EARTH, FivePhase.METAL, PhaseRelation.GENERATES),
    ],
)
def test_relation_to_examples(phase: FivePhase, other: FivePhase, relation: PhaseRelation) -> None:
    assert phase.relation_to(other) is relation


def _change_relation_before(phase: FivePhase, changed: FivePhase) -> ChangeRelation:
    """ChangeRelation.of() before it was built on PhaseRelation."""
    if changed == phase:
        return ChangeRelation.SAME
    if changed.generates == phase:
        return ChangeRelation.GENERATES
    if changed.overcomes == phase:
        return ChangeRelation.OVERCOMES
    if phase.generates == changed:
        return ChangeRelation.GENERATED
    return ChangeRelation.OVERCOME


@pytest.mark.parametrize("phase, changed", PAIRS)
def test_change_relation_unchanged(phase: FivePhase, changed: FivePhase) -> None:
    relation = ChangeRelation.of(phase, changed)
    assert relation is _change_relation_before(phase, changed)
    assert relation.phase_relation is changed.relation_to(phase)


def test_change_relation_labels_unchanged() -> None:
    assert [(relation.name, relation.value, relation.label) for relation in ChangeRelation] == [
        ("GENERATES", 1, "回头生"),
        ("OVERCOMES", 2, "回头克"),
        ("SAME", 3, "比和"),
        ("GENERATED", 4, "我生"),
        ("OVERCOME", 5, "我克"),
    ]
    assert {relation.phase_relation for relation in ChangeRelation} == set(PhaseRelation)


def test_phase_relation_to_dict() -> None:
    assert PhaseRelation.GENERATES.to_dict() == {"name": "GENERATES", "value": 2, "label": "我生"}
