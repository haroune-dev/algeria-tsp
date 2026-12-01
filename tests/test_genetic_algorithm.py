"""Tests for the Genetic Algorithm implementation."""

import importlib
import math
import random

import pytest

from dztsp import (
    City,
    algiers_city,
    build_distance_matrix,
    expand_route,
    genetic_algorithm,
    non_algiers_ids,
    route_distance,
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


def test_initial_population_and_generations_are_fully_evaluated(
    rectangle_cities, rectangle_matrix
):
    result = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=6,
        generations=4,
        seed=11,
    )

    assert result.algorithm_name == "Genetic Algorithm"
    assert result.evaluations == 6 * (4 + 1)
    assert len(result.history) == 4 + 1
    assert [snapshot.evaluation for snapshot in result.history] == [
        6,
        12,
        18,
        24,
        30,
    ]
    assert result.history[-1].evaluation == result.evaluations
    assert result.generations == 4
    assert result.seed == 11
    assert result.parameters == {
        "population_size": 6,
        "generations": 4,
        "crossover_probability": 0.8,
        "mutation_probability": 0.1,
    }


def test_initial_population_contains_only_valid_routes(
    monkeypatch, rectangle_cities, rectangle_matrix
):
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    original_random_route = module.random_route
    initial_routes = []

    def recording_random_route(cities, rng):
        route = original_random_route(cities, rng)
        initial_routes.append(route)
        return route

    monkeypatch.setattr(module, "random_route", recording_random_route)

    genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=9,
        generations=1,
        seed=20,
    )

    expected_ids = set(non_algiers_ids(rectangle_cities))
    assert len(initial_routes) == 9
    for route in initial_routes:
        validate_route(route, rectangle_cities)
        assert set(route) == expected_ids
        assert len(route) == len(expected_ids)
        assert len(set(route)) == len(route)


def test_every_recorded_route_is_a_valid_permutation(
    rectangle_cities, rectangle_matrix
):
    result = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=8,
        generations=3,
        seed=12,
    )

    expected_ids = set(non_algiers_ids(rectangle_cities))
    algiers_id = algiers_city(rectangle_cities).id

    for snapshot in result.history:
        for route in (snapshot.current_route, snapshot.best_route):
            validate_route(route, rectangle_cities)
            assert set(route) == expected_ids
            assert len(route) == len(expected_ids)
            assert algiers_id not in route

    validate_route(result.best_route, rectangle_cities)


def test_best_so_far_never_increases_and_matches_the_result(
    rectangle_cities, rectangle_matrix
):
    result = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=8,
        generations=4,
        seed=13,
    )

    assert all(
        earlier.best_distance >= later.best_distance
        for earlier, later in zip(result.history, result.history[1:])
    )

    last = result.history[-1]
    assert last.evaluation == result.evaluations
    assert last.best_route == result.best_route
    assert last.best_distance == pytest.approx(result.best_distance)
    assert result.best_distance == pytest.approx(
        route_distance(
            result.best_route, rectangle_cities, rectangle_matrix
        )
    )
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, rectangle_cities),
        abs=1e-9,
    )


def test_fitness_is_positive_and_rewards_shorter_routes():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")

    assert module._fitness(0.0) == 1.0
    assert module._fitness(100.0) == pytest.approx(1.0 / 101.0)
    assert module._fitness(50.0) > module._fitness(100.0) > 0.0
    assert module._fitness(1.0) > module._fitness(1000.0)


def test_roulette_wheel_selection_returns_population_members():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    population = [(1, 2, 3), (1, 3, 2), (2, 1, 3)]
    fitnesses = [0.5, 0.3, 0.2]
    rng = random.Random(2026)

    for _ in range(200):
        chosen = module._roulette_wheel_selection(
            population, fitnesses, rng
        )
        assert chosen in population


def test_roulette_wheel_selection_allows_repeated_individuals():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    population = [(1, 2, 3), (3, 2, 1)]
    fitnesses = [0.5, 0.5]

    class FixedRandom:
        def __init__(self, value):
            self.value = value

        def random(self):
            return self.value

    first = module._roulette_wheel_selection(
        population, fitnesses, FixedRandom(0.0)
    )
    second = module._roulette_wheel_selection(
        population, fitnesses, FixedRandom(0.0)
    )

    assert first == second == population[0]


def test_order_crossover_copies_the_segment_and_preserves_cities():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    parent_a = (1, 2, 3, 4, 5)
    parent_b = (5, 4, 3, 2, 1)

    child_a = module._order_crossover(parent_a, parent_b, 1, 3)
    child_b = module._order_crossover(parent_b, parent_a, 1, 3)

    assert child_a == (5, 2, 3, 4, 1)
    assert child_b == (1, 4, 3, 2, 5)
    assert child_a[1:4] == parent_a[1:4]
    assert child_b[1:4] == parent_b[1:4]

    for child in (child_a, child_b):
        assert len(child) == len(parent_a)
        assert len(set(child)) == len(child)
        assert set(child) == set(parent_a)


@pytest.mark.parametrize(
    ("start", "end"),
    [
        (0, 1),
        (0, 2),
        (0, 3),
        (1, 2),
        (1, 3),
        (2, 3),
    ],
)
def test_order_crossover_is_valid_for_every_cut_pair(start, end):
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    parent_a = (1, 2, 3, 4)
    parent_b = (4, 1, 3, 2)

    for child in (
        module._order_crossover(parent_a, parent_b, start, end),
        module._order_crossover(parent_b, parent_a, start, end),
    ):
        assert len(child) == len(parent_a)
        assert len(set(child)) == len(child)
        assert set(child) == set(parent_a)


def test_order_crossover_rejects_mismatched_parent_lengths():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")

    with pytest.raises(ValueError, match="same length"):
        module._order_crossover((1, 2, 3), (1, 2), 0, 1)


def test_swap_mutation_swaps_exactly_two_positions_and_keeps_validity():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    route = (1, 2, 3, 4, 5)
    mutated = module._swap_mutation(route, random.Random(7), 1.0)

    changed = [
        index
        for index, (before, after) in enumerate(zip(route, mutated))
        if before != after
    ]
    assert len(changed) == 2
    assert set(mutated) == set(route)
    assert len(mutated) == len(route)
    assert sorted(mutated) == sorted(route)
    assert route == (1, 2, 3, 4, 5)


def test_swap_mutation_with_probability_zero_returns_the_same_route():
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    route = (1, 2, 3, 4, 5)

    assert module._swap_mutation(route, random.Random(7), 0.0) == route


def test_population_replacement_does_not_keep_the_best_route(
    monkeypatch, rectangle_cities, rectangle_matrix
):
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")

    initial_routes = [
        (1, 2, 3),
        (1, 3, 2),
        (2, 1, 3),
        (2, 3, 1),
    ]
    distances = {
        route: route_distance(route, rectangle_cities, rectangle_matrix)
        for route in initial_routes
    }
    best_route = min(initial_routes, key=distances.get)
    worst_route = max(initial_routes, key=distances.get)
    assert best_route != worst_route

    routes = iter(initial_routes)
    monkeypatch.setattr(
        module, "random_route", lambda cities, rng: next(routes)
    )
    monkeypatch.setattr(
        module,
        "_roulette_wheel_selection",
        lambda population, fitnesses, rng: worst_route,
    )

    result = module.genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=4,
        generations=1,
        crossover_probability=0.0,
        mutation_probability=0.0,
        seed=1,
    )

    assert result.evaluations == 8
    assert result.best_route == best_route
    assert result.best_distance == pytest.approx(distances[best_route])

    # The new population contains only the worst route. If elitism had been
    # used, the global best would have been copied into the population and
    # the final current distance would not be the worst distance.
    last = result.history[-1]
    assert last.current_route == worst_route
    assert last.current_distance == pytest.approx(distances[worst_route])
    assert last.best_route == best_route
    assert last.best_distance == pytest.approx(distances[best_route])
    assert result.best_distance < last.current_distance


def test_final_route_is_valid_and_includes_the_return_to_algiers(
    five_cities, five_matrix
):
    result = genetic_algorithm(
        five_cities,
        five_matrix,
        population_size=10,
        generations=5,
        seed=14,
    )

    validate_route(result.best_route, five_cities)
    assert len(result.best_route) == 4
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, five_cities),
        abs=1e-9,
    )

    full_tour = expand_route(result.best_route, five_cities)
    assert full_tour[0].name == "Algiers"
    assert full_tour[-1].name == "Algiers"


def test_same_seed_reproduces_the_same_run(
    rectangle_cities, rectangle_matrix
):
    options = dict(
        population_size=10,
        generations=5,
        crossover_probability=0.8,
        mutation_probability=0.1,
        seed=123,
    )

    first = genetic_algorithm(
        rectangle_cities, rectangle_matrix, **options
    )
    second = genetic_algorithm(
        rectangle_cities, rectangle_matrix, **options
    )

    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.evaluations == second.evaluations
    assert first.generations == second.generations
    assert first.parameters == second.parameters
    assert first.history == second.history


def test_each_individual_is_evaluated_exactly_once(
    monkeypatch, rectangle_cities, rectangle_matrix
):
    module = importlib.import_module("dztsp.algorithms.genetic_algorithm")
    original_route_distance = module.route_distance
    calls = []

    def counting_route_distance(route, cities, matrix):
        route = tuple(route)
        calls.append(route)
        return original_route_distance(route, cities, matrix)

    monkeypatch.setattr(module, "route_distance", counting_route_distance)

    result = module.genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=7,
        generations=3,
        seed=15,
    )

    assert len(calls) == result.evaluations
    assert len(result.history) == 3 + 1
    assert {
        snapshot.current_route for snapshot in result.history
    } <= set(calls)


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_population_size_is_rejected(
    rectangle_cities, rectangle_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="population_size must be a positive integer"
    ):
        genetic_algorithm(
            rectangle_cities,
            rectangle_matrix,
            population_size=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_generation_count_is_rejected(
    rectangle_cities, rectangle_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="generations must be a positive integer"
    ):
        genetic_algorithm(
            rectangle_cities,
            rectangle_matrix,
            generations=invalid_value,
        )


@pytest.mark.parametrize(
    "invalid_value",
    [-0.1, 1.1, float("inf"), float("nan"), True, "0.5", None],
)
@pytest.mark.parametrize(
    "parameter_name", ["crossover_probability", "mutation_probability"]
)
def test_invalid_probabilities_are_rejected(
    rectangle_cities, rectangle_matrix, parameter_name, invalid_value
):
    with pytest.raises(
        ValueError,
        match=f"{parameter_name} must be a number between 0 and 1",
    ):
        genetic_algorithm(
            rectangle_cities,
            rectangle_matrix,
            population_size=4,
            generations=1,
            **{parameter_name: invalid_value},
        )


@pytest.mark.parametrize(
    "invalid_value", [0, -1, 2.5, "10", None, True]
)
def test_invalid_progress_interval_is_rejected(
    rectangle_cities, rectangle_matrix, invalid_value
):
    with pytest.raises(
        ValueError, match="progress_interval must be a positive integer"
    ):
        genetic_algorithm(
            rectangle_cities,
            rectangle_matrix,
            population_size=4,
            generations=1,
            progress_interval=invalid_value,
        )


def test_zero_probabilities_are_allowed(rectangle_cities, rectangle_matrix):
    result = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=4,
        generations=2,
        crossover_probability=0.0,
        mutation_probability=0.0,
        seed=16,
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.evaluations == 12


def test_full_probabilities_are_allowed(rectangle_cities, rectangle_matrix):
    result = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=4,
        generations=2,
        crossover_probability=1.0,
        mutation_probability=1.0,
        seed=17,
    )

    validate_route(result.best_route, rectangle_cities)
    assert result.evaluations == 12


@pytest.mark.parametrize(
    ("interval", "expected_evaluations"),
    [
        (1, [6, 12, 18, 24]),
        (2, [6, 18, 24]),
        (100, [6, 24]),
    ],
)
def test_progress_callback_batches_and_always_reports_the_final_evaluation(
    rectangle_cities,
    rectangle_matrix,
    interval,
    expected_evaluations,
):
    updates = []

    result = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=6,
        generations=3,
        seed=18,
        progress_interval=interval,
        progress_callback=updates.append,
    )

    assert result.evaluations == 24
    assert [snapshot.evaluation for snapshot in updates] == expected_evaluations
    assert updates[-1] == result.history[-1]
    assert updates[-1].evaluation == result.evaluations


def test_callback_exceptions_propagate(
    rectangle_cities, rectangle_matrix
):
    def failing_callback(snapshot):
        raise RuntimeError("callback failed")

    with pytest.raises(RuntimeError, match="callback failed"):
        genetic_algorithm(
            rectangle_cities,
            rectangle_matrix,
            population_size=4,
            generations=1,
            progress_callback=failing_callback,
        )


def test_callback_does_not_change_search_decisions(
    rectangle_cities, rectangle_matrix
):
    options = dict(
        population_size=8,
        generations=4,
        seed=19,
    )
    baseline = genetic_algorithm(
        rectangle_cities, rectangle_matrix, **options
    )
    updates = []
    with_callback = genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        progress_interval=3,
        progress_callback=updates.append,
        **options,
    )

    assert updates
    assert with_callback.best_route == baseline.best_route
    assert with_callback.best_distance == baseline.best_distance
    assert with_callback.history == baseline.history


def test_does_not_modify_the_global_random_state(
    rectangle_cities, rectangle_matrix
):
    random.seed(12345)
    state_before = random.getstate()

    genetic_algorithm(
        rectangle_cities,
        rectangle_matrix,
        population_size=6,
        generations=2,
        seed=42,
    )

    assert random.getstate() == state_before


def test_genetic_algorithm_on_the_real_dataset(cities, distance_matrix):
    result = genetic_algorithm(
        cities,
        distance_matrix,
        population_size=12,
        generations=6,
        seed=2026,
    )

    validate_route(result.best_route, cities)
    assert len(result.best_route) == 19
    assert result.evaluations == 12 * (6 + 1)
    assert len(result.history) == 6 + 1
    assert result.history[-1].evaluation == result.evaluations
    assert result.generations == 6
    assert result.best_distance == pytest.approx(
        _independent_closed_distance(result.best_route, cities), abs=1e-9
    )

    initial_best = result.history[0].current_distance
    assert result.history[0].best_distance == pytest.approx(initial_best)
    assert result.best_distance <= initial_best
