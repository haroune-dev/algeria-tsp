"""Reusable progress and result records for the search algorithms."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchProgress:
    """One objective evaluation during a search.

    ``evaluation`` is 1-based. Routes are stored as tuples of non-Algiers city
    IDs, so a snapshot cannot be modified after it has been recorded.
    """

    evaluation: int
    current_route: tuple[int, ...]
    current_distance: float
    best_route: tuple[int, ...]
    best_distance: float


@dataclass(frozen=True)
class SearchResult:
    """Final result returned by a search algorithm.

    ``history`` contains the progress snapshots recorded by the algorithm.
    Single-route searches record one snapshot per objective evaluation; the
    Genetic Algorithm records one for the initial population and one after each
    generation. ``generations`` and ``parameters`` are optional metadata for
    algorithms such as the Genetic Algorithm; they are ``None`` for algorithms
    that do not use generations.
    """

    algorithm_name: str
    best_route: tuple[int, ...]
    best_distance: float
    evaluations: int
    history: tuple[SearchProgress, ...]
    elapsed_seconds: float
    seed: int | None
    generations: int | None = None
    parameters: dict[str, int | float] | None = None
