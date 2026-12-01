import csv
import math
from pathlib import Path

import pytest

from dztsp.data_loader import (
    ALGIERS_NAME,
    DEFAULT_CSV_PATH,
    EXPECTED_CITY_COUNT,
    load_cities,
)

HEADER = "city,lat,lon,x_km,y_km"


def _write_csv(path: Path, rows: list[str]) -> None:
    path.write_text(HEADER + "\n" + "\n".join(rows) + "\n", encoding="utf-8")


def _twenty_rows() -> list[str]:
    return ["Algiers,36.7538,3.0588,0.0,0.0"] + [
        f"City {index},0.0,0.0,{index}.0,{index}.0" for index in range(1, 20)
    ]


def test_dataset_file_is_present():
    assert DEFAULT_CSV_PATH.is_file()


def test_loads_exactly_twenty_cities(cities):
    assert len(cities) == EXPECTED_CITY_COUNT


def test_ids_follow_the_original_row_order(cities):
    assert [city.id for city in cities] == list(range(20))
    assert cities[0].name == "Algiers"
    assert cities[1].name == "Oran"
    assert cities[-1].name == "Médéa"


def test_city_names_are_unique(cities):
    names = [city.name for city in cities]
    assert len(names) == len(set(names))


def test_algiers_is_present_exactly_once(cities):
    algiers = [city for city in cities if city.name == ALGIERS_NAME]
    assert len(algiers) == 1
    assert algiers[0].id == 0


def test_all_coordinates_are_finite_floats(cities):
    for city in cities:
        for value in (city.lat, city.lon, city.x_km, city.y_km):
            assert isinstance(value, float)
            assert math.isfinite(value)


def test_accented_city_names_are_preserved(cities):
    names = {city.name for city in cities}
    assert {
        "Sétif",
        "Béjaïa",
        "Sidi Bel Abbès",
        "Bordj Bou Arréridj",
        "Médéa",
    } <= names


def test_loaded_values_match_the_csv_rows_exactly(cities):
    with DEFAULT_CSV_PATH.open(encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    assert len(rows) == len(cities)
    for city, row in zip(cities, rows):
        assert city.name == row["city"]
        assert city.lat == float(row["lat"])
        assert city.lon == float(row["lon"])
        assert city.x_km == float(row["x_km"])
        assert city.y_km == float(row["y_km"])


def test_missing_file_is_reported(tmp_path):
    missing = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError, match="City dataset not found"):
        load_cities(missing)


def test_missing_required_columns_are_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    path.write_text("city,lat,lon\nAlgiers,36.7538,3.0588\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing required column"):
        load_cities(path)


def test_wrong_city_count_is_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    _write_csv(path, _twenty_rows()[:-1])
    with pytest.raises(ValueError, match="exactly 20 cities"):
        load_cities(path)


def test_duplicate_city_names_are_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    rows = _twenty_rows()
    rows[-1] = "City 1,0.0,0.0,1.0,1.0"
    _write_csv(path, rows)
    with pytest.raises(ValueError, match="duplicate city name"):
        load_cities(path)


def test_missing_algiers_is_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    rows = [f"City {index},0.0,0.0,{index}.0,{index}.0" for index in range(20)]
    _write_csv(path, rows)
    with pytest.raises(ValueError, match="exactly one city named 'Algiers'"):
        load_cities(path)


def test_missing_coordinate_is_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    rows = _twenty_rows()
    rows[5] = "City 5,0.0,0.0,,0.0"
    _write_csv(path, rows)
    with pytest.raises(ValueError, match="missing value for 'x_km'"):
        load_cities(path)


def test_non_numeric_coordinate_is_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    rows = _twenty_rows()
    rows[5] = "City 5,0.0,0.0,not-a-number,0.0"
    _write_csv(path, rows)
    with pytest.raises(ValueError, match="invalid numeric value"):
        load_cities(path)


def test_out_of_range_latitude_is_rejected(tmp_path):
    path = tmp_path / "cities.csv"
    rows = _twenty_rows()
    rows[5] = "City 5,91.0,0.0,1.0,1.0"
    _write_csv(path, rows)
    with pytest.raises(ValueError, match="latitude 91.0 is outside"):
        load_cities(path)
