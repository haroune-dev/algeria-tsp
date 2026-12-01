"""Background execution of one search algorithm at a time.

The search functions are synchronous. A daemon worker thread runs the chosen
algorithm while progress callbacks append immutable snapshots to a shared
buffer. Pause, resume, single-step, and stop are enforced at those progress
boundaries, so the Dash request thread is never blocked.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

from dztsp.algorithms.results import SearchProgress, SearchResult
from dztsp.data_loader import City


class RunStopped(Exception):
    """Internal signal used to unwind an algorithm after a stop request."""


@dataclass(frozen=True)
class ExecutionSnapshot:
    """Thread-safe copy of the current execution state."""

    frames: tuple[SearchProgress, ...]
    finished: bool
    result: SearchResult | None
    error: str | None
    stopped: bool
    paused: bool
    started_at: float | None
    finished_at: float | None

    def elapsed_seconds(self, now: float | None = None) -> float:
        if self.started_at is None:
            return 0.0
        end = self.finished_at
        if end is None:
            end = time.perf_counter() if now is None else now
        return max(0.0, end - self.started_at)


class ExecutionManager:
    """Run one algorithm in a worker thread and expose its progress safely."""

    def __init__(self) -> None:
        self._condition = threading.Condition()
        self._thread: threading.Thread | None = None
        self._frames: list[SearchProgress] = []
        self._result: SearchResult | None = None
        self._error: str | None = None
        self._stopped = False
        self._finished = False
        self._paused = False
        self._stop_requested = False
        self._step_credits = 0
        self._started_at: float | None = None
        self._finished_at: float | None = None

    def start(
        self,
        runner: Callable[..., SearchResult],
        cities: Sequence[City],
        distance_matrix: np.ndarray,
        kwargs: Mapping[str, Any],
    ) -> None:
        """Start *runner* with *kwargs* in a daemon thread.

        Raises:
            RuntimeError: if a run is already active.
        """
        with self._condition:
            if self._thread is not None and not self._finished:
                raise RuntimeError(
                    "A run is already active. Stop it before starting another."
                )

            self._frames = []
            self._result = None
            self._error = None
            self._stopped = False
            self._finished = False
            self._paused = False
            self._stop_requested = False
            self._step_credits = 0
            self._started_at = time.perf_counter()
            self._finished_at = None

            self._thread = threading.Thread(
                target=self._run,
                args=(runner, cities, distance_matrix, dict(kwargs)),
                name="dztsp-search-worker",
                daemon=True,
            )
            self._thread.start()

    def is_active(self) -> bool:
        """Return ``True`` while the worker has not finished."""
        with self._condition:
            return self._thread is not None and not self._finished

    def pause(self) -> bool:
        """Pause the worker at its next progress snapshot."""
        with self._condition:
            if self._thread is None or self._finished:
                return False
            self._paused = True
            self._condition.notify_all()
            return True

    def resume(self) -> bool:
        """Release a paused worker."""
        with self._condition:
            if not self._paused:
                return False
            self._paused = False
            self._condition.notify_all()
            return True

    def request_step(self) -> bool:
        """Allow exactly one more progress snapshot while paused."""
        with self._condition:
            if self._thread is None or self._finished or not self._paused:
                return False
            self._step_credits += 1
            self._condition.notify_all()
            return True

    def stop(self) -> bool:
        """Ask the worker to unwind at its next progress snapshot."""
        with self._condition:
            if self._thread is None or self._finished:
                return False
            self._stop_requested = True
            self._paused = False
            self._condition.notify_all()
            return True

    def wait(self, timeout: float | None = None) -> bool:
        """Wait for the worker to finish; return whether it did."""
        with self._condition:
            return self._condition.wait_for(
                lambda: self._finished, timeout=timeout
            )

    def snapshot(self) -> ExecutionSnapshot:
        """Return a consistent copy of the current run state."""
        with self._condition:
            return ExecutionSnapshot(
                frames=tuple(self._frames),
                finished=self._finished,
                result=self._result,
                error=self._error,
                stopped=self._stopped or self._stop_requested,
                paused=self._paused,
                started_at=self._started_at,
                finished_at=self._finished_at,
            )

    def _run(
        self,
        runner: Callable[..., SearchResult],
        cities: Sequence[City],
        distance_matrix: np.ndarray,
        kwargs: dict[str, Any],
    ) -> None:
        try:
            result = runner(
                cities,
                distance_matrix,
                progress_callback=self._record_progress,
                **kwargs,
            )
        except RunStopped:
            with self._condition:
                self._stopped = True
        except Exception as error:  # Keep the message for the dashboard.
            with self._condition:
                self._error = f"{type(error).__name__}: {error}"
        else:
            with self._condition:
                self._result = result
        finally:
            with self._condition:
                self._finished = True
                self._finished_at = time.perf_counter()
                self._paused = False
                self._condition.notify_all()

    def _record_progress(self, progress: SearchProgress) -> None:
        with self._condition:
            while (
                self._paused
                and not self._stop_requested
                and self._step_credits <= 0
            ):
                self._condition.wait(timeout=0.05)

            if self._stop_requested:
                raise RunStopped

            if self._paused and self._step_credits > 0:
                self._step_credits -= 1

            self._frames.append(progress)
            self._condition.notify_all()
