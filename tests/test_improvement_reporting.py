"""Tests for reporting a progress snapshot at every real improvement."""

from __future__ import annotations

import pytest

from dztsp import City, build_distance_matrix
from dztsp.algorithms.hill_climbing import hill_climbing
from dztsp.algorithms.local_search import local_search
from dztsp.algorithms.random_search import random_search
from dztsp.algorithms.simulated_annealing import simulated_annealing
from dztsp.algorithms.tabu_search import tabu_search

CITIES = [
    City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
    City(1, "North", 0.0, 10.0, 0.0, 0.0),
    City(2, "East", 10.0, 0.0, 0.0, 0.0),
    City(3, "South", 0.0, -10.0, 0.0, 0.0),
    City(4, "West", -10.0, 0.0, 0.0, 0.0),
]
MATRIX = build_distance_matrix(CITIES)


RUNNERS = {
    "random_search": lambda callback: random_search(
        CITIES,
        MATRIX,
        30,
        seed=3,
        progress_interval=10,
        report_improvements=True,
        progress_callback=callback,
    ),
    "local_search": lambda callback: local_search(
        CITIES,
        MATRIX,
        seed=3,
        progress_interval=10,
        report_improvements=True,
        progress_callback=callback,
    ),
    "hill_climbing": lambda callback: hill_climbing(
        CITIES,
        MATRIX,
        seed=3,
        progress_interval=10,
        report_improvements=True,
        progress_callback=callback,
    ),
    "simulated_annealing": lambda callback: simulated_annealing(
        CITIES,
        MATRIX,
        seed=3,
        initial_temperature=1.0,
        minimum_temperature=0.1,
        cooling_rate=0.9,
        iterations_per_temperature=5,
        progress_interval=10,
        report_improvements=True,
        progress_callback=callback,
    ),
    "tabu_search": lambda callback: tabu_search(
        CITIES,
        MATRIX,
        seed=3,
        max_iterations=3,
        tabu_tenure=2,
        progress_interval=10,
        report_improvements=True,
        progress_callback=callback,
    ),
}


def _improvement_evaluations(result):
    return [
        snapshot.evaluation
        for index, snapshot in enumerate(result.history)
        if index == 0
        or snapshot.best_distance < result.history[index - 1].best_distance
    ]


@pytest.mark.parametrize("runner", RUNNERS)
def test_every_best_distance_change_is_reported(runner):
    updates = []

    result = RUNNERS[runner](updates.append)

    reported = [snapshot.evaluation for snapshot in updates]
    assert set(_improvement_evaluations(result)) <= set(reported)
    assert len(reported) == len(set(reported))
    assert updates[-1].evaluation == result.evaluations
