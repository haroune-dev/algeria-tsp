"""Reusable progress and result records for the search algorithms."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchProgress:
    evaluation: int
    current_route: tuple[int, ...]
    current_distance: float
    best_route: tuple[int, ...]
    best_distance: float


@dataclass(frozen=True)
class SearchResult:
    algorithm_name: str
    best_route: tuple[int, ...]
    best_distance: float
    evaluations: int
    history: tuple[SearchProgress, ...]
    elapsed_seconds: float
    seed: int | None
    generations: int | None = None
    parameters: dict[str, int | float] | None = None
