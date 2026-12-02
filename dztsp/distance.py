"""Euclidean distances and the precomputed city-to-city matrix."""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np

from .data_loader import City


def euclidean_distance(city_a: City, city_b: City) -> float:
    return math.hypot(city_a.x_km - city_b.x_km, city_a.y_km - city_b.y_km)

def build_distance_matrix(cities: Sequence[City]) -> np.ndarray:
    if not cities:
        raise ValueError("At least one city is required to build a distance matrix.")

    size = len(cities)
    cities_by_id = {city.id: city for city in cities}
    if len(cities_by_id) != size or set(cities_by_id) != set(range(size)):
        raise ValueError("City IDs must be unique and contiguous starting at 0.")

    matrix = np.zeros((size, size), dtype=float)
    for i in range(size):
        for j in range(i + 1, size):
            distance = euclidean_distance(cities_by_id[i], cities_by_id[j])
            matrix[i, j] = distance
            matrix[j, i] = distance
    return matrix
