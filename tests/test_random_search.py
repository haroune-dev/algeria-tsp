import importlib
import math
import random

import pytest

from dztsp import (
    City,
    algiers_city,
    build_distance_matrix,
    expand_route,
    non_algiers_ids,
    random_search,
    validate_route,
)


@pytest.fixture
def small_cities():
    """Four cities forming a 3 x 4 rectangle, for fast deterministic tests."""
    return [
        City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
        City(1, "A", 0.0, 0.0, 3.0, 0.0),
        City(2, "B", 0.0, 0.0, 3.0, 4.0),
        City(3, "C", 0.0, 0.0, 0.0, 4.0),
    ]


@pytest.fixture
def small_matrix(small_cities):
    return build_distance_matrix(small_cities)


def _independent_closed_distance(route, cities):
    """Compute a tour length directly from coordinates, including the return."""
    full_route = expand_route(route, cities)
    return sum(
        math.hypot(
            first.x_km - second.x_km,
            first.y_km - second.y_km,
        )
        for first, second in zip(full_route, full_route[1:])
    )


def test_performs_exactly_the_requested_evaluations(small_cities, small_matrix):
    result = random_search(small_cities, small_matrix, 25, seed=11)

    assert result.algorithm_name == "Random Search"
    assert result.evaluations == 25
    assert len(result.history) == 25
    assert [snapshot.evaluation for snapshot in result.history] == list(
        range(1, 26)
    )
    assert result.seed == 11
    assert result.elapsed_seconds >= 0.0


def test_best_route_is_a_valid_permutation(small_cities, small_matrix):
    result = random_search(small_cities, small_matrix, 30, seed=5)

    validate_route(result.best_route, small_cities)
    assert len(result.best_route) == 3
    assert set(result.best_route) == set(non_algiers_ids(small_cities))
    assert algiers_city(small_cities).id not in result.best_route

    for snapshot in result.history:
        validate_route(snapshot.current_route, small_cities)
        validate_route(snapshot.best_route, small_cities)


def test_best_distance_includes_the_return_to_algiers(small_cities, small_matrix):
    result = random_search(small_cities, small_matrix, 20, seed=3)

    full_route = expand_route(result.best_route, small_cities)
    legs = [
        math.hypot(
            first.x_km - second.x_km,
            first.y_km - second.y_km,
        )
        for first, second in zip(full_route, full_route[1:])
    ]

    assert len(legs) == len(full_route) - 1
    assert legs[-1] > 0.0
    assert result.best_distance == pytest.approx(sum(legs), abs=1e-12)
    assert result.best_distance > sum(legs[:-1])


def test_best_so_far_distance_never_increases(small_cities, small_matrix):
    result = random_search(small_cities, small_matrix, 50, seed=9)

    running_best = math.inf
    for snapshot in result.history:
        running_best = min(running_best, snapshot.current_distance)
        assert snapshot.best_distance == running_best

    assert all(
        earlier.best_distance >= later.best_distance
        for earlier, later in zip(result.history, result.history[1:])
    )


def test_equal_distance_does_not_replace_the_best_route(
    monkeypatch, small_cities, small_matrix
):
    # These two routes are reversals of each other and both cost 14 km.
    routes = iter([(1, 2, 3), (3, 2, 1)])
    algorithm_module = importlib.import_module("dztsp.algorithms.random_search")
    monkeypatch.setattr(
        algorithm_module,
        "random_route",
        lambda cities, rng: next(routes),
    )

    result = algorithm_module.random_search(small_cities, small_matrix, 2, seed=1)

    assert result.history[0].current_distance == pytest.approx(14.0)
    assert result.history[1].current_distance == pytest.approx(14.0)
    assert result.history[1].current_route == (3, 2, 1)
    assert result.best_route == (1, 2, 3)
    assert result.history[1].best_route == (1, 2, 3)


def test_final_history_snapshot_agrees_with_result(small_cities, small_matrix):
    result = random_search(small_cities, small_matrix, 40, seed=13)
    last = result.history[-1]

    assert last.evaluation == result.evaluations
    assert last.best_route == result.best_route
    assert last.best_distance == result.best_distance


def test_same_seed_reproduces_the_same_search(small_cities, small_matrix):
    first = random_search(small_cities, small_matrix, 30, seed=123)
    second = random_search(small_cities, small_matrix, 30, seed=123)

    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.evaluations == second.evaluations
    assert first.history == second.history
    assert first.seed == second.seed


def test_different_seeds_are_supported(small_cities, small_matrix):
    first = random_search(small_cities, small_matrix, 30, seed=1)
    second = random_search(small_cities, small_matrix, 30, seed=2)

    validate_route(first.best_route, small_cities)
    validate_route(second.best_route, small_cities)
    assert first.seed != second.seed
    assert first.history != second.history


@pytest.mark.parametrize("invalid_value", [0, -1, 2.5, "10", None, True])
def test_invalid_iteration_counts_are_rejected(
    small_cities, small_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="max_iterations must be a positive integer"
    ):
        random_search(small_cities, small_matrix, invalid_value)


@pytest.mark.parametrize("invalid_value", [0, -1, 2.5, "10", None, True])
def test_invalid_progress_intervals_are_rejected(
    small_cities, small_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="progress_interval must be a positive integer"
    ):
        random_search(
            small_cities,
            small_matrix,
            5,
            seed=1,
            progress_interval=invalid_value,
        )


def test_progress_callback_receives_batched_updates(small_cities, small_matrix):
    updates = []

    result = random_search(
        small_cities,
        small_matrix,
        25,
        seed=4,
        progress_interval=10,
        progress_callback=updates.append,
    )

    assert [snapshot.evaluation for snapshot in updates] == [10, 20, 25]
    assert len(result.history) == 25
    assert updates[0] == result.history[9]
    assert updates[-1] == result.history[-1]


def test_final_callback_is_delivered_even_with_a_larger_interval(
    small_cities, small_matrix
):
    updates = []

    random_search(
        small_cities,
        small_matrix,
        1,
        seed=3,
        progress_interval=100,
        progress_callback=updates.append,
    )

    assert [snapshot.evaluation for snapshot in updates] == [1]


def test_final_callback_is_not_duplicated(small_cities, small_matrix):
    updates = []

    random_search(
        small_cities,
        small_matrix,
        20,
        seed=2,
        progress_interval=5,
        progress_callback=updates.append,
    )

    assert [snapshot.evaluation for snapshot in updates] == [5, 10, 15, 20]


def test_runs_without_a_callback(small_cities, small_matrix):
    result = random_search(small_cities, small_matrix, 20, seed=6)

    assert result.evaluations == 20
    assert len(result.history) == 20
    validate_route(result.best_route, small_cities)


def test_callback_does_not_change_search_decisions(small_cities, small_matrix):
    baseline = random_search(small_cities, small_matrix, 30, seed=77)

    seen = []
    with_callback = random_search(
        small_cities,
        small_matrix,
        30,
        seed=77,
        progress_interval=4,
        progress_callback=lambda snapshot: seen.append(snapshot.evaluation),
    )

    assert seen
    assert with_callback.best_route == baseline.best_route
    assert with_callback.best_distance == baseline.best_distance
    assert with_callback.history == baseline.history


def test_does_not_modify_the_global_random_state(small_cities, small_matrix):
    random.seed(12345)
    state_before = random.getstate()

    random_search(small_cities, small_matrix, 10, seed=42)

    assert random.getstate() == state_before


def test_random_search_on_the_real_dataset(cities, distance_matrix):
    result = random_search(cities, distance_matrix, 50, seed=2026)

    validate_route(result.best_route, cities)
    assert len(result.best_route) == 19
    assert len(result.history) == 50
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, cities), abs=1e-9
    )
