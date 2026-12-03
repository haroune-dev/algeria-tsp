"""Tabu Search for the closed-tour Traveling Salesman Problem."""

from __future__ import annotations

import math
import random
import time
from collections import deque
from collections.abc import Callable, Sequence
from numbers import Integral, Real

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
    stagnation_fraction: float = 0.25,
    progress_interval: int = 1,
    report_improvements: bool = False,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    
    max_iterations = _require_positive_integer(
        max_iterations, "max_iterations"
    )
    tabu_tenure = _require_positive_integer(tabu_tenure, "tabu_tenure")
    stagnation_fraction = _require_fraction(stagnation_fraction)
    stagnation_patience = _stagnation_patience(
        stagnation_fraction, max_iterations
    )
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
    if progress_callback is not None and (
        evaluations % progress_interval == 0 or report_improvements
    ):
        progress_callback(progress)
        last_reported_evaluation = evaluations

    iterations_without_improvement = 0

    for _ in range(max_iterations):
        best_non_tabu_neighbor: tuple[int, ...] | None = None
        best_non_tabu_distance = math.inf
        improved = False

        for neighbor in swap_neighbors(current_route):
            neighbor_distance = route_distance(
                neighbor, cities, distance_matrix
            )
            evaluations += 1
            is_tabu = neighbor in tabu_routes

            # Strict comparison keeps the first of equally good neighbors.
            if not is_tabu and neighbor_distance < best_non_tabu_distance:
                best_non_tabu_neighbor = neighbor
                best_non_tabu_distance = neighbor_distance

            best_improved = (
                not is_tabu and neighbor_distance < best_distance
            )
            if best_improved:
                best_route = neighbor
                best_distance = neighbor_distance
                improved = True

            progress = SearchProgress(
                evaluation=evaluations,
                current_route=current_route,
                current_distance=current_distance,
                best_route=best_route,
                best_distance=best_distance,
            )
            history.append(progress)

            if progress_callback is not None and (
                evaluations % progress_interval == 0
                or (report_improvements and best_improved)
            ):
                progress_callback(progress)
                last_reported_evaluation = evaluations

        # The search stops when every neighbor is a recently visited route.
        if best_non_tabu_neighbor is None:
            break

        # Remember the route being left, so an immediate return is forbidden.
        tabu_routes.append(current_route)
        if len(tabu_routes) > tabu_tenure:
            tabu_routes.popleft()

        current_route = best_non_tabu_neighbor
        current_distance = best_non_tabu_distance

        if improved:
            iterations_without_improvement = 0
        else:
            iterations_without_improvement += 1
            if (
                stagnation_patience is not None
                and iterations_without_improvement >= stagnation_patience
            ):
                break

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
def _require_fraction(value: object) -> float:
    """Return *value* as a float, or raise ValueError unless 0 <= value < 1."""
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or not 0.0 <= value < 1.0
    ):
        raise ValueError(
            f"stagnation_fraction must be a number in [0, 1); got {value!r}."
        )
    return float(value)


def _stagnation_patience(
    stagnation_fraction: float, max_iterations: int
) -> int | None:
    """Return how many iterations without improvement stop the search."""
    if stagnation_fraction == 0.0:
        return None
    return max(1, round(stagnation_fraction * max_iterations))


def _require_positive_integer(value: object, name: str) -> int:
    """Return *value* as an int, or raise ValueError if it is not positive."""
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f"{name} must be a positive integer; got {value!r}.")
    return int(value)
