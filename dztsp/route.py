"""Route representation, validation, expansion, and evaluation.

A route stores only the IDs of the non-Algiers cities, in visiting order.
Algiers is implicit at the start and end of every complete tour, so it cannot
appear in the middle of a route by construction.
"""

from __future__ import annotations

import random
from collections import Counter
from collections.abc import Sequence
from numbers import Integral

import numpy as np

from .data_loader import ALGIERS_NAME, City


def algiers_city(cities: Sequence[City]) -> City:
    """Return the unique Algiers record from *cities*."""
    matches = [city for city in cities if city.name == ALGIERS_NAME]
    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one city named {ALGIERS_NAME!r}, found {len(matches)}."
        )
    return matches[0]


def non_algiers_ids(cities: Sequence[City]) -> tuple[int, ...]:
    """Return the IDs of all cities except Algiers, in dataset order."""
    start_id = algiers_city(cities).id
    return tuple(city.id for city in cities if city.id != start_id)


def validate_route(route: Sequence[int], cities: Sequence[City]) -> None:
    """Raise ``ValueError`` unless *route* is a permutation of all non-Algiers IDs.

    The route must contain every non-Algiers city exactly once, contain no
    Algiers ID, and contain no unknown or duplicated IDs.
    """
    if any(
        isinstance(city_id, bool) or not isinstance(city_id, Integral)
        for city_id in route
    ):
        raise ValueError("Route must contain only integer city IDs.")

    expected_ids = non_algiers_ids(cities)
    expected = set(expected_ids)
    start_id = algiers_city(cities).id

    if len(route) != len(expected_ids):
        raise ValueError(
            f"Route must contain exactly {len(expected_ids)} non-Algiers city "
            f"IDs; got {len(route)}."
        )

    if start_id in route:
        raise ValueError(
            f"Route must not contain Algiers (city ID {start_id}); "
            "it is fixed at the start and end of the tour."
        )

    duplicates = sorted(
        city_id for city_id, count in Counter(route).items() if count > 1
    )
    if duplicates:
        raise ValueError(f"Route contains duplicate city IDs: {duplicates}.")

    unknown = sorted(set(route) - expected)
    if unknown:
        raise ValueError(f"Route contains unknown city IDs: {unknown}.")

    missing = sorted(expected - set(route))
    if missing:
        raise ValueError(f"Route is missing city IDs: {missing}.")


def expand_route(route: Sequence[int], cities: Sequence[City]) -> list[City]:
    """Return the full closed tour as City objects, with Algiers at both ends."""
    validate_route(route, cities)
    cities_by_id = {city.id: city for city in cities}
    start = algiers_city(cities)
    return [start, *(cities_by_id[city_id] for city_id in route), start]


def route_distance(
    route: Sequence[int],
    cities: Sequence[City],
    distance_matrix: np.ndarray,
) -> float:
    """Return the total closed-tour distance in kilometers.

    The sum includes every leg from Algiers through the route and the mandatory
    return leg from the last city back to Algiers. The precomputed matrix is
    used for all lookups.
    """
    validate_route(route, cities)

    size = len(cities)
    matrix = np.asarray(distance_matrix, dtype=float)
    if matrix.shape != (size, size):
        raise ValueError(
            f"Distance matrix must have shape ({size}, {size}); "
            f"got {matrix.shape}."
        )

    start_id = algiers_city(cities).id
    tour = (start_id, *route, start_id)
    return float(
        sum(matrix[tour[i], tour[i + 1]] for i in range(len(tour) - 1))
    )


def random_route(
    cities: Sequence[City],
    rng: random.Random | None = None,
) -> tuple[int, ...]:
    """Return a random valid permutation of the non-Algiers city IDs.

    Pass a seeded ``random.Random`` instance for reproducible routes. This is a
    route-generation utility, not the Random Search algorithm.
    """
    ids = list(non_algiers_ids(cities))
    generator = rng if rng is not None else random.Random()
    generator.shuffle(ids)
    return tuple(ids)
