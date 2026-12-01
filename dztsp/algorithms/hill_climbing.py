"""Hill Climbing using the best-improvement strategy on swap neighbors."""

from __future__ import annotations

import math
import random
import time
from collections.abc import Callable, Sequence
from numbers import Integral

import numpy as np

from ..data_loader import City
from ..route import random_route, route_distance, validate_route
from .neighborhood import swap_neighbors
from .results import SearchProgress, SearchResult


def hill_climbing(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    """Run Hill Climbing with best-improvement (steepest-descent) swap moves.

    The search starts from *initial_route*, or from a reproducible random route
    when it is omitted. Each iteration evaluates the complete swap neighborhood
    of the current route, selects the first neighbor with the smallest distance,
    and accepts it only if it is strictly shorter than the current route. The
    algorithm stops when the complete neighborhood contains no strict
    improvement.

    Args:
        cities: All cities, including Algiers.
        distance_matrix: Precomputed distances indexed by city IDs.
        initial_route: Optional valid route of non-Algiers city IDs. A random
            route is generated when this is ``None``.
        seed: Seed for the local random generator used only when the initial
            route is generated. It is stored in the returned result.
        progress_interval: Report progress every N objective evaluations. The
            final evaluation is always reported.
        progress_callback: Optional function receiving immutable progress
            snapshots. It is not required to run the algorithm.

    Returns:
        A :class:`SearchResult` describing the final local optimum.
    """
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
    best_route = current_route
    best_distance = current_distance
    evaluations += 1

    progress = SearchProgress(
        evaluation=evaluations,
        current_route=current_route,
        current_distance=current_distance,
        best_route=best_route,
        best_distance=best_distance,
    )
    history.append(progress)
    if progress_callback is not None and evaluations % progress_interval == 0:
        progress_callback(progress)
        last_reported_evaluation = evaluations

    while True:
        best_neighbor_route: tuple[int, ...] | None = None
        best_neighbor_distance = math.inf

        for neighbor in swap_neighbors(current_route):
            neighbor_distance = route_distance(
                neighbor, cities, distance_matrix
            )
            evaluations += 1

            # Strict comparison keeps the first of equally good neighbors.
            if neighbor_distance < best_neighbor_distance:
                best_neighbor_route = neighbor
                best_neighbor_distance = neighbor_distance

            if neighbor_distance < best_distance:
                best_route = neighbor
                best_distance = neighbor_distance

            progress = SearchProgress(
                evaluation=evaluations,
                current_route=current_route,
                current_distance=current_distance,
                best_route=best_route,
                best_distance=best_distance,
            )
            history.append(progress)

            if (
                progress_callback is not None
                and evaluations % progress_interval == 0
            ):
                progress_callback(progress)
                last_reported_evaluation = evaluations

        # The whole neighborhood has been examined; accept the best move only
        # when it is a strict improvement.
        if (
            best_neighbor_route is None
            or best_neighbor_distance >= current_distance
        ):
            break

        current_route = best_neighbor_route
        current_distance = best_neighbor_distance

    # The final evaluation is reported even when it is not on an interval.
    if (
        progress_callback is not None
        and last_reported_evaluation != evaluations
    ):
        progress_callback(history[-1])

    elapsed_seconds = time.perf_counter() - started_at

    # At termination no strictly better neighbor was accepted.
    assert current_route == best_route
    return SearchResult(
        algorithm_name="Hill Climbing (Best Improvement)",
        best_route=best_route,
        best_distance=best_distance,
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
