from __future__ import annotations

from collections.abc import Iterator, Sequence


def swap_neighbors(route: Sequence[int]) -> Iterator[tuple[int, ...]]:
    route_tuple = tuple(route)

    for i in range(len(route_tuple)):
        for j in range(i + 1, len(route_tuple)):
            neighbor = list(route_tuple)
            neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
            yield tuple(neighbor)
