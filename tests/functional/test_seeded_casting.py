import random
from collections.abc import Callable
from random import Random

import pytest

import ichingpy as icp

METHODS = [icp.Hexagram.from_three_coins, icp.Hexagram.from_yarrow_stalks, icp.Hexagram.random]


@pytest.mark.parametrize("method", METHODS)
def test_same_seed_gives_the_same_hexagrams(method: Callable[..., icp.Hexagram]):
    def cast(seed: int) -> list[list[int]]:
        rng = Random(seed)
        return [method(rng=rng).values for _ in range(20)]

    assert cast(42) == cast(42)
    assert cast(42) != cast(43)


@pytest.mark.parametrize("method", METHODS)
def test_rng_does_not_use_the_random_module(method: Callable[..., icp.Hexagram]):
    state = random.getstate()
    method(rng=Random(42))
    assert random.getstate() == state


@pytest.mark.parametrize("method", METHODS)
def test_default_still_follows_random_seed(method: Callable[..., icp.Hexagram]):
    state = random.getstate()
    try:
        random.seed(42)
        assert method().values == method(rng=Random(42)).values
    finally:
        random.setstate(state)


def test_line_and_trigram_accept_rng():
    assert icp.Line.random(rng=Random(1)) == icp.Line.random(rng=Random(1))
    assert icp.Trigram.random(rng=Random(1)).value == icp.Trigram.random(rng=Random(1)).value


class EmptyRandom(Random):
    """A generator that is false in a condition."""

    def __len__(self) -> int:
        return 0


@pytest.mark.parametrize("method", METHODS)
def test_rng_that_is_false_is_still_used(method: Callable[..., icp.Hexagram]):
    assert method(rng=EmptyRandom(42)).values == method(rng=Random(42)).values
