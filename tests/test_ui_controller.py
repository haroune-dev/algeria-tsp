"""Tests for the dashboard state machine and playback logic."""

from __future__ import annotations

import time

import pytest

from dztsp import load_cities, build_distance_matrix, random_search, genetic_algorithm
from dztsp_ui.controller import DashboardController, UiStatus
from dztsp_ui.algorithms import SPECS_BY_KEY

CITIES = load_cities()
MATRIX = build_distance_matrix(CITIES)


def _pump(controller, timeout=10.0):
    deadline = time.monotonic() + timeout
    while controller.status in (UiStatus.RUNNING, UiStatus.PAUSED) and time.monotonic() < deadline:
        controller.tick(now=time.monotonic() + 10.0)
        time.sleep(0.01)
    return controller.status


def test_initial_state_is_idle():
    controller = DashboardController(CITIES, MATRIX)
    view = controller.view()
    assert view.status is UiStatus.IDLE
    assert view.result is None
    assert controller.history_for_display() == ()


def test_run_completes_and_result_matches_direct_algorithm():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Instant")
    controller.start_run("random_search", {"max_iterations": 40, "seed": 7})
    _pump(controller)
    view = controller.view()
    assert view.status is UiStatus.COMPLETED
    direct = random_search(CITIES, MATRIX, 40, seed=7)
    assert view.result.best_route == direct.best_route
    assert view.result.best_distance == direct.best_distance
    assert view.result.evaluations == direct.evaluations
    assert len(controller.history_for_display()) == len(direct.history)


def test_same_every_run_mode_repeats_the_identical_search():
    def run(mode):
        controller = DashboardController(CITIES, MATRIX)
        controller.set_speed("Instant")
        controller.start_run(
            "random_search", {"max_iterations": 20, "seed_mode": mode}
        )
        _pump(controller)
        return controller.view().result

    first = run("same")
    second = run("same")
    assert first.seed == second.seed
    assert first.best_route == second.best_route
    assert first.best_distance == second.best_distance
    assert first.history == second.history


def test_different_every_run_mode_leaves_the_seed_open():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Instant")
    controller.start_run(
        "random_search", {"max_iterations": 10, "seed_mode": "different"}
    )
    _pump(controller)
    assert controller.view().result.seed is None


def test_new_run_clears_previous_history():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Instant")
    controller.start_run("random_search", {"max_iterations": 20, "seed": 1})
    _pump(controller)
    assert controller.view().status is UiStatus.COMPLETED
    controller.start_run("random_search", {"max_iterations": 5, "seed": 2})
    assert controller.status is UiStatus.RUNNING
    assert controller.playhead == 0
    assert controller.view().result is None


def test_multiple_simultaneous_runs_are_prevented():
    controller = DashboardController(CITIES, MATRIX)
    controller.start_run("random_search", {"max_iterations": 20, "seed": 1})
    with pytest.raises(RuntimeError):
        controller.start_run("random_search", {"max_iterations": 5, "seed": 2})
    controller.stop()


def test_pause_prevents_playback_and_resume_continues():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Normal")
    controller.start_run("random_search", {"max_iterations": 60, "seed": 1})
    controller.execution.wait(timeout=10)
    controller.tick(now=time.monotonic() + 0.2)
    controller.pause()
    before = controller.playhead
    controller.tick(now=time.monotonic() + 10.0)
    assert controller.playhead == before
    controller.resume()
    controller.tick(now=time.monotonic() + 10.0)
    assert controller.playhead >= before


def test_step_advances_one_frame_while_paused():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Normal")
    controller.start_run("random_search", {"max_iterations": 30, "seed": 1})
    controller.execution.wait(timeout=10)
    controller.tick(now=time.monotonic() + 0.5)
    controller.pause()
    before = controller.playhead
    assert before < len(controller.execution.snapshot().frames)
    assert controller.step() is True
    assert controller.playhead == before + 1


def test_stop_sets_stopped_state():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Fast")
    controller.start_run("random_search", {"max_iterations": 1000, "seed": 1})
    time.sleep(0.05)
    controller.stop()
    assert controller.status is UiStatus.STOPPED


def test_genetic_algorithm_generation_progress_is_handled():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Instant")
    controller.start_run(
        "genetic_algorithm",
        {
            "population_size": 8,
            "generations": 3,
            "crossover_probability": 0.8,
            "mutation_probability": 0.1,
            "seed": 7,
        },
    )
    _pump(controller)
    view = controller.view()
    assert view.status is UiStatus.COMPLETED
    assert view.total_generations == 3
    assert view.generation == 3
    assert view.result.generations == 3
    direct = genetic_algorithm(CITIES, MATRIX, population_size=8, generations=3, seed=7)
    assert view.result.best_route == direct.best_route
    assert view.result.best_distance == direct.best_distance
    assert len(controller.history_for_display()) == 4


def test_speed_does_not_change_algorithm_result():
    def run(speed):
        controller = DashboardController(CITIES, MATRIX)
        controller.set_speed(speed)
        controller.start_run("random_search", {"max_iterations": 30, "seed": 9})
        controller.execution.wait(timeout=10)
        return controller.execution.snapshot().result

    slow_result = run("Slow")
    fast_result = run("Instant")
    assert slow_result.best_route == fast_result.best_route
    assert slow_result.best_distance == fast_result.best_distance
    assert slow_result.evaluations == fast_result.evaluations


def test_display_routes_returns_best_route_on_completion():
    controller = DashboardController(CITIES, MATRIX)
    controller.set_speed("Instant")
    controller.start_run("random_search", {"max_iterations": 10, "seed": 1})
    _pump(controller)
    view = controller.view()
    current, best = controller.display_routes(view)
    assert best is None
    assert current == view.result.best_route
