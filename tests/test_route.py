import math
import random

import numpy as np
import pytest

from dztsp.data_loader import City
from dztsp.distance import build_distance_matrix
from dztsp.route import (
    algiers_city,
    expand_route,
    non_algiers_ids,
    random_route,
    route_distance,
    validate_route,
)


@pytest.fixture
def small_cities():
    """Four cities forming a 3 x 4 rectangle, so every edge is easy to verify."""
    return [
        City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
        City(1, "A", 0.0, 0.0, 3.0, 0.0),
        City(2, "B", 0.0, 0.0, 3.0, 4.0),
        City(3, "C", 0.0, 0.0, 0.0, 4.0),
    ]


@pytest.fixture
def small_matrix(small_cities):
    return build_distance_matrix(small_cities)


def test_valid_route_contains_every_non_algiers_city_once(cities):
    route = non_algiers_ids(cities)
    validate_route(route, cities)

    assert len(route) == 19
    assert set(route) == set(non_algiers_ids(cities))
    assert algiers_city(cities).id not in route


def test_route_with_wrong_length_is_rejected(cities):
    route = non_algiers_ids(cities)[:-1]
    with pytest.raises(ValueError, match="exactly 19"):
        validate_route(route, cities)


def test_route_with_duplicate_city_is_rejected(cities):
    route = list(non_algiers_ids(cities))
    route[-1] = route[0]
    with pytest.raises(ValueError, match="duplicate city IDs"):
        validate_route(route, cities)


def test_route_containing_algiers_is_rejected(cities):
    start_id = algiers_city(cities).id
    route = [start_id, *non_algiers_ids(cities)[1:]]
    with pytest.raises(ValueError, match="must not contain Algiers"):
        validate_route(route, cities)


def test_route_with_unknown_city_id_is_rejected(cities):
    route = [999, *non_algiers_ids(cities)[1:]]
    with pytest.raises(ValueError, match="unknown city IDs"):
        validate_route(route, cities)


def test_route_with_non_integer_id_is_rejected(cities):
    route = [*non_algiers_ids(cities)[:-1], "not-an-id"]
    with pytest.raises(ValueError, match="only integer city IDs"):
        validate_route(route, cities)


def test_expanded_tour_starts_and_ends_at_algiers(small_cities):
    expanded = expand_route((1, 2, 3), small_cities)

    assert [city.id for city in expanded] == [0, 1, 2, 3, 0]
    assert expanded[0].name == "Algiers"
    assert expanded[-1].name == "Algiers"
    assert len(expanded) == len(small_cities) + 1


def test_expanded_real_tour_has_algiers_at_both_ends(cities):
    route = non_algiers_ids(cities)
    expanded = expand_route(route, cities)

    assert len(expanded) == 21
    assert expanded[0].id == algiers_city(cities).id
    assert expanded[-1].id == algiers_city(cities).id
    assert tuple(city.id for city in expanded[1:-1]) == route


def test_route_distance_matches_hand_calculated_rectangle(
    small_cities, small_matrix
):
    # Algiers (0,0) -> A (3,0) -> B (3,4) -> C (0,4) -> Algiers (0,0)
    # = 3 + 4 + 3 + 4 = 14 km.
    assert route_distance((1, 2, 3), small_cities, small_matrix) == pytest.approx(
        14.0
    )


def test_route_distance_includes_the_return_to_algiers(small_cities, small_matrix):
    route = (1, 2, 3)
    one_way = (
        small_matrix[0, 1] + small_matrix[1, 2] + small_matrix[2, 3]
    )
    return_leg = small_matrix[3, 0]

    assert one_way == pytest.approx(10.0)
    assert return_leg == pytest.approx(4.0)
    assert route_distance(route, small_cities, small_matrix) == pytest.approx(
        one_way + return_leg
    )


def test_real_route_distance_matches_independent_coordinate_sum(
    cities, distance_matrix
):
    route = non_algiers_ids(cities)
    start_id = algiers_city(cities).id
    stops = [start_id, *route, start_id]

    expected = sum(
        math.hypot(
            cities[first].x_km - cities[second].x_km,
            cities[first].y_km - cities[second].y_km,
        )
        for first, second in zip(stops, stops[1:])
    )
    assert route_distance(route, cities, distance_matrix) == pytest.approx(
        expected, abs=1e-9
    )


def test_route_distance_rejects_invalid_route(cities, distance_matrix):
    incomplete_route = non_algiers_ids(cities)[:-1]
    with pytest.raises(ValueError, match="exactly 19"):
        route_distance(incomplete_route, cities, distance_matrix)


def test_route_distance_rejects_wrong_matrix_shape(small_cities):
    with pytest.raises(ValueError, match="shape"):
        route_distance((1, 2, 3), small_cities, np.zeros((3, 3)))


def test_random_route_is_a_valid_permutation(cities):
    route = random_route(cities, random.Random(42))
    validate_route(route, cities)

    assert isinstance(route, tuple)
    assert len(route) == 19
    assert set(route) == set(non_algiers_ids(cities))
    assert algiers_city(cities).id not in route


def test_random_route_is_reproducible_with_the_same_seed(cities):
    first = random_route(cities, random.Random(2026))
    second = random_route(cities, random.Random(2026))
    assert first == second


def test_random_route_without_a_seed_is_still_valid(cities):
    validate_route(random_route(cities), cities)


def test_random_route_expands_to_a_closed_tour(cities):
    route = random_route(cities, random.Random(7))
    expanded = expand_route(route, cities)

    assert expanded[0].name == "Algiers"
    assert expanded[-1].name == "Algiers"
    assert len(expanded) == 21
