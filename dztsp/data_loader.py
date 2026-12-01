"""Load and validate the Algerian cities dataset."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

# Resolve the dataset relative to this file so the loader works from any cwd.
DEFAULT_CSV_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "algeria_20_cities_xy.csv"
)

REQUIRED_COLUMNS = ("city", "lat", "lon", "x_km", "y_km")
EXPECTED_CITY_COUNT = 20
ALGIERS_NAME = "Algiers"


@dataclass(frozen=True)
class City:
    """A city and its coordinates.

    ``x_km`` and ``y_km`` are the projected coordinates used for all distances.
    ``lat`` and ``lon`` are kept for display and future map visualisation.
    """

    id: int
    name: str
    lat: float
    lon: float
    x_km: float
    y_km: float


def load_cities(csv_path: str | Path | None = None) -> list[City]:
    """Load the 20 cities from *csv_path* in their original row order.

    City IDs are assigned from row order (0-based), so the same dataset always
    produces the same IDs. Raises ``FileNotFoundError`` if the file is missing
    and ``ValueError`` if its contents are invalid.
    """
    path = Path(csv_path) if csv_path is not None else DEFAULT_CSV_PATH

    if not path.is_file():
        raise FileNotFoundError(f"City dataset not found: {path}")

    # Read every field as text first: this preserves the original city names and
    # lets us report numeric conversion errors with their actual CSV row number.
    frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in frame.columns
    ]
    if missing_columns:
        raise ValueError(
            f"{path}: missing required column(s): {', '.join(missing_columns)}. "
            f"Expected columns: {', '.join(REQUIRED_COLUMNS)}."
        )

    if len(frame) != EXPECTED_CITY_COUNT:
        raise ValueError(
            f"{path}: expected exactly {EXPECTED_CITY_COUNT} cities, "
            f"found {len(frame)}."
        )

    cities: list[City] = []
    seen_names: set[str] = set()

    for row_index, row in frame.iterrows():
        row_number = int(row_index) + 2  # +2 for the header and 1-based lines.
        name = str(row["city"])

        if not name.strip():
            raise ValueError(f"{path}, row {row_number}: city name is missing.")
        if name in seen_names:
            raise ValueError(
                f"{path}, row {row_number}: duplicate city name {name!r}."
            )
        seen_names.add(name)

        lat = _parse_number(row["lat"], "lat", path, row_number)
        lon = _parse_number(row["lon"], "lon", path, row_number)
        x_km = _parse_number(row["x_km"], "x_km", path, row_number)
        y_km = _parse_number(row["y_km"], "y_km", path, row_number)

        if not -90.0 <= lat <= 90.0:
            raise ValueError(
                f"{path}, row {row_number}: latitude {lat} is outside [-90, 90]."
            )
        if not -180.0 <= lon <= 180.0:
            raise ValueError(
                f"{path}, row {row_number}: longitude {lon} is outside [-180, 180]."
            )

        cities.append(
            City(
                id=len(cities),
                name=name,
                lat=lat,
                lon=lon,
                x_km=x_km,
                y_km=y_km,
            )
        )

    algiers_count = sum(city.name == ALGIERS_NAME for city in cities)
    if algiers_count != 1:
        raise ValueError(
            f"{path}: expected exactly one city named {ALGIERS_NAME!r}, "
            f"found {algiers_count}."
        )

    return cities


def _parse_number(value: object, column: str, path: Path, row_number: int) -> float:
    """Convert one CSV field to a finite float, or raise a clear ValueError."""
    text = str(value).strip()
    if not text:
        raise ValueError(f"{path}, row {row_number}: missing value for {column!r}.")

    try:
        number = float(text)
    except ValueError as error:
        raise ValueError(
            f"{path}, row {row_number}: invalid numeric value {text!r} "
            f"for {column!r}."
        ) from error

    if not math.isfinite(number):
        raise ValueError(
            f"{path}, row {row_number}: {column!r} must be finite, got {text!r}."
        )
    return number
