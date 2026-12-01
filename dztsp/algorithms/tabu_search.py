"""Tabu Search for the closed-tour Traveling Salesman Problem."""

from __future__ import annotations

import math
import random
import time
from collections import deque
from collections.abc import Callable, Sequence
from numbers import Integral

import numpy as np

from ..data_loader import City
from ..route import random_route, route_distance, validate_route
from .neighborhood import swap_neighbors
from .results import SearchProgress, SearchResult


def tabu_search(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    max_iterations: int = 100,
    tabu_tenure: int = 7,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    """Run Tabu Search with a FIFO list of recently visited routes.

    The search starts from *initial_route*, or from a reproducible random route
    when it is omitted. Each iteration evaluates the complete swap neighborhood
    and accepts the best neighbor that is not in the tabu list, even when it is
    worse than the current route. The list stores the most recently departed
    routes in FIFO order, so the search cannot immediately return to one of
    them.

    Args:
        cities: All cities, including Algiers.
        distance_matrix: Precomputed distances indexed by city IDs.
        initial_route: Optional valid route of non-Algiers city IDs. A random
            route is generated when this is ``None``.
        seed: Seed for the local random generator used only when the initial
            route is generated. It is stored in the returned result.
        max_iterations: Positive maximum number of accepted-move iterations.
        tabu_tenure: Positive number of recently departed routes kept tabu.
        progress_interval: Report progress every N objective evaluations. The
            final evaluation is always reported.
        progress_callback: Optional function receiving immutable progress
            snapshots. It is not required to run the algorithm.

    Returns:
        A :class:`SearchResult` describing the best route found.
    """
    max_iterations = _require_positive_integer(
        max_iterations, "max_iterations"
    )
    tabu_tenure = _require_positive_integer(tabu_tenure, "tabu_tenure")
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
    tabu_routes: deque[tuple[int, ...]] = deque()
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

    for _ in range(max_iterations):
        chosen_route: tuple[int, ...] | None = None
        chosen_distance = math.inf

        for neighbor in swap_neighbors(current_route):
            neighbor_distance = route_distance(
                neighbor, cities, distance_matrix
            )
            evaluations += 1
            is_tabu = neighbor in tabu_routes

            # Strict comparison keeps the first of equally good neighbors.
            if not is_tabu and neighbor_distance < chosen_distance:
                chosen_route = neighbor
                chosen_distance = neighbor_distance

            if not is_tabu and neighbor_distance < best_distance:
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

        # The search stops when every neighbor is a recently visited route.
        if chosen_route is None:
            break

        # Remember the route being left, so an immediate return is forbidden.
        tabu_routes.append(current_route)
        if len(tabu_routes) > tabu_tenure:
            tabu_routes.popleft()

        current_route = chosen_route
        current_distance = chosen_distance

    # The final evaluation is reported even when it is not on an interval.
    if (
        progress_callback is not None
        and last_reported_evaluation != evaluations
    ):
        progress_callback(history[-1])

    elapsed_seconds = time.perf_counter() - started_at

    return SearchResult(
        algorithm_name="Tabu Search",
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
