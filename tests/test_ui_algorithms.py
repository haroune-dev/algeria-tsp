"""Tests for the dashboard algorithm registry and parameter handling."""

from __future__ import annotations

import math

import pytest

from dztsp import City, build_distance_matrix, load_cities
from dztsp_ui.algorithms import (
    ALGORITHM_SPECS,
    REPRODUCIBLE_SEED,
    SPECS_BY_KEY,
    build_algorithm_kwargs,
    estimated_total_evaluations,
    parse_seed,
    progress_interval_for,
    seed_for_mode,
)

CITIES = load_cities()
MATRIX = build_distance_matrix(CITIES)
CITY_COUNT = len(CITIES)


def test_registry_contains_all_six_algorithms():
    assert len(ALGORITHM_SPECS) == 6
    keys = [spec.key for spec in ALGORITHM_SPECS]
    assert keys == [
        "random_search",
        "local_search",
        "hill_climbing",
        "simulated_annealing",
        "tabu_search",
        "genetic_algorithm",
    ]


def test_algorithm_names_are_distinct_and_human_readable():
    names = [spec.name for spec in ALGORITHM_SPECS]
    assert len(set(names)) == len(names)
    assert "Genetic Algorithm" in names
    assert "Tabu Search" in names


def test_each_spec_points_to_the_real_algorithm_function():
    from dztsp import (
        genetic_algorithm,
        hill_climbing,
        local_search,
        random_search,
        simulated_annealing,
        tabu_search,
    )

    runners = {
        "random_search": random_search,
        "local_search": local_search,
        "hill_climbing": hill_climbing,
        "simulated_annealing": simulated_annealing,
        "tabu_search": tabu_search,
        "genetic_algorithm": genetic_algorithm,
    }
    for key, expected in runners.items():
        assert SPECS_BY_KEY[key].runner is expected


def test_genetic_algorithm_defaults_match_the_implementation():
    spec = SPECS_BY_KEY["genetic_algorithm"]
    defaults = {p.key: p.default for p in spec.parameters}
    assert defaults == {
        "population_size": 50,
        "generations": 100,
        "crossover_probability": 0.8,
        "mutation_probability": 0.1,
    }


def test_random_search_default_iteration_count():
    spec = SPECS_BY_KEY["random_search"]
    assert spec.parameters[0].default == 500


def test_local_search_and_hill_climbing_have_no_algorithm_parameters():
    assert SPECS_BY_KEY["local_search"].parameters == ()
    assert SPECS_BY_KEY["hill_climbing"].parameters == ()


def test_build_kwargs_random_search_parses_seed():
    spec = SPECS_BY_KEY["random_search"]
    kwargs = build_algorithm_kwargs(spec, {"max_iterations": 25, "seed": "42"}, CITY_COUNT)
    assert kwargs["max_iterations"] == 25
    assert kwargs["seed"] == 42
    assert "progress_interval" in kwargs


def test_build_kwargs_seed_blank_becomes_none():
    spec = SPECS_BY_KEY["random_search"]
    kwargs = build_algorithm_kwargs(spec, {"max_iterations": 25, "seed": None}, CITY_COUNT)
    assert kwargs["seed"] is None
    kwargs = build_algorithm_kwargs(spec, {"max_iterations": 25, "seed": ""}, CITY_COUNT)
    assert kwargs["seed"] is None


def test_build_kwargs_rejects_invalid_population_size():
    spec = SPECS_BY_KEY["genetic_algorithm"]
    with pytest.raises(ValueError):
        build_algorithm_kwargs(
            spec,
            {
                "population_size": 0,
                "generations": 2,
                "crossover_probability": 0.8,
                "mutation_probability": 0.1,
                "seed": None,
            },
            CITY_COUNT,
        )


def test_build_kwargs_rejects_probability_above_one():
    spec = SPECS_BY_KEY["genetic_algorithm"]
    with pytest.raises(ValueError):
        build_algorithm_kwargs(
            spec,
            {
                "population_size": 4,
                "generations": 2,
                "crossover_probability": 1.5,
                "mutation_probability": 0.1,
                "seed": None,
            },
            CITY_COUNT,
        )


def test_build_kwargs_rejects_sa_temperature_order():
    spec = SPECS_BY_KEY["simulated_annealing"]
    with pytest.raises(ValueError):
        build_algorithm_kwargs(
            spec,
            {
                "initial_temperature": 1.0,
                "cooling_rate": 0.95,
                "minimum_temperature": 2.0,
                "iterations_per_temperature": 3,
                "seed": None,
            },
            CITY_COUNT,
        )


def test_build_kwargs_accepts_typed_simulated_annealing_values():
    spec = SPECS_BY_KEY["simulated_annealing"]
    kwargs = build_algorithm_kwargs(
        spec,
        {
            "initial_temperature": 200.0,
            "cooling_rate": 0.9,
            "minimum_temperature": 0.05,
            "iterations_per_temperature": 20,
            "seed": None,
        },
        CITY_COUNT,
    )
    assert kwargs["initial_temperature"] == 200.0
    assert kwargs["cooling_rate"] == 0.9
    assert kwargs["minimum_temperature"] == 0.05
    assert kwargs["stagnation_fraction"] == 0.25


def test_simulated_annealing_hides_stagnation_fraction_and_uses_quarter_budget():
    spec = SPECS_BY_KEY["simulated_annealing"]
    assert "stagnation_fraction" not in [p.key for p in spec.parameters]
    kwargs = build_algorithm_kwargs(spec, {}, CITY_COUNT)
    assert kwargs["stagnation_fraction"] == 0.25


def test_build_kwargs_accepts_probabilities_off_the_old_step_grid():
    spec = SPECS_BY_KEY["genetic_algorithm"]
    kwargs = build_algorithm_kwargs(
        spec,
        {
            "population_size": 50,
            "generations": 100,
            "crossover_probability": 0.83,
            "mutation_probability": 0.17,
            "seed": None,
        },
        CITY_COUNT,
    )
    assert kwargs["crossover_probability"] == 0.83
    assert kwargs["mutation_probability"] == 0.17


def test_progress_interval_for_genetic_algorithm_is_one_by_default():
    spec = SPECS_BY_KEY["genetic_algorithm"]
    values = {
        "population_size": 50,
        "generations": 100,
        "crossover_probability": 0.8,
        "mutation_probability": 0.1,
    }
    assert progress_interval_for(spec, values, CITY_COUNT) == 1


def test_progress_interval_for_tabu_is_greater_than_one():
    spec = SPECS_BY_KEY["tabu_search"]
    values = {"max_iterations": 100, "tabu_tenure": 7}
    interval = progress_interval_for(spec, values, CITY_COUNT)
    assert interval > 1
    assert interval <= 200


def test_build_kwargs_requests_improvement_snapshots_for_all_but_ga():
    for key in (
        "random_search",
        "local_search",
        "hill_climbing",
        "simulated_annealing",
        "tabu_search",
    ):
        kwargs = build_algorithm_kwargs(SPECS_BY_KEY[key], {}, CITY_COUNT)
        assert kwargs["report_improvements"] is True

    kwargs = build_algorithm_kwargs(
        SPECS_BY_KEY["genetic_algorithm"], {}, CITY_COUNT
    )
    assert "report_improvements" not in kwargs


def test_estimated_total_evaluations_formulas():
    spec = SPECS_BY_KEY["genetic_algorithm"]
    values = {
        "population_size": 8,
        "generations": 3,
        "crossover_probability": 0.8,
        "mutation_probability": 0.1,
    }
    assert estimated_total_evaluations(spec, values, CITY_COUNT) == 32

    spec = SPECS_BY_KEY["random_search"]
    assert estimated_total_evaluations(spec, {"max_iterations": 40}, CITY_COUNT) == 40


def test_seed_for_mode_maps_the_two_interface_choices():
    assert seed_for_mode("different") is None
    assert seed_for_mode("same") == REPRODUCIBLE_SEED
    assert seed_for_mode(None) is None
    assert seed_for_mode(7) == 7


def test_build_kwargs_reads_the_randomness_mode():
    spec = SPECS_BY_KEY["random_search"]
    kwargs = build_algorithm_kwargs(
        spec, {"max_iterations": 25, "seed_mode": "same"}, CITY_COUNT
    )
    assert kwargs["seed"] == REPRODUCIBLE_SEED
    kwargs = build_algorithm_kwargs(
        spec, {"max_iterations": 25, "seed_mode": "different"}, CITY_COUNT
    )
    assert kwargs["seed"] is None


def test_parse_seed_handles_strings_and_floats():
    assert parse_seed(None) is None
    assert parse_seed("") is None
    assert parse_seed("42") == 42
    assert parse_seed(7.0) == 7
    with pytest.raises(ValueError):
        parse_seed("abc")
    with pytest.raises(ValueError):
        parse_seed(3.5)


def test_build_kwargs_rejects_missing_required_value():
    spec = SPECS_BY_KEY["random_search"]
    with pytest.raises(ValueError):
        build_algorithm_kwargs(spec, {"max_iterations": None, "seed": None}, CITY_COUNT)
