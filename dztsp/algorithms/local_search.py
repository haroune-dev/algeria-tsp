from __future__ import annotations

import random
import time
from collections.abc import Callable, Sequence
from numbers import Integral

import numpy as np

from ..data_loader import City
from ..route import random_route, route_distance, validate_route
from .neighborhood import swap_neighbors
from .results import SearchProgress, SearchResult


def local_search(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    progress_interval: int = 1,
    report_improvements: bool = False,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    progress_interval = _require_positive_integer(
        progress_interval, "progress_interval"
    )

    rng = random.Random(seed)
    if initial_route is None:
        current_route = random_route(cities, rng)
    else:
        current_route = tuple(initial_route)
        validate_route(current_route, cities)

    history: list[SearchProgress] = []
    evaluations = 0
    last_reported_evaluation = 0
    started_at = time.perf_counter()

    current_distance = route_distance(current_route, cities, distance_matrix)
    evaluations += 1

    progress = SearchProgress(
        evaluation=evaluations,
        current_route=current_route,
        current_distance=current_distance,
        best_route=current_route,
        best_distance=current_distance,
    )
    history.append(progress)
    if progress_callback is not None and (
        evaluations % progress_interval == 0 or report_improvements
    ):
        progress_callback(progress)
        last_reported_evaluation = evaluations

    while True:
        improved = False

        for neighbor in swap_neighbors(current_route):
            neighbor_distance = route_distance(
                neighbor, cities, distance_matrix
            )
            evaluations += 1

            # First improvement: accept immediately and restart from the neighbor.
            if neighbor_distance < current_distance:
                current_route = neighbor
                current_distance = neighbor_distance
                improved = True

            progress = SearchProgress(
                evaluation=evaluations,
                current_route=current_route,
                current_distance=current_distance,
                best_route=current_route,
                best_distance=current_distance,
            )
            history.append(progress)

            if progress_callback is not None and (
                evaluations % progress_interval == 0
                or (report_improvements and improved)
            ):
                progress_callback(progress)
                last_reported_evaluation = evaluations

            if improved:
                break

        if not improved:
            break

    # The final evaluation is reported even when it is not on an interval.
    if (
        progress_callback is not None
        and last_reported_evaluation != evaluations
    ):
        progress_callback(history[-1])

    elapsed_seconds = time.perf_counter() - started_at

    return SearchResult(
        algorithm_name="Local Search (First Improvement)",
        best_route=current_route,
        best_distance=current_distance,
        evaluations=evaluations,
        history=tuple(history),
        elapsed_seconds=elapsed_seconds,
        seed=seed,
    )


def _require_positive_integer(value: object, name: str) -> int:
    """Return *value* as an int, or raise ValueError if it is not positive."""
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f"{name} must be a positive integer; got {value!r}.")
    return int(value)
