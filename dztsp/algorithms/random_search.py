"""Random Search for the closed-tour Traveling Salesman Problem."""

from __future__ import annotations

import math
import random
import time
from collections.abc import Callable, Sequence
from numbers import Integral

import numpy as np

from ..data_loader import City
from ..route import random_route, route_distance
from .results import SearchProgress, SearchResult


def random_search(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    max_iterations: int,
    *,
    seed: int | None = None,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    """Run Random Search for exactly *max_iterations* route evaluations.

    Each iteration generates one random valid route, evaluates its complete
    closed-tour distance, and keeps it only if it is strictly shorter than the
    best route found so far.

    Args:
        cities: All cities, including Algiers.
        distance_matrix: Precomputed distances indexed by city IDs.
        max_iterations: Positive number of routes to evaluate.
        seed: Optional seed for a local random number generator. Using the same
            seed, cities, and iteration count produces the same search.
        progress_interval: Report progress every N evaluations. The final
            evaluation is always reported.
        progress_callback: Optional function receiving an immutable progress
            snapshot. It is not required to run the algorithm.

    Returns:
        A :class:`SearchResult` with the best route, convergence history, and
        execution details.
    """
    max_iterations = _require_positive_integer(max_iterations, "max_iterations")
    progress_interval = _require_positive_integer(
        progress_interval, "progress_interval"
    )

    rng = random.Random(seed)
    history: list[SearchProgress] = []
    best_route: tuple[int, ...] | None = None
    best_distance = math.inf

    started_at = time.perf_counter()

    for evaluation in range(1, max_iterations + 1):
        route = random_route(cities, rng)
        distance = route_distance(route, cities, distance_matrix)

        if distance < best_distance:
            best_distance = distance
            best_route = route

        # The first evaluation always replaces infinity, so the best route exists.
        assert best_route is not None

        progress = SearchProgress(
            evaluation=evaluation,
            current_route=route,
            current_distance=distance,
            best_route=best_route,
            best_distance=best_distance,
        )
        history.append(progress)

        if progress_callback is not None and (
            evaluation % progress_interval == 0 or evaluation == max_iterations
        ):
            progress_callback(progress)

    elapsed_seconds = time.perf_counter() - started_at

    assert best_route is not None
    return SearchResult(
        algorithm_name="Random Search",
        best_route=best_route,
        best_distance=best_distance,
        evaluations=max_iterations,
        history=tuple(history),
        elapsed_seconds=elapsed_seconds,
        seed=seed,
    )


def _require_positive_integer(value: object, name: str) -> int:
    """Return *value* as an int, or raise ValueError if it is not positive."""
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f"{name} must be a positive integer; got {value!r}.")
    return int(value)
