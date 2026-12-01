import math

import numpy as np
import pytest

from dztsp.data_loader import City
from dztsp.distance import build_distance_matrix, euclidean_distance

ALGIERS_ORAN_REFERENCE_KM = 353.0199548


def test_distance_from_a_city_to_itself_is_zero(cities):
    for city in cities:
        assert euclidean_distance(city, city) == 0.0


def test_distance_is_symmetric(cities):
    for city_a in cities:
        for city_b in cities:
            assert euclidean_distance(city_a, city_b) == pytest.approx(
                euclidean_distance(city_b, city_a), abs=1e-12
            )


def test_manual_three_four_five_distance():
    city_a = City(0, "A", 0.0, 0.0, 0.0, 0.0)
    city_b = City(1, "B", 0.0, 0.0, 3.0, 4.0)
    assert euclidean_distance(city_a, city_b) == 5.0


def test_distance_matrix_has_shape_twenty_by_twenty(distance_matrix):
    assert distance_matrix.shape == (20, 20)
    assert distance_matrix.dtype == np.float64


def test_distance_matrix_diagonal_is_zero(distance_matrix):
    assert np.array_equal(np.diag(distance_matrix), np.zeros(20))


def test_distance_matrix_is_symmetric(distance_matrix):
    assert np.array_equal(distance_matrix, distance_matrix.T)


def test_distance_matrix_values_are_finite_and_non_negative(distance_matrix):
    assert np.isfinite(distance_matrix).all()
    assert (distance_matrix >= 0.0).all()


def test_matrix_matches_pairwise_euclidean_distances(cities, distance_matrix):
    for city_a in cities:
        for city_b in cities:
            expected = euclidean_distance(city_a, city_b)
            assert distance_matrix[city_a.id, city_b.id] == pytest.approx(
                expected, abs=1e-12
            )


def test_algiers_oran_reference_distance(cities, distance_matrix):
    by_name = {city.name: city for city in cities}
    algiers = by_name["Algiers"]
    oran = by_name["Oran"]

    direct = euclidean_distance(algiers, oran)
    from_matrix = distance_matrix[algiers.id, oran.id]

    assert direct == pytest.approx(ALGIERS_ORAN_REFERENCE_KM, abs=1e-6)
    assert from_matrix == pytest.approx(ALGIERS_ORAN_REFERENCE_KM, abs=1e-6)


def test_reference_distance_is_consistent_with_coordinates(cities):
    by_name = {city.name: city for city in cities}
    algiers = by_name["Algiers"]
    oran = by_name["Oran"]

    expected = math.sqrt(
        (algiers.x_km - oran.x_km) ** 2 + (algiers.y_km - oran.y_km) ** 2
    )
    assert euclidean_distance(algiers, oran) == pytest.approx(expected, abs=1e-12)


def test_non_contiguous_city_ids_are_rejected():
    cities = [
        City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
        City(2, "Oran", 0.0, 0.0, 10.0, 0.0),
    ]
    with pytest.raises(ValueError, match="contiguous"):
        build_distance_matrix(cities)


def test_empty_city_list_is_rejected():
    with pytest.raises(ValueError, match="At least one city"):
        build_distance_matrix([])
