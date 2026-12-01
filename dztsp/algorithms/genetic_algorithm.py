"""Genetic Algorithm for the closed-tour Traveling Salesman Problem."""

from __future__ import annotations

import math
import random
import time
from collections.abc import Callable, Sequence
from numbers import Integral, Real

import numpy as np

from ..data_loader import City
from ..route import random_route, route_distance
from .results import SearchProgress, SearchResult


def genetic_algorithm(
    cities: Sequence[City],
    distance_matrix: np.ndarray,
    *,
    population_size: int = 50,
    generations: int = 100,
    crossover_probability: float = 0.8,
    mutation_probability: float = 0.1,
    seed: int | None = None,
    progress_interval: int = 1,
    progress_callback: Callable[[SearchProgress], None] | None = None,
) -> SearchResult:
    """Run a classical Genetic Algorithm with no elitism.

    The initial population is made of random valid routes. Every generation
    selects parents with roulette-wheel selection, applies order crossover
    (OX) and swap mutation, replaces the whole population, and evaluates the
    new routes. The best route found anywhere in the run is kept separately
    for reporting; it is never copied automatically into the next population.

    Fitness is only a selection score. The objective that is minimized remains
    the closed-tour distance returned by :func:`route_distance`.

    Args:
        cities: All cities, including Algiers.
        distance_matrix: Precomputed distances indexed by city IDs.
        population_size: Positive number of routes in each population.
        generations: Positive number of population replacements.
        crossover_probability: Probability of applying OX to a selected pair,
            between 0 and 1 inclusive.
        mutation_probability: Probability of applying swap mutation to a child,
            between 0 and 1 inclusive.
        seed: Seed for the local random generator. It is stored in the result.
        progress_interval: Report progress after every N generations. The
            initial population and the final generation are always reported.
        progress_callback: Optional function receiving immutable progress
            snapshots. It is not required to run the algorithm.

    Returns:
        A :class:`SearchResult` describing the best route found. Its history
        contains one snapshot for the initial population and one for each
        generation, so it has ``generations + 1`` entries. In every snapshot,
        ``current_route``/``current_distance`` describe the best individual of
        that population, while ``best_route``/``best_distance`` are the global
        best-so-far. ``evaluation`` is the cumulative objective-evaluation
        count at the end of that population. The global best therefore never
        gets worse.
    """
    population_size = _require_positive_integer(
        population_size, "population_size"
    )
    generations = _require_positive_integer(generations, "generations")
    crossover_probability = _require_probability(
        crossover_probability, "crossover_probability"
    )
    mutation_probability = _require_probability(
        mutation_probability, "mutation_probability"
    )
    progress_interval = _require_positive_integer(
        progress_interval, "progress_interval"
    )

    rng = random.Random(seed)
    history: list[SearchProgress] = []
    evaluations = 0
    best_route: tuple[int, ...] | None = None
    best_distance = math.inf
    generation_best_route: tuple[int, ...] | None = None
    generation_best_distance = math.inf
    started_at = time.perf_counter()

    def evaluate(route: tuple[int, ...]) -> float:
        """Evaluate one route and update the generation and global bests."""
        nonlocal evaluations
        nonlocal best_route, best_distance
        nonlocal generation_best_route, generation_best_distance

        distance = route_distance(route, cities, distance_matrix)
        evaluations += 1

        if (
            generation_best_route is None
            or distance < generation_best_distance
        ):
            generation_best_route = route
            generation_best_distance = distance

        # This record is for reporting only. It is deliberately not inserted
        # into the population, which keeps the algorithm free of elitism.
        if best_route is None or distance < best_distance:
            best_route = route
            best_distance = distance

        return distance

    def reset_generation_best() -> None:
        """Clear the best-of-population record before a new population."""
        nonlocal generation_best_route, generation_best_distance
        generation_best_route = None
        generation_best_distance = math.inf

    def record_generation(generation_index: int) -> None:
        """Record one generation-level best-so-far snapshot.

        A snapshot is appended for the initial population and for every
        generation. ``progress_interval`` only controls which of those
        snapshots are delivered to the callback; it never changes the history.
        """
        assert generation_best_route is not None
        assert best_route is not None
        progress = SearchProgress(
            evaluation=evaluations,
            current_route=generation_best_route,
            current_distance=generation_best_distance,
            best_route=best_route,
            best_distance=best_distance,
        )
        history.append(progress)

        if progress_callback is not None and (
            generation_index == 0
            or generation_index == generations
            or generation_index % progress_interval == 0
        ):
            progress_callback(progress)

    # Initial population: random valid permutations of all non-Algiers cities.
    population = [
        random_route(cities, rng) for _ in range(population_size)
    ]
    distances = [evaluate(route) for route in population]
    fitnesses = [_fitness(distance) for distance in distances]
    record_generation(0)

    for generation_index in range(1, generations + 1):
        reset_generation_best()
        next_population: list[tuple[int, ...]] = []

        # Build exactly one new population. Selection is performed with
        # replacement, so a parent can be chosen more than once.
        while len(next_population) < population_size:
            parent_a = _roulette_wheel_selection(
                population, fitnesses, rng
            )
            parent_b = _roulette_wheel_selection(
                population, fitnesses, rng
            )

            if (
                rng.random() < crossover_probability
                and len(parent_a) >= 2
            ):
                start, end = sorted(rng.sample(range(len(parent_a)), 2))
                child_a = _order_crossover(
                    parent_a, parent_b, start, end
                )
                child_b = _order_crossover(
                    parent_b, parent_a, start, end
                )
            else:
                # Without crossover, the selected parents themselves become
                # the children. Selection can still lose the global best.
                child_a = parent_a
                child_b = parent_b

            child_a = _swap_mutation(
                child_a, rng, mutation_probability
            )
            child_b = _swap_mutation(
                child_b, rng, mutation_probability
            )

            next_population.append(child_a)
            if len(next_population) < population_size:
                next_population.append(child_b)

        # Replace the old population completely. No best individual is copied
        # from the previous generation, so the best route may disappear.
        population = next_population
        distances = [evaluate(route) for route in population]
        fitnesses = [_fitness(distance) for distance in distances]
        record_generation(generation_index)

    elapsed_seconds = time.perf_counter() - started_at

    assert best_route is not None
    return SearchResult(
        algorithm_name="Genetic Algorithm",
        best_route=best_route,
        best_distance=best_distance,
        evaluations=evaluations,
        history=tuple(history),
        elapsed_seconds=elapsed_seconds,
        seed=seed,
        generations=generations,
        parameters={
            "population_size": population_size,
            "generations": generations,
            "crossover_probability": crossover_probability,
            "mutation_probability": mutation_probability,
        },
    )


def _fitness(distance: float) -> float:
    """Return ``1 / (1 + distance)``, the selection score used by the GA.

    This transformation is strictly decreasing for non-negative distances:
    shorter routes receive larger positive fitness values.
    """
    return 1.0 / (1.0 + distance)


def _roulette_wheel_selection(
    population: Sequence[tuple[int, ...]],
    fitnesses: Sequence[float],
    rng: random.Random,
) -> tuple[int, ...]:
    """Select one individual with probability proportional to its fitness.

    The cumulative interval of every individual is built from
    ``fitness(i) / sum(fitness)``. A single random number in ``[0, 1)`` picks
    the interval that contains it. The selected individual is not removed, so
    later selections may choose the same individual again.
    """
    total_fitness = sum(fitnesses)
    if total_fitness <= 0.0:
        raise ValueError(
            "Total fitness must be positive for roulette selection."
        )

    pick = rng.random()
    cumulative_probability = 0.0

    for individual, fitness in zip(population, fitnesses):
        cumulative_probability += fitness / total_fitness
        if pick < cumulative_probability:
            return individual

    # Floating-point rounding can leave the last interval just below 1.0.
    return population[-1]


def _order_crossover(
    first_parent: Sequence[int],
    second_parent: Sequence[int],
    start: int,
    end: int,
) -> tuple[int, ...]:
    """Build one child with Order Crossover (OX).

    A contiguous segment ``[start, end]`` is copied from *first_parent* into
    the same positions of the child. The remaining positions are filled with
    the cities of *second_parent* in cyclic order starting just after *end*,
    skipping every city that is already in the copied segment.

    Ordinary one-point crossover is not sufficient here: cutting two
    permutations and joining the pieces can repeat some cities and lose
    others. OX avoids both problems because it copies each city exactly once.

    Args:
        first_parent: First valid route.
        second_parent: Second valid route, with the same length.
        start: First copied position, inclusive.
        end: Last copied position, inclusive; must be at least *start*.

    Returns:
        A valid child permutation when both parents are valid permutations.
    """
    if len(first_parent) != len(second_parent):
        raise ValueError("Crossover parents must have the same length.")
    if not 0 <= start <= end < len(first_parent):
        raise ValueError("Crossover positions are outside the route.")

    size = len(first_parent)
    if size < 2:
        return tuple(first_parent)

    child: list[int | None] = [None] * size
    child[start : end + 1] = first_parent[start : end + 1]
    inherited = set(first_parent[start : end + 1])

    # OX preserves the relative order of the second parent. Starting after the
    # copied segment and wrapping around is the standard fill order.
    second_cycle = (
        tuple(second_parent[end + 1 :])
        + tuple(second_parent[: end + 1])
    )
    fill_values = [
        city for city in second_cycle if city not in inherited
    ]

    # The empty child positions are visited in the same cyclic order.
    fill_positions = [
        (end + 1 + offset) % size
        for offset in range(size - (end - start + 1))
    ]
    for position, city in zip(fill_positions, fill_values):
        child[position] = city

    if any(city is None for city in child):
        raise RuntimeError("Order crossover did not fill the child route.")
    return tuple(child)


def _swap_mutation(
    route: Sequence[int],
    rng: random.Random,
    probability: float,
) -> tuple[int, ...]:
    """Return a swap-mutated route with the given probability.

    Mutation chooses two different positions and exchanges their cities. It
    cannot introduce duplicates or lose a city, so a valid route stays valid.
    """
    if len(route) < 2 or rng.random() >= probability:
        return tuple(route)

    first, second = rng.sample(range(len(route)), 2)
    mutated = list(route)
    mutated[first], mutated[second] = mutated[second], mutated[first]
    return tuple(mutated)


def _require_positive_integer(value: object, name: str) -> int:
    """Return *value* as an int, or raise ValueError if it is not positive."""
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f"{name} must be a positive integer; got {value!r}.")
    return int(value)


def _require_probability(value: object, name: str) -> float:
    """Return *value* as a float, or raise ValueError unless 0 <= value <= 1."""
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or not 0.0 <= value <= 1.0
    ):
        raise ValueError(
            f"{name} must be a number between 0 and 1; got {value!r}."
        )
    return float(value)
