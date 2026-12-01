"""Tests for Local Search with first-improvement swap moves."""

import importlib
import math
import random

import pytest

from dztsp import (
    City,
    build_distance_matrix,
    expand_route,
    local_search,
    random_route,
    validate_route,
)
from dztsp.algorithms.neighborhood import swap_neighbors


@pytest.fixture
def five_cities():
    """Five cities with IDs 0..4; only the IDs matter for controlled tests."""
    return [
        City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
        City(1, "A", 0.0, 0.0, 3.0, 0.0),
        City(2, "B", 0.0, 0.0, 3.0, 4.0),
        City(3, "C", 0.0, 0.0, 0.0, 4.0),
        City(4, "D", 0.0, 0.0, -3.0, 4.0),
    ]


@pytest.fixture
def five_matrix(five_cities):
    return build_distance_matrix(five_cities)


@pytest.fixture
def rectangle_cities():
    """Four cities forming a rectangle whose shortest tour is easy to verify."""
    return [
        City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
        City(1, "A", 0.0, 0.0, 3.0, 0.0),
        City(2, "B", 0.0, 0.0, 3.0, 4.0),
        City(3, "C", 0.0, 0.0, 0.0, 4.0),
    ]


@pytest.fixture
def rectangle_matrix(rectangle_cities):
    return build_distance_matrix(rectangle_cities)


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


def _install_fake_distance(monkeypatch, distances, calls, default=1000.0):
    """Replace route_distance in the local_search module for controlled tests."""
    module = importlib.import_module("dztsp.algorithms.local_search")

    def fake_distance(route, cities, matrix):
        route = tuple(route)
        calls.append(route)
        return distances.get(route, default)

    monkeypatch.setattr(module, "route_distance", fake_distance)
    return module


def test_initial_evaluation_and_first_improvement(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    first_neighbor = (2, 1, 3, 4)
    later_neighbor = (3, 2, 1, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {
            initial: 100.0,
            first_neighbor: 90.0,
            later_neighbor: 80.0,
        },
        calls,
        default=500.0,
    )

    result = module.local_search(
        five_cities, five_matrix, initial_route=initial
    )

    # Initial route + first improving neighbor + a full scan from the new route.
    assert result.evaluations == 8
    assert result.history[0].evaluation == 1
    assert result.history[0].current_route == initial
    assert result.history[0].current_distance == pytest.approx(100.0)
    assert calls[0] == initial
    assert calls[1] == first_neighbor


def test_does_not_examine_remaining_old_neighbors_after_accepting(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    first_neighbor = (2, 1, 3, 4)
    skipped_neighbor = (3, 2, 1, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {
            initial: 100.0,
            first_neighbor: 90.0,
            skipped_neighbor: 80.0,
        },
        calls,
        default=500.0,
    )

    module.local_search(five_cities, five_matrix, initial_route=initial)

    # The second old neighbor would be better, but First Improvement stops early.
    assert skipped_neighbor not in calls


def test_restarts_from_the_accepted_route(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    first_neighbor = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {initial: 100.0, first_neighbor: 90.0},
        calls,
        default=500.0,
    )

    result = module.local_search(
        five_cities, five_matrix, initial_route=initial
    )

    assert result.history[1].current_route == first_neighbor
    assert set(calls[2:]) == set(swap_neighbors(first_neighbor))
    assert result.best_route == first_neighbor
    assert result.best_distance == pytest.approx(90.0)


def test_terminates_when_no_neighbor_improves(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {},
        calls,
        default=100.0,
    )

    result = module.local_search(
        five_cities, five_matrix, initial_route=initial
    )

    assert result.evaluations == 1 + 6
    assert result.best_route == initial
    assert result.best_distance == pytest.approx(100.0)
    assert result.history[-1].current_route == initial
    assert result.history[-1].best_route == initial


@pytest.mark.parametrize(
    "invalid_route",
    [
        (1, 2, 3),
        (1, 1, 2, 3),
        (0, 1, 2, 3),
        (1, 2, 3, 99),
    ],
)
def test_invalid_initial_route_is_rejected(
    five_cities, five_matrix, invalid_route
):
    with pytest.raises(ValueError):
        local_search(
            five_cities,
            five_matrix,
            initial_route=invalid_route,
        )


@pytest.mark.parametrize("invalid_value", [0, -1, 2.5, "10", None, True])
def test_invalid_progress_interval_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="progress_interval must be a positive integer"
    ):
        local_search(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            progress_interval=invalid_value,
        )


def test_final_route_is_valid_and_includes_the_return(
    rectangle_cities, rectangle_matrix
):
    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.best_route == (1, 2, 3)
    assert result.best_distance == pytest.approx(14.0)

    full_route = expand_route(result.best_route, rectangle_cities)
    legs = [
        math.hypot(
            first.x_km - second.x_km,
            first.y_km - second.y_km,
        )
        for first, second in zip(full_route, full_route[1:])
    ]
    assert result.best_distance == pytest.approx(sum(legs), abs=1e-12)
    assert result.best_distance > sum(legs[:-1])


def test_history_has_one_snapshot_per_evaluation(
    rectangle_cities, rectangle_matrix
):
    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )

    assert len(result.history) == result.evaluations
    assert [snapshot.evaluation for snapshot in result.history] == list(
        range(1, result.evaluations + 1)
    )


def test_best_so_far_distance_never_increases(
    rectangle_cities, rectangle_matrix
):
    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )

    assert all(
        earlier.best_distance >= later.best_distance
        for earlier, later in zip(result.history, result.history[1:])
    )


def test_current_solution_is_always_the_best_so_far(
    rectangle_cities, rectangle_matrix
):
    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )

    assert all(
        snapshot.current_route == snapshot.best_route
        and snapshot.current_distance == snapshot.best_distance
        for snapshot in result.history
    )


def test_final_history_snapshot_agrees_with_result(
    rectangle_cities, rectangle_matrix
):
    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )
    last = result.history[-1]

    assert last.evaluation == result.evaluations
    assert last.best_route == result.best_route
    assert last.best_distance == result.best_distance
    assert last.current_route == result.best_route
    assert last.current_distance == result.best_distance


@pytest.mark.parametrize(
    ("interval", "expected_evaluations"),
    [
        (1, list(range(1, 8))),
        (2, [2, 4, 6, 7]),
        (10, [7]),
    ],
)
def test_progress_callback_batches_and_always_reports_the_final_evaluation(
    rectangle_cities, rectangle_matrix, interval, expected_evaluations
):
    updates = []

    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        progress_interval=interval,
        progress_callback=updates.append,
    )

    assert result.evaluations == 7
    assert [snapshot.evaluation for snapshot in updates] == expected_evaluations
    assert updates[-1] == result.history[-1]
    assert updates[-1].evaluation == result.evaluations


def test_callback_does_not_change_search_decisions(
    rectangle_cities, rectangle_matrix
):
    baseline = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )
    updates = []
    with_callback = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        progress_interval=2,
        progress_callback=updates.append,
    )

    assert updates
    assert with_callback.best_route == baseline.best_route
    assert with_callback.best_distance == baseline.best_distance
    assert with_callback.history == baseline.history


def test_same_seed_reproduces_the_same_search(
    rectangle_cities, rectangle_matrix
):
    first = local_search(rectangle_cities, rectangle_matrix, seed=123)
    second = local_search(rectangle_cities, rectangle_matrix, seed=123)

    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.evaluations == second.evaluations
    assert first.history == second.history
    assert first.seed == second.seed == 123

    validate_route(first.best_route, rectangle_cities)


def test_explicit_initial_route_is_seed_independent(
    rectangle_cities, rectangle_matrix
):
    first = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        seed=1,
    )
    second = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        seed=2,
    )

    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.history == second.history
    assert first.seed == 1
    assert second.seed == 2


def test_supplied_initial_route_is_not_modified(
    rectangle_cities, rectangle_matrix
):
    initial_route = [1, 3, 2]

    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=initial_route,
    )

    assert initial_route == [1, 3, 2]
    assert isinstance(result.best_route, tuple)


def test_runs_without_a_callback(rectangle_cities, rectangle_matrix):
    result = local_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.evaluations == len(result.history)


def test_does_not_modify_the_global_random_state(
    rectangle_cities, rectangle_matrix
):
    random.seed(12345)
    state_before = random.getstate()

    local_search(rectangle_cities, rectangle_matrix, seed=42)

    assert random.getstate() == state_before


def test_local_search_on_the_real_dataset(cities, distance_matrix):
    initial_route = random_route(cities, random.Random(2026))
    result = local_search(cities, distance_matrix, initial_route=initial_route)

    validate_route(result.best_route, cities)
    assert len(result.best_route) == 19
    assert len(result.history) == result.evaluations
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, cities), abs=1e-9
    )
    assert result.history[-1].best_route == result.best_route
    assert result.history[-1].best_distance == result.best_distance
