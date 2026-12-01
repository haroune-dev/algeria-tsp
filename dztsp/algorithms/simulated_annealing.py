"""Simulated Annealing for the closed-tour Traveling Salesman Problem."""

from __future__ import annotations

import math
import random
import time
from collections.abc import Callable, Sequence
from numbers import Integral, Real

import numpy as np

from ..data_loader import City
from ..route import random_route, route_distance, validate_route
from .results import SearchProgress, SearchResult


def simulated_annealing(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    initial_route: Sequence[int] | None = None,
    seed: int | None = None,
    initial_temperature: float = 100.0,
    cooling_rate: float = 0.95,
    minimum_temperature: float = 0.1,
    iterations_per_temperature: int = 20,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    """Run Simulated Annealing with random swap neighbors.

    The search starts from *initial_route*, or from a reproducible random route
    when it is omitted. At every step one random swap neighbor is evaluated.
    Improving and equal-cost neighbors are accepted directly. A worse neighbor
    with ``delta = candidate - current`` is accepted with probability
    ``exp(-delta / temperature)``. After ``iterations_per_temperature`` steps,
    the temperature is multiplied by *cooling_rate* until it reaches
    *minimum_temperature*.

    Args:
        cities: All cities, including Algiers.
        distance_matrix: Precomputed distances indexed by city IDs.
        initial_route: Optional valid route of non-Algiers city IDs. A random
            route is generated when this is ``None``.
        seed: Seed for the local random generator. It is stored in the result.
        initial_temperature: Positive starting temperature.
        cooling_rate: Geometric cooling factor strictly between 0 and 1.
        minimum_temperature: Positive stopping threshold; it must be lower than
            the initial temperature.
        iterations_per_temperature: Positive number of random neighbors
            evaluated at each temperature level.
        progress_interval: Report progress every N objective evaluations. The
            final evaluation is always reported.
        progress_callback: Optional function receiving immutable progress
            snapshots. It is not required to run the algorithm.

    Returns:
        A :class:`SearchResult` describing the best route found.
    """
    initial_temperature = _require_finite_positive(
        initial_temperature, "initial_temperature"
    )
    cooling_rate = _require_cooling_rate(cooling_rate)
    minimum_temperature = _require_finite_positive(
        minimum_temperature, "minimum_temperature"
    )
    if minimum_temperature >= initial_temperature:
        raise ValueError(
            "minimum_temperature must be lower than initial_temperature; "
            f"got {minimum_temperature!r} >= {initial_temperature!r}."
        )
    iterations_per_temperature = _require_positive_integer(
        iterations_per_temperature, "iterations_per_temperature"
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

    temperature = initial_temperature
    while temperature > minimum_temperature:
        for _ in range(iterations_per_temperature):
            neighbor = _random_swap_neighbor(current_route, rng)
            neighbor_distance = route_distance(
                neighbor, cities, distance_matrix
            )
            evaluations += 1

            delta = neighbor_distance - current_distance
            if delta <= 0.0 or rng.random() < math.exp(-delta / temperature):
                current_route = neighbor
                current_distance = neighbor_distance
                if current_distance < best_distance:
                    best_route = current_route
                    best_distance = current_distance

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

        next_temperature = temperature * cooling_rate
        # Stop on underflow or when floating-point rounding no longer cools.
        if (
            not math.isfinite(next_temperature)
            or next_temperature <= 0.0
            or next_temperature >= temperature
        ):
            break
        temperature = next_temperature

    # The final evaluation is reported even when it is not on an interval.
    if (
        progress_callback is not None
        and last_reported_evaluation != evaluations
    ):
        progress_callback(history[-1])

    elapsed_seconds = time.perf_counter() - started_at

    return SearchResult(
        algorithm_name="Simulated Annealing",
        best_route=best_route,
        best_distance=best_distance,
        evaluations=evaluations,
        history=tuple(history),
        elapsed_seconds=elapsed_seconds,
        seed=seed,
    )


def _random_swap_neighbor(
    route: Sequence[int], rng: random.Random
) -> tuple[int, ...]:
    """Return one uniformly random swap of two positions in *route*."""
    first, second = rng.sample(range(len(route)), 2)
    neighbor = list(route)
    neighbor[first], neighbor[second] = neighbor[second], neighbor[first]
    return tuple(neighbor)


def _require_finite_positive(value: object, name: str) -> float:
    """Return *value* as a float, or raise ValueError unless it is finite and > 0."""
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(
            f"{name} must be a finite positive number; got {value!r}."
        )
    return float(value)


def _require_cooling_rate(value: object) -> float:
    """Return *value* as a float, or raise ValueError unless 0 < value < 1."""
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or not 0 < value < 1
    ):
        raise ValueError(
            f"cooling_rate must be a number strictly between 0 and 1; got {value!r}."
        )
    return float(value)


def _require_positive_integer(value: object, name: str) -> int:
    """Return *value* as an int, or raise ValueError if it is not positive."""
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f"{name} must be a positive integer; got {value!r}.")
    return int(value)
