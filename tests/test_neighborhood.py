"""Tests for the shared swap neighborhood."""

import pytest

from dztsp import non_algiers_ids
from dztsp.algorithms.neighborhood import swap_neighbors


@pytest.mark.parametrize("size", [0, 1, 2, 3, 4, 5, 19])
def test_number_of_swap_neighbors(size):
    route = tuple(range(1, size + 1))

    neighbors = list(swap_neighbors(route))

    assert len(neighbors) == size * (size - 1) // 2


def test_neighbors_are_unique():
    route = (1, 2, 3, 4, 5)

    neighbors = list(swap_neighbors(route))

    assert len(neighbors) == len(set(neighbors))


def test_neighbors_are_permutations_of_the_original_route():
    route = (5, 1, 4, 2, 3)

    for neighbor in swap_neighbors(route):
        assert len(neighbor) == len(route)
        assert sorted(neighbor) == sorted(route)
        assert set(neighbor) == set(route)


def test_every_neighbor_changes_exactly_two_positions():
    route = (1, 2, 3, 4, 5)

    for neighbor in swap_neighbors(route):
        changed_positions = sum(
            original != candidate
            for original, candidate in zip(route, neighbor)
        )
        assert changed_positions == 2


def test_original_tuple_is_not_modified():
    route = (1, 2, 3, 4, 5)

    list(swap_neighbors(route))

    assert route == (1, 2, 3, 4, 5)


def test_original_list_is_not_modified():
    route = [1, 2, 3, 4, 5]

    list(swap_neighbors(route))

    assert route == [1, 2, 3, 4, 5]


def test_neighbor_order_is_deterministic():
    route = (1, 2, 3)

    neighbors = list(swap_neighbors(route))

    assert neighbors == [
        (2, 1, 3),
        (3, 2, 1),
        (1, 3, 2),
    ]


def test_real_route_has_171_neighbors(cities):
    route = non_algiers_ids(cities)

    neighbors = list(swap_neighbors(route))

    assert len(route) == 19
    assert len(neighbors) == 171
    assert len(set(neighbors)) == 171
