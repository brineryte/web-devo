import random

import pytest

from webdevo.planner import partition_greedy, partition_optimal

ALGOS = [partition_greedy, partition_optimal]


@pytest.mark.parametrize("algo", ALGOS)
def test_ranges_are_contiguous_complete_and_nonempty(algo):
    rng = random.Random(42)
    weights = [rng.randint(1, 100) for _ in range(50)]
    ranges = algo(weights, 7)
    assert len(ranges) == 7
    assert ranges[0][0] == 0 and ranges[-1][1] == len(weights)
    for (a, b), (c, _) in zip(ranges, ranges[1:]):
        assert b == c
    assert all(b > a for a, b in ranges)


@pytest.mark.parametrize("algo", ALGOS)
def test_even_weights_split_evenly(algo):
    assert algo([5, 5, 5, 5], 2) == [(0, 2), (2, 4)]


def test_optimal_isolates_the_heavy_item():
    assert partition_optimal([1, 1, 1, 1, 10], 2) == [(0, 4), (4, 5)]


@pytest.mark.parametrize("algo", ALGOS)
def test_too_many_days_raises(algo):
    with pytest.raises(ValueError):
        algo([1, 2, 3], 4)