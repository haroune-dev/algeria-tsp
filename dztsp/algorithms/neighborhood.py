"""Deterministic swap neighborhood shared by the local search algorithms."""

from __future__ import annotations

from collections.abc import Iterator, Sequence


def swap_neighbors(route: Sequence[int]) -> Iterator[tuple[int, ...]]:
    """Yield every route obtained by swapping two different route positions.

    Neighbors are generated in a fixed order: ``i`` runs from left to right,
    and for each ``i``, ``j`` runs from ``i + 1`` to the end. For a route with
    ``n`` cities this yields exactly ``n * (n - 1) / 2`` unique neighbors.

    The original route is converted to a tuple once and is never modified.
    """
    route_tuple = tuple(route)

    for i in range(len(route_tuple)):
        for j in range(i + 1, len(route_tuple)):
            neighbor = list(route_tuple)
            neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
            yield tuple(neighbor)
