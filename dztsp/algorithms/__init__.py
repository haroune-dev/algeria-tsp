"""Search algorithms and their shared result records."""

from .genetic_algorithm import genetic_algorithm
from .hill_climbing import hill_climbing
from .local_search import local_search
from .neighborhood import swap_neighbors
from .random_search import random_search
from .results import SearchProgress, SearchResult
from .simulated_annealing import simulated_annealing
from .tabu_search import tabu_search

__all__ = [
    "SearchProgress",
    "SearchResult",
    "genetic_algorithm",
    "hill_climbing",
    "local_search",
    "random_search",
    "simulated_annealing",
    "swap_neighbors",
    "tabu_search",
]
