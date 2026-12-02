"""Tests for Tabu Search with best-admissible swap moves."""

import importlib
import math
import random

import pytest

from dztsp import (
    City,
    build_distance_matrix,
    expand_route,
    random_route,
    tabu_search,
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
    """Replace route_distance in the module for controlled tabu tests."""
    module = importlib.import_module("dztsp.algorithms.tabu_search")

    def fake_distance(route, cities, matrix):
        route = tuple(route)
        calls.append(route)
        return distances.get(route, default)

    monkeypatch.setattr(module, "route_distance", fake_distance)
    return module


def test_initial_evaluation_and_complete_neighborhood_scan(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {}, calls, default=100.0
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=1,
    )

    assert result.evaluations == 1 + 6
    assert calls[0] == initial
    assert calls[1:7] == list(swap_neighbors(initial))
    assert len(result.history) == result.evaluations
    assert result.history[0].current_distance == pytest.approx(100.0)


def test_selects_the_best_admissible_neighbor_not_the_first(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    first_neighbor = (2, 1, 3, 4)
    best_neighbor = (3, 2, 1, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {
            initial: 100.0,
            first_neighbor: 90.0,
            best_neighbor: 80.0,
        },
        calls,
        default=500.0,
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=1,
    )

    assert result.best_route == best_neighbor
    assert result.best_distance == pytest.approx(80.0)


def test_accepts_a_worse_move_when_it_is_the_best_admissible(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    worse = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 50.0, worse: 60.0}, calls, default=70.0
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=2,
        tabu_tenure=7,
        stagnation_fraction=0,
    )

    assert result.evaluations == 1 + 6 + 6
    assert calls[1:7] == list(swap_neighbors(initial))
    assert calls[7:13] == list(swap_neighbors(worse))
    assert result.history[7].current_route == worse
    assert result.history[7].current_distance == pytest.approx(60.0)
    assert result.history[7].best_route == initial
    assert result.history[7].best_distance == pytest.approx(50.0)
    assert result.best_route == initial
    assert result.best_distance == pytest.approx(50.0)


def test_equal_neighbor_distances_keep_the_first_neighbor(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    first_neighbor = (2, 1, 3, 4)
    second_neighbor = (3, 2, 1, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {
            initial: 100.0,
            first_neighbor: 80.0,
            second_neighbor: 80.0,
        },
        calls,
        default=500.0,
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=1,
    )

    assert result.best_route == first_neighbor
    assert result.history[1].best_route == first_neighbor
    assert result.history[2].best_route == first_neighbor


def test_tabu_blocks_the_reverse_move_within_the_tenure(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    better = (2, 1, 3, 4)
    after_two_moves = (3, 1, 2, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, better: 90.0}, calls, default=500.0
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=3,
        tabu_tenure=1,
        stagnation_fraction=0,
    )

    assert result.evaluations == 1 + 6 * 3
    assert calls[7:13] == list(swap_neighbors(better))
    # In the third scan the initial route is no longer tabu, but the route
    # accepted after the second scan proves that the immediate reverse of the
    # first move was blocked during the second scan.
    assert result.history[13].current_route == after_two_moves
    assert result.history[13].current_route != initial
    assert result.best_route == better
    assert result.best_distance == pytest.approx(90.0)


def test_tabu_route_expires_after_the_tenure(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    better = (2, 1, 3, 4)
    middle = (2, 1, 4, 3)
    expired_neighbor = (1, 2, 4, 3)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {
            initial: 100.0,
            better: 90.0,
            middle: 95.0,
            expired_neighbor: 95.0,
        },
        calls,
        default=100.0,
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=4,
        tabu_tenure=1,
        stagnation_fraction=0,
    )

    # The departed route is blocked during the next scan. After a second
    # accepted move it is the oldest route and is removed, so a later scan
    # could revisit it once expired.
    assert result.evaluations == 1 + 6 * 4
    assert calls[19:25] == list(swap_neighbors(expired_neighbor))
    assert result.history[19].current_route == expired_neighbor
    assert result.best_route == better
    assert result.best_distance == pytest.approx(90.0)


def test_tabu_route_is_blocked_even_if_it_beats_best_distance(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    better = (2, 1, 3, 4)
    third = (3, 1, 2, 4)
    calls = []
    module = importlib.import_module("dztsp.algorithms.tabu_search")

    def fake_distance(route, cities, matrix):
        route = tuple(route)
        calls.append(route)
        # On the second scan (from `better`), make `initial` appear better
        # than `best_distance` (90.0). Without aspiration, it must remain
        # blocked because `initial` is in `tabu_routes`.
        if route == initial and len(calls) > 1:
            return 50.0
        return {
            initial: 100.0,
            better: 90.0,
            third: 95.0,
        }.get(route, 500.0)

    monkeypatch.setattr(module, "route_distance", fake_distance)

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=2,
        tabu_tenure=2,
    )

    assert result.evaluations == 1 + 6 * 2
    assert result.best_route == better
    assert result.best_distance == pytest.approx(90.0)


def test_stops_when_every_neighbor_is_tabu(
    monkeypatch, rectangle_cities, rectangle_matrix
):
    initial = (1, 2, 3)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {}, calls, default=100.0
    )

    result = module.tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=initial,
        max_iterations=100,
        tabu_tenure=5,
    )

    # Five accepted moves fill the tabu list with five of the six possible
    # 3-city routes; at the sixth route all three swap neighbors are tabu, so
    # the sixth scan has no admissible neighbor and stops immediately.
    assert result.evaluations == 1 + 3 * 6
    assert result.best_route == initial
    assert result.best_distance == pytest.approx(100.0)


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_max_iterations_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="max_iterations must be a positive integer"
    ):
        tabu_search(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            max_iterations=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_tabu_tenure_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="tabu_tenure must be a positive integer"
    ):
        tabu_search(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            tabu_tenure=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_progress_interval_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="progress_interval must be a positive integer"
    ):
        tabu_search(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            progress_interval=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_route",
    [(1, 2, 3), (1, 1, 2, 3), (0, 1, 2, 3), (1, 2, 3, 99)],
)
def test_invalid_initial_route_is_rejected(
    five_cities, five_matrix, invalid_route
):
    with pytest.raises(ValueError):
        tabu_search(
            five_cities,
            five_matrix,
            initial_route=invalid_route,
        )


def test_history_has_one_snapshot_per_evaluation_and_monotone_best(
    rectangle_cities, rectangle_matrix
):
    result = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
    )

    assert len(result.history) == result.evaluations
    assert [snapshot.evaluation for snapshot in result.history] == list(
        range(1, result.evaluations + 1)
    )
    assert all(
        earlier.best_distance >= later.best_distance
        for earlier, later in zip(result.history, result.history[1:])
    )
    assert result.history[-1].best_route == result.best_route
    assert result.history[-1].best_distance == result.best_distance


def test_final_route_is_valid_and_includes_the_return(
    rectangle_cities, rectangle_matrix
):
    result = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, rectangle_cities),
        abs=1e-9,
    )


@pytest.mark.parametrize(
    ("interval", "expected_evaluations"),
    [
        (1, list(range(1, 8))),
        (2, [2, 4, 6, 7]),
        (10, [7]),
    ],
)
def test_progress_callback_batches_and_always_reports_the_final_evaluation(
    five_cities, five_matrix, interval, expected_evaluations
):
    updates = []

    result = tabu_search(
        five_cities,
        five_matrix,
        initial_route=(1, 2, 3, 4),
        max_iterations=1,
        progress_interval=interval,
        progress_callback=updates.append,
    )

    assert result.evaluations == 7
    assert [snapshot.evaluation for snapshot in updates] == expected_evaluations
    assert updates[-1] == result.history[-1]
    assert updates[-1].evaluation == result.evaluations


def test_callback_exceptions_propagate(
    rectangle_cities, rectangle_matrix
):
    def failing_callback(snapshot):
        raise RuntimeError("callback failed")

    with pytest.raises(RuntimeError, match="callback failed"):
        tabu_search(
            rectangle_cities,
            rectangle_matrix,
            initial_route=(1, 3, 2),
            progress_callback=failing_callback,
        )


def test_callback_does_not_change_search_decisions(
    rectangle_cities, rectangle_matrix
):
    baseline = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
    )
    updates = []
    with_callback = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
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
    first = tabu_search(
        rectangle_cities, rectangle_matrix, max_iterations=3, seed=123
    )
    second = tabu_search(
        rectangle_cities, rectangle_matrix, max_iterations=3, seed=123
    )

    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.evaluations == second.evaluations
    assert first.history == second.history
    assert first.seed == second.seed == 123

    validate_route(first.best_route, rectangle_cities)


def test_explicit_initial_route_is_seed_independent(
    rectangle_cities, rectangle_matrix
):
    first = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
        seed=1,
    )
    second = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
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

    result = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=initial_route,
        max_iterations=3,
    )

    assert initial_route == [1, 3, 2]
    assert isinstance(result.best_route, tuple)
    assert all(
        isinstance(snapshot.current_route, tuple)
        and isinstance(snapshot.best_route, tuple)
        for snapshot in result.history
    )


def test_runs_without_a_callback(rectangle_cities, rectangle_matrix):
    result = tabu_search(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        max_iterations=3,
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.evaluations == len(result.history)


def test_does_not_modify_the_global_random_state(
    rectangle_cities, rectangle_matrix
):
    random.seed(12345)
    state_before = random.getstate()

    tabu_search(rectangle_cities, rectangle_matrix, seed=42)

    assert random.getstate() == state_before


def test_stops_after_a_quarter_of_the_iterations_without_improvement(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    better = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, better: 80.0}, calls, default=500.0
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=8,
    )

    assert result.evaluations == 1 + 6 * 3
    assert result.best_distance == pytest.approx(80.0)


def test_improvement_resets_the_stagnation_counter(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    first = (2, 1, 3, 4)
    second = (2, 1, 4, 3)
    calls = []
    module = _install_fake_distance(
        monkeypatch,
        {initial: 100.0, first: 90.0, second: 80.0},
        calls,
        default=500.0,
    )

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=initial,
        max_iterations=8,
    )

    assert result.evaluations == 1 + 6 * 4
    assert result.best_distance == pytest.approx(80.0)


def test_zero_stagnation_fraction_runs_every_iteration(
    monkeypatch, five_cities, five_matrix
):
    calls = []
    module = _install_fake_distance(monkeypatch, {}, calls, default=100.0)

    result = module.tabu_search(
        five_cities,
        five_matrix,
        initial_route=(1, 2, 3, 4),
        max_iterations=4,
        tabu_tenure=1,
        stagnation_fraction=0,
    )

    assert result.evaluations == 1 + 6 * 4


@pytest.mark.parametrize(
    "invalid_value", [1.0, -0.2, 2, math.inf, math.nan, True, "0.5"]
)
def test_invalid_stagnation_fraction_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="stagnation_fraction must be a number in"
    ):
        tabu_search(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            stagnation_fraction=invalid_value,
        )


def test_tabu_search_on_the_real_dataset(cities, distance_matrix):
    initial_route = random_route(cities, random.Random(2026))
    result = tabu_search(
        cities,
        distance_matrix,
        initial_route=initial_route,
    )

    validate_route(result.best_route, cities)
    assert len(result.best_route) == 19
    assert len(result.history) == result.evaluations
    assert result.evaluations < 1 + 171 * 100
    iterations_run = (result.evaluations - 1) // 171
    assert result.evaluations == 1 + 171 * iterations_run
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, cities), abs=1e-9
    )
    assert result.history[-1].best_route == result.best_route
    assert result.history[-1].best_distance == result.best_distance
    assert result.best_distance <= result.history[0].current_distance
