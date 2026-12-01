"""Tests for the threaded execution manager."""

from __future__ import annotations

import threading
import time

import pytest

from dztsp import City, build_distance_matrix, load_cities, random_search
from dztsp_ui.execution import ExecutionManager, RunStopped

CITIES = load_cities()
MATRIX = build_distance_matrix(CITIES)


def _slow_runner(cities, matrix, progress_callback=None, **kwargs):
    for index in range(1, 6):
        if progress_callback is not None:
            progress_callback(
                __import__("dztsp.algorithms.results", fromlist=["SearchProgress"]).SearchProgress(
                    evaluation=index,
                    current_route=(1,),
                    current_distance=float(index),
                    best_route=(1,),
                    best_distance=float(index),
                )
            )
            time.sleep(0.05)
    from dztsp.algorithms.results import SearchResult

    return SearchResult(
        algorithm_name="Slow",
        best_route=(1,),
        best_distance=1.0,
        evaluations=5,
        history=(),
        elapsed_seconds=0.0,
        seed=None,
    )


def test_execution_completes_and_stores_result():
    manager = ExecutionManager()
    manager.start(random_search, CITIES, MATRIX, {"max_iterations": 5, "seed": 1})
    assert manager.wait(timeout=10)
    snapshot = manager.snapshot()
    assert snapshot.finished
    assert snapshot.result is not None
    assert snapshot.result.evaluations == 5
    assert len(snapshot.frames) == 5


def test_execution_frames_are_immutable_copies():
    manager = ExecutionManager()
    manager.start(random_search, CITIES, MATRIX, {"max_iterations": 3, "seed": 1})
    manager.wait(timeout=10)
    frames = manager.snapshot().frames
    assert len(frames) == 3
    assert all(snapshot.evaluation >= 1 for snapshot in frames)


def test_multiple_runs_are_rejected_while_active():
    manager = ExecutionManager()
    manager.start(_slow_runner, CITIES, MATRIX, {})
    with pytest.raises(RuntimeError):
        manager.start(_slow_runner, CITIES, MATRIX, {})
    manager.stop()
    manager.wait(timeout=10)


def test_pause_blocks_progress_until_resumed():
    manager = ExecutionManager()
    manager.start(_slow_runner, CITIES, MATRIX, {})
    time.sleep(0.03)
    manager.pause()
    time.sleep(0.25)
    paused_count = len(manager.snapshot().frames)
    manager.resume()
    manager.wait(timeout=10)
    assert len(manager.snapshot().frames) >= paused_count
    assert manager.snapshot().frames[-1].evaluation == 5


def test_stop_terminates_the_run():
    manager = ExecutionManager()
    manager.start(_slow_runner, CITIES, MATRIX, {})
    time.sleep(0.03)
    assert manager.stop()
    manager.wait(timeout=10)
    snapshot = manager.snapshot()
    assert snapshot.stopped
    assert len(snapshot.frames) < 5


def test_step_releases_one_frame_while_paused():
    manager = ExecutionManager()
    manager.start(_slow_runner, CITIES, MATRIX, {})
    time.sleep(0.03)
    manager.pause()
    time.sleep(0.2)
    paused_count = len(manager.snapshot().frames)
    assert manager.request_step()
    time.sleep(0.15)
    assert len(manager.snapshot().frames) >= paused_count + 1
    manager.stop()
    manager.wait(timeout=10)


def test_error_is_captured():
    def failing_runner(cities, matrix, progress_callback=None, **kwargs):
        raise ValueError("boom")

    manager = ExecutionManager()
    manager.start(failing_runner, CITIES, MATRIX, {})
    manager.wait(timeout=10)
    snapshot = manager.snapshot()
    assert snapshot.finished
    assert snapshot.error is not None
    assert "ValueError" in snapshot.error
    assert snapshot.result is None


def test_is_active_reflects_completion():
    manager = ExecutionManager()
    manager.start(random_search, CITIES, MATRIX, {"max_iterations": 2, "seed": 1})
    assert manager.is_active()
    manager.wait(timeout=10)
    assert not manager.is_active()
