"""Dashboard state machine and playback logic.

The worker executes an algorithm as fast as it can. This controller decouples
that computation from the visual playback rate: it advances through real
progress snapshots at the selected speed and derives every statistic from
those snapshots or from the final :class:`SearchResult`.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping, Sequence

import numpy as np

from dztsp.algorithms.results import SearchProgress, SearchResult
from dztsp.data_loader import City

from .algorithms import (
    ALGORITHM_SPECS,
    SPECS_BY_KEY,
    AlgorithmSpec,
    build_algorithm_kwargs,
    estimated_total_evaluations,
    parameter_defaults,
)
from .execution import ExecutionManager, ExecutionSnapshot


class UiStatus(str, Enum):
    IDLE = "Idle"
    RUNNING = "Running"
    PAUSED = "Paused"
    COMPLETED = "Completed"
    STOPPED = "Stopped"
    ERROR = "Error"


# Playback speed is a target duration for the whole run, not a fixed delay
# per frame. A run with more recorded frames therefore stays at a similar
# wall-clock length instead of becoming an endless slideshow.
SPEED_DURATIONS: dict[str, float] = {
    "Slow": 20.0,
    "Normal": 10.0,
    "Fast": 5.0,
    "Instant": 0.0,
}
DEFAULT_SPEED = "Normal"

# The Dash interval is 40 ms. Keep one visual step per tick at the fastest
# setting, and never spend more than half a second on a single step.
MIN_FRAME_INTERVAL = 0.04
MAX_FRAME_INTERVAL = 0.5
DEFAULT_ESTIMATED_FRAMES = 180


@dataclass(frozen=True)
class DashboardView:
    """Everything the layout needs for one rendered dashboard state."""

    status: UiStatus
    algorithm_key: str
    algorithm_name: str
    progress: SearchProgress | None
    generation: int | None
    total_generations: int | None
    evaluations: int
    current_distance: float | None
    best_distance: float | None
    elapsed_seconds: float
    progress_fraction: float | None
    frame_count: int
    playhead: int
    result: SearchResult | None
    error: str | None
    parameters: dict[str, int | float | None]
    speed: str
    stopped: bool
    result_algorithm_name: str | None = None


class DashboardController:
    """Own one dashboard session and its single active run."""

    def __init__(
        self,
        cities: Sequence[City],
        distance_matrix: np.ndarray,
        specs: Sequence[AlgorithmSpec] = ALGORITHM_SPECS,
    ) -> None:
        self.cities = list(cities)
        self.distance_matrix = distance_matrix
        self.specs = tuple(specs)
        self.specs_by_key = {spec.key: spec for spec in self.specs}
        if not self.specs:
            raise ValueError("At least one algorithm specification is required.")

        self.execution = ExecutionManager()
        self.status = UiStatus.IDLE
        self.algorithm_key = self.specs[0].key
        self.speed = DEFAULT_SPEED
        self.playhead = 0
        self._estimated_frames = DEFAULT_ESTIMATED_FRAMES
        self._last_advance_at = time.monotonic()
        self._run_settings: dict[str, int | float | None] = {
            **parameter_defaults(self.specs[0]),
            "seed": None,
        }
        self._paused_seconds = 0.0
        self._pause_started_at: float | None = None

    @property
    def spec(self) -> AlgorithmSpec:
        return self.specs_by_key[self.algorithm_key]

    def start_run(
        self,
        algorithm_key: str,
        raw_values: Mapping[str, Any],
    ) -> dict[str, Any]:
        """Validate settings and start a new run.

        Raises:
            ValueError: for invalid parameter values.
            RuntimeError: when a run is already active.
        """
        if self.status in (UiStatus.RUNNING, UiStatus.PAUSED):
            raise RuntimeError(
                "A run is already active. Stop it before starting another."
            )
        if algorithm_key not in self.specs_by_key:
            raise ValueError(f"Unknown algorithm: {algorithm_key!r}.")

        spec = self.specs_by_key[algorithm_key]
        kwargs = build_algorithm_kwargs(spec, raw_values, len(self.cities))

        self.execution.start(
            spec.runner,
            self.cities,
            self.distance_matrix,
            kwargs,
        )

        self.algorithm_key = algorithm_key
        self.status = UiStatus.RUNNING
        self.playhead = 0
        self._estimated_frames = _estimate_frame_count(
            spec, kwargs, len(self.cities)
        )
        self._last_advance_at = time.monotonic()
        self._paused_seconds = 0.0
        self._pause_started_at = None
        self._run_settings = {
            **{
                parameter.key: kwargs[parameter.key]
                for parameter in spec.parameters
            },
            "seed": kwargs["seed"],
        }
        return kwargs

    def set_speed(self, speed: str) -> None:
        """Change visual playback speed without touching the algorithm."""
        if speed not in SPEED_DURATIONS:
            raise ValueError(f"Unknown visualization speed: {speed!r}.")
        self.speed = speed
        self._last_advance_at = time.monotonic()

    def _frame_interval(self) -> float:
        """Seconds between two played frames at the selected speed."""
        duration = SPEED_DURATIONS[self.speed]
        if duration <= 0.0:
            return 0.0
        frames = max(1, self._estimated_frames)
        return max(
            MIN_FRAME_INTERVAL,
            min(MAX_FRAME_INTERVAL, duration / frames),
        )

    def pause(self) -> bool:
        if self.status is not UiStatus.RUNNING:
            return False
        self.status = UiStatus.PAUSED
        self.execution.pause()
        self._pause_started_at = time.monotonic()
        return True

    def resume(self) -> bool:
        if self.status is not UiStatus.PAUSED:
            return False
        if self._pause_started_at is not None:
            self._paused_seconds += time.monotonic() - self._pause_started_at
            self._pause_started_at = None
        self.status = UiStatus.RUNNING
        self.execution.resume()
        self._last_advance_at = time.monotonic()
        return True

    def stop(self) -> bool:
        if self.status not in (UiStatus.RUNNING, UiStatus.PAUSED):
            return False
        if self._pause_started_at is not None:
            self._paused_seconds += time.monotonic() - self._pause_started_at
            self._pause_started_at = None
        self.execution.stop()
        self.status = UiStatus.STOPPED
        return True

    def step(self) -> bool:
        """Advance exactly one real progress snapshot while paused."""
        if self.status is not UiStatus.PAUSED:
            return False

        snapshot = self.execution.snapshot()
        if self.playhead < len(snapshot.frames):
            self.playhead += 1
            return True

        if snapshot.finished:
            self._finalize(snapshot)
            return True
        return self.execution.request_step()

    def tick(self, now: float | None = None) -> bool:
        """Advance visual playback and finalize the run when caught up.

        Returns:
            ``True`` when the displayed state changed.
        """
        if self.status is not UiStatus.RUNNING:
            return False

        snapshot = self.execution.snapshot()
        if snapshot.error is not None:
            self.status = UiStatus.ERROR
            return True

        frame_count = len(snapshot.frames)
        interval = self._frame_interval()

        if interval <= 0.0:
            target = frame_count
        else:
            current_time = time.monotonic() if now is None else now
            elapsed = current_time - self._last_advance_at
            if elapsed < interval:
                if snapshot.finished and self.playhead >= frame_count:
                    self._finalize(snapshot)
                    return True
                return False

            steps = min(60, int(elapsed // interval))
            self._last_advance_at += steps * interval
            target = min(frame_count, self.playhead + steps)

        if target != self.playhead:
            self.playhead = target
        elif not (snapshot.finished and self.playhead >= frame_count):
            return False

        if snapshot.finished and self.playhead >= frame_count:
            self._finalize(snapshot)
        return True

    def _finalize(self, snapshot: ExecutionSnapshot) -> None:
        if snapshot.error is not None:
            self.status = UiStatus.ERROR
        elif snapshot.stopped:
            self.status = UiStatus.STOPPED
        elif snapshot.result is not None:
            self.status = UiStatus.COMPLETED
        else:
            self.status = UiStatus.ERROR

    def view(self) -> DashboardView:
        """Build a read-only view of the current session."""
        snapshot = self.execution.snapshot()
        spec = self.spec
        played = snapshot.frames[: self.playhead]
        progress = played[-1] if played else None
        result = snapshot.result if self.status is UiStatus.COMPLETED else None

        evaluations = progress.evaluation if progress is not None else 0
        current_distance = (
            progress.current_distance if progress is not None else None
        )
        best_distance = (
            progress.best_distance if progress is not None else None
        )
        generation: int | None = None
        total_generations: int | None = None

        if spec.progress_unit == "generation":
            total_generations = int(self._run_settings.get("generations", 0))
            population_size = int(
                self._run_settings.get("population_size", 1)
            )
            if result is not None:
                generation = result.generations
            elif progress is not None and population_size > 0:
                generation = max(
                    0, progress.evaluation // population_size - 1
                )

        if result is not None:
            evaluations = result.evaluations
            best_distance = result.best_distance

        elapsed = snapshot.elapsed_seconds()

        return DashboardView(
            status=self.status,
            algorithm_key=self.algorithm_key,
            algorithm_name=spec.name,
            progress=progress,
            generation=generation,
            total_generations=total_generations,
            evaluations=evaluations,
            current_distance=current_distance,
            best_distance=best_distance,
            elapsed_seconds=elapsed,
            progress_fraction=self._progress_fraction(
                spec, result, progress, evaluations
            ),
            frame_count=len(snapshot.frames),
            playhead=self.playhead,
            result=result,
            error=snapshot.error,
            parameters=dict(self._run_settings),
            speed=self.speed,
            stopped=snapshot.stopped,
            result_algorithm_name=(
                result.algorithm_name if result is not None else None
            ),
        )

    def _progress_fraction(
        self,
        spec: AlgorithmSpec,
        result: SearchResult | None,
        progress: SearchProgress | None,
        evaluations: int,
    ) -> float | None:
        if result is not None and self.status is UiStatus.COMPLETED:
            return 1.0

        if spec.progress_unit == "generation":
            total = int(self._run_settings.get("generations", 0))
            if total <= 0 or progress is None:
                return 0.0
            population_size = int(
                self._run_settings.get("population_size", 1)
            )
            generation = max(
                0, progress.evaluation // max(1, population_size) - 1
            )
            return min(1.0, generation / total)

        estimate = estimated_total_evaluations(
            spec, self._run_settings, len(self.cities)
        )
        if estimate is None or estimate <= 0:
            return None
        return min(1.0, evaluations / estimate)

    def display_routes(
        self, view: DashboardView
    ) -> tuple[tuple[int, ...] | None, tuple[int, ...] | None]:
        """Return ``(current_route, best_route)`` for the route figure."""
        if view.status is UiStatus.COMPLETED and view.result is not None:
            return view.result.best_route, None
        if view.progress is None:
            return None, None
        return view.progress.current_route, view.progress.best_route

    def history_for_display(self) -> tuple[SearchProgress, ...]:
        """Return the convergence history that has been visually played back."""
        snapshot = self.execution.snapshot()
        if (
            self.status is UiStatus.COMPLETED
            and snapshot.result is not None
        ):
            return snapshot.result.history
        return tuple(snapshot.frames[: self.playhead])

    def reset_view(self) -> None:
        """Clear the current session back to Idle (used by tests and reloads)."""
        self.execution = ExecutionManager()
        self.status = UiStatus.IDLE
        self.playhead = 0
        self._estimated_frames = DEFAULT_ESTIMATED_FRAMES
        self._paused_seconds = 0.0
        self._pause_started_at = None
        self._run_settings = {
            **parameter_defaults(self.spec),
            "seed": None,
        }


def _estimate_frame_count(
    spec: AlgorithmSpec,
    values: Mapping[str, int | float | None],
    city_count: int,
) -> int:
    """Estimate how many progress frames the run will produce.

    The estimate only drives the playback interval; it never changes the
    algorithm. It is clamped by ``MIN_FRAME_INTERVAL``/``MAX_FRAME_INTERVAL``
    when the real frame count differs.
    """
    if spec.progress_unit == "generation":
        return max(1, int(values.get("generations", 0)) + 1)
    total = estimated_total_evaluations(spec, values, city_count)
    if total is None:
        return DEFAULT_ESTIMATED_FRAMES
    interval = max(1, int(values.get("progress_interval", 1)))
    return max(1, math.ceil(total / interval))
