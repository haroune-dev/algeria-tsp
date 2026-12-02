"""Tests for Simulated Annealing with random swap neighbors."""

import importlib
import math
import random

import pytest

from dztsp import (
    City,
    build_distance_matrix,
    expand_route,
    random_route,
    simulated_annealing,
    validate_route,
)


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
    """Replace route_distance in the module for controlled acceptance tests."""
    module = importlib.import_module(
        "dztsp.algorithms.simulated_annealing"
    )

    def fake_distance(route, cities, matrix):
        route = tuple(route)
        calls.append(route)
        return distances.get(route, default)

    monkeypatch.setattr(module, "route_distance", fake_distance)
    return module


def _fix_neighbor(monkeypatch, module, neighbor):
    """Always propose the same neighbor, removing swap-selection randomness."""
    monkeypatch.setattr(
        module, "_random_swap_neighbor", lambda route, rng: neighbor
    )


def test_accepts_an_improving_neighbor_and_records_both_evaluations(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    better = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, better: 90.0}, calls
    )
    _fix_neighbor(monkeypatch, module, better)

    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=1.0,
        cooling_rate=0.5,
        minimum_temperature=0.5,
        iterations_per_temperature=1,
    )

    assert result.evaluations == 2
    assert calls == [initial, better]
    assert result.history[0].current_route == initial
    assert result.history[0].current_distance == pytest.approx(100.0)
    assert result.history[1].current_route == better
    assert result.history[1].current_distance == pytest.approx(90.0)
    assert result.best_route == better
    assert result.best_distance == pytest.approx(90.0)


def test_zero_delta_neighbor_is_always_accepted(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    equal = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, equal: 100.0}, calls
    )
    _fix_neighbor(monkeypatch, module, equal)

    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=1.0,
        cooling_rate=0.5,
        minimum_temperature=0.5,
        iterations_per_temperature=1,
    )

    assert result.history[-1].current_route == equal
    assert result.history[-1].current_distance == pytest.approx(100.0)
    assert result.best_route == initial
    assert result.best_distance == pytest.approx(100.0)


def test_worse_neighbor_is_rejected_when_the_exponential_underflows(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    worse = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, worse: 110.0}, calls
    )
    _fix_neighbor(monkeypatch, module, worse)

    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=1e-9,
        cooling_rate=0.1,
        minimum_temperature=5e-10,
        iterations_per_temperature=1,
    )

    # One temperature level is evaluated before geometric cooling stops.
    assert result.evaluations == 2
    assert all(snapshot.current_route == initial for snapshot in result.history)
    assert result.best_route == initial
    assert result.best_distance == pytest.approx(100.0)


def test_worse_neighbor_is_accepted_at_a_very_high_temperature(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    worse = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, worse: 110.0}, calls
    )
    _fix_neighbor(monkeypatch, module, worse)

    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=1e300,
        cooling_rate=0.5,
        minimum_temperature=7e299,
        iterations_per_temperature=1,
    )

    # exp(-10 / 1e300) rounds to 1.0, so acceptance is certain.
    assert result.evaluations == 2
    assert result.history[-1].current_route == worse
    assert result.history[-1].current_distance == pytest.approx(110.0)
    assert result.best_route == initial
    assert result.best_distance == pytest.approx(100.0)


def test_geometric_cooling_controls_the_number_of_evaluations(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    equal = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, equal: 100.0}, calls
    )
    _fix_neighbor(monkeypatch, module, equal)

    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
    )

    # Temperatures 10, 5, and 2.5 each evaluate two neighbors.
    assert result.evaluations == 1 + 3 * 2


def test_each_step_changes_at_most_one_swap(
    rectangle_cities, rectangle_matrix
):
    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
    )

    assert result.evaluations == 7
    for earlier, later in zip(result.history, result.history[1:]):
        changed = [
            index
            for index, (before, after) in enumerate(
                zip(earlier.current_route, later.current_route)
            )
            if before != after
        ]
        assert len(changed) in (0, 2)
        if len(changed) == 2:
            first, second = changed
            assert (
                earlier.current_route[first]
                == later.current_route[second]
            )
            assert (
                earlier.current_route[second]
                == later.current_route[first]
            )


def test_final_snapshot_best_matches_the_result(
    rectangle_cities, rectangle_matrix
):
    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )
    last = result.history[-1]

    assert last.evaluation == result.evaluations
    assert last.best_route == result.best_route
    assert last.best_distance == result.best_distance
    assert len(result.history) == result.evaluations
    assert [snapshot.evaluation for snapshot in result.history] == list(
        range(1, result.evaluations + 1)
    )


def test_best_so_far_distance_never_increases(
    rectangle_cities, rectangle_matrix
):
    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
    )

    assert all(
        earlier.best_distance >= later.best_distance
        for earlier, later in zip(result.history, result.history[1:])
    )


def test_final_route_is_valid_and_includes_the_return(
    rectangle_cities, rectangle_matrix
):
    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=10,
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, rectangle_cities),
        abs=1e-9,
    )


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_iterations_per_temperature_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError,
        match="iterations_per_temperature must be a positive integer",
    ):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            iterations_per_temperature=invalid_value,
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
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            progress_interval=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [0, -1, float("inf"), float("nan"), True, "10", None],
)
def test_invalid_initial_temperature_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError,
        match="initial_temperature must be a finite positive number",
    ):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            initial_temperature=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value", [0, -1, float("inf"), float("nan"), True, "10", None]
)
def test_invalid_minimum_temperature_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError,
        match="minimum_temperature must be a finite positive number",
    ):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            minimum_temperature=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [0, -0.5, 1, 1.5, float("inf"), float("nan"), True, "0.5", None],
)
def test_invalid_cooling_rate_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError,
        match="cooling_rate must be a number strictly between 0 and 1",
    ):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            cooling_rate=invalid_value,
        )


@pytest.mark.parametrize("minimum", [100.0, 150.0])
def test_minimum_temperature_must_be_below_the_initial_temperature(
    five_cities, five_matrix, minimum
):
    with pytest.raises(
        ValueError,
        match="minimum_temperature must be lower than initial_temperature",
    ):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            initial_temperature=100.0,
            minimum_temperature=minimum,
        )


@pytest.mark.parametrize(
    "invalid_route",
    [(1, 2, 3), (1, 1, 2, 3), (0, 1, 2, 3), (1, 2, 3, 99)],
)
def test_invalid_initial_route_is_rejected(
    five_cities, five_matrix, invalid_route
):
    with pytest.raises(ValueError):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=invalid_route,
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
    rectangle_cities, rectangle_matrix, interval, expected_evaluations
):
    updates = []

    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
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
        simulated_annealing(
            rectangle_cities,
            rectangle_matrix,
            initial_route=(1, 3, 2),
            progress_callback=failing_callback,
        )


def test_callback_does_not_change_search_decisions(
    rectangle_cities, rectangle_matrix
):
    options = dict(
        initial_route=(1, 3, 2),
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
        seed=77,
    )
    baseline = simulated_annealing(rectangle_cities, rectangle_matrix, **options)
    updates = []
    with_callback = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        progress_interval=2,
        progress_callback=updates.append,
        **options,
    )

    assert updates
    assert with_callback.best_route == baseline.best_route
    assert with_callback.best_distance == baseline.best_distance
    assert with_callback.history == baseline.history


def test_same_seed_reproduces_the_same_search(
    rectangle_cities, rectangle_matrix
):
    options = dict(
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
        seed=123,
    )
    first = simulated_annealing(rectangle_cities, rectangle_matrix, **options)
    second = simulated_annealing(rectangle_cities, rectangle_matrix, **options)

    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.evaluations == second.evaluations
    assert first.history == second.history
    assert first.seed == second.seed == 123

    validate_route(first.best_route, rectangle_cities)


def test_supplied_initial_route_is_not_modified(
    rectangle_cities, rectangle_matrix
):
    initial_route = [1, 3, 2]

    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=initial_route,
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
        seed=5,
    )

    assert initial_route == [1, 3, 2]
    assert isinstance(result.best_route, tuple)
    assert all(
        isinstance(snapshot.current_route, tuple)
        and isinstance(snapshot.best_route, tuple)
        for snapshot in result.history
    )


def test_runs_without_a_callback(rectangle_cities, rectangle_matrix):
    result = simulated_annealing(
        rectangle_cities,
        rectangle_matrix,
        initial_route=(1, 3, 2),
        initial_temperature=10.0,
        cooling_rate=0.5,
        minimum_temperature=2.0,
        iterations_per_temperature=2,
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.evaluations == len(result.history)


def test_does_not_modify_the_global_random_state(
    rectangle_cities, rectangle_matrix
):
    random.seed(12345)
    state_before = random.getstate()

    simulated_annealing(rectangle_cities, rectangle_matrix, seed=42)

    assert random.getstate() == state_before


def test_simulated_annealing_on_the_real_dataset(cities, distance_matrix):
    initial_route = random_route(cities, random.Random(2026))
    result = simulated_annealing(
        cities,
        distance_matrix,
        initial_route=initial_route,
        seed=2026,
    )

    validate_route(result.best_route, cities)
    assert len(result.best_route) == 19
    assert len(result.history) == result.evaluations
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, cities), abs=1e-9
    )
    assert result.history[-1].best_route == result.best_route
    assert result.history[-1].best_distance == result.best_distance
    assert result.best_distance <= result.history[0].current_distance


def test_stagnation_fraction_stops_a_search_that_never_improves(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    equal = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, equal: 100.0}, calls
    )
    _fix_neighbor(monkeypatch, module, equal)

    # Temperatures 100..1.5625 give 7 levels of 2 neighbours: budget = 15, so
    # a fraction of 0.6 allows 9 evaluations without improvement.
    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=100.0,
        cooling_rate=0.5,
        minimum_temperature=1.0,
        iterations_per_temperature=2,
        stagnation_fraction=0.6,
    )

    assert result.evaluations == 10
    assert result.best_distance == pytest.approx(100.0)
    assert result.history[-1].evaluation == result.evaluations


def test_zero_stagnation_fraction_keeps_the_full_schedule(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    equal = (2, 1, 3, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, equal: 100.0}, calls
    )
    _fix_neighbor(monkeypatch, module, equal)

    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=100.0,
        cooling_rate=0.5,
        minimum_temperature=1.0,
        iterations_per_temperature=2,
        stagnation_fraction=0.0,
    )

    assert result.evaluations == 1 + 7 * 2


def test_improvement_resets_the_stagnation_counter(
    monkeypatch, five_cities, five_matrix
):
    initial = (1, 2, 3, 4)
    worse = (2, 1, 3, 4)
    better = (3, 1, 2, 4)
    calls = []
    module = _install_fake_distance(
        monkeypatch, {initial: 100.0, worse: 110.0, better: 90.0}, calls
    )
    planned_neighbors = [worse, better]
    position = {"index": 0}

    def next_neighbor(route, rng):
        index = position["index"]
        position["index"] += 1
        if index < len(planned_neighbors):
            return planned_neighbors[index]
        return worse

    monkeypatch.setattr(module, "_random_swap_neighbor", next_neighbor)

    # One evaluation without improvement, then one that improves and resets
    # the counter, then two more without improvement: 0.15 x 15 = 2.
    result = module.simulated_annealing(
        five_cities,
        five_matrix,
        initial_route=initial,
        initial_temperature=100.0,
        cooling_rate=0.5,
        minimum_temperature=1.0,
        iterations_per_temperature=2,
        stagnation_fraction=0.15,
    )

    assert result.evaluations == 5
    assert result.best_distance == pytest.approx(90.0)


@pytest.mark.parametrize(
    "invalid_value",
    [1.0, -0.2, 2, float("inf"), float("nan"), True, "0.5"],
)
def test_invalid_stagnation_fraction_is_rejected(
    five_cities, five_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="stagnation_fraction must be a number in"
    ):
        simulated_annealing(
            five_cities,
            five_matrix,
            initial_route=(1, 2, 3, 4),
            stagnation_fraction=invalid_value,
        )
