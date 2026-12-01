"""Shared core for the DzTSP project."""

from .data_loader import ALGIERS_NAME, City, load_cities
from .distance import build_distance_matrix, euclidean_distance
from .route import (
    algiers_city,
    expand_route,
    non_algiers_ids,
    random_route,
    route_distance,
    validate_route,
)
from .algorithms import (
    SearchProgress,
    SearchResult,
    genetic_algorithm,
    hill_climbing,
    local_search,
    random_search,
    simulated_annealing,
    swap_neighbors,
    tabu_search,
)

__all__ = [
    "ALGIERS_NAME",
    "City",
    "SearchProgress",
    "SearchResult",
    "algiers_city",
    "build_distance_matrix",
    "euclidean_distance",
    "expand_route",
    "genetic_algorithm",
    "hill_climbing",
    "load_cities",
    "local_search",
    "non_algiers_ids",
    "random_route",
    "random_search",
    "route_distance",
    "simulated_annealing",
    "swap_neighbors",
    "tabu_search",
    "validate_route",
]
