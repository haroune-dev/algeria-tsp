import pytest

from dztsp.data_loader import load_cities
from dztsp.distance import build_distance_matrix


@pytest.fixture(scope="session")
def cities():
    """The real 20-city dataset, loaded once for the whole test session."""
    return load_cities()


@pytest.fixture(scope="session")
def distance_matrix(cities):
    """The real 20 x 20 distance matrix, built once."""
    return build_distance_matrix(cities)
