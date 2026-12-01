#!/usr/bin/env python3
"""End-to-end check of the Phase 1 dataset, matrix, and route engine."""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np  # noqa: E402

from dztsp import (  # noqa: E402
    algiers_city,
    build_distance_matrix,
    expand_route,
    load_cities,
    non_algiers_ids,
    random_route,
    route_distance,
    validate_route,
)
from dztsp.data_loader import ALGIERS_NAME, DEFAULT_CSV_PATH  # noqa: E402

REFERENCE_ALGIERS_ORAN_KM = 353.0199548
REFERENCE_TOLERANCE_KM = 1e-6


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    print("DzTSP - Phase 1 foundation verification")
    print("=" * 46)

    cities = load_cities()
    algiers = algiers_city(cities)
    non_algiers = non_algiers_ids(cities)

    print(f"Dataset: {DEFAULT_CSV_PATH}")
    print(f"Cities loaded: {len(cities)}")

    check(len(cities) == 20, f"Expected 20 cities, got {len(cities)}.")
    check(
        sum(city.name == ALGIERS_NAME for city in cities) == 1,
        "Expected exactly one city named Algiers.",
    )
    check(
        [city.id for city in cities] == list(range(20)),
        "City IDs are not stable 0-based row IDs.",
    )
    print(f"Start city: {algiers.name} (ID {algiers.id})")
    print(f"Non-Algiers cities in route: {len(non_algiers)}")

    matrix = build_distance_matrix(cities)
    check(matrix.shape == (20, 20), f"Unexpected matrix shape: {matrix.shape}.")
    check(np.array_equal(matrix, matrix.T), "Distance matrix is not symmetric.")
    check(np.array_equal(np.diag(matrix), np.zeros(20)), "Matrix diagonal is not zero.")
    check(np.isfinite(matrix).all(), "Distance matrix contains non-finite values.")
    check((matrix >= 0.0).all(), "Distance matrix contains negative values.")
    print(
        f"Distance matrix: {matrix.shape[0]} x {matrix.shape[1]}, "
        "symmetric, zero diagonal"
    )

    oran = next(city for city in cities if city.name == "Oran")
    algiers_oran = matrix[algiers.id, oran.id]
    check(
        math.isclose(
            algiers_oran,
            REFERENCE_ALGIERS_ORAN_KM,
            abs_tol=REFERENCE_TOLERANCE_KM,
        ),
        f"Algiers-Oran distance {algiers_oran} does not match the reference.",
    )
    print(
        f"Algiers-Oran distance: {algiers_oran:.7f} km "
        f"(reference {REFERENCE_ALGIERS_ORAN_KM:.7f} km)"
    )

    route = random_route(cities, random.Random(2026))
    validate_route(route, cities)
    expanded = expand_route(route, cities)

    check(expanded[0].name == "Algiers", "Tour does not start at Algiers.")
    check(expanded[-1].name == "Algiers", "Tour does not return to Algiers.")
    check(len(expanded) == 21, "Expanded tour must contain 21 entries.")

    total = route_distance(route, cities, matrix)
    manual = sum(
        math.hypot(
            expanded[i].x_km - expanded[i + 1].x_km,
            expanded[i].y_km - expanded[i + 1].y_km,
        )
        for i in range(len(expanded) - 1)
    )
    check(
        math.isclose(total, manual, abs_tol=1e-9),
        "Route distance does not match the sum of its legs.",
    )

    one_way = sum(
        matrix[expanded[i].id, expanded[i + 1].id]
        for i in range(len(expanded) - 2)
    )
    return_leg = matrix[expanded[-2].id, algiers.id]
    check(return_leg > 0.0, "Return leg to Algiers is not positive.")
    check(
        math.isclose(total, one_way + return_leg, abs_tol=1e-9),
        "Route distance does not include the return leg to Algiers.",
    )

    print("Random route (seed 2026):")
    print("  " + " -> ".join(city.name for city in expanded))
    print(
        f"Closed-tour distance: {total:.3f} km "
        f"(return leg to Algiers: {return_leg:.3f} km)"
    )

    print("\nAll foundation checks passed.")
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
    except (AssertionError, FileNotFoundError, ValueError) as error:
        print(f"\nFAILED: {error}", file=sys.stderr)
        exit_code = 1
    sys.exit(exit_code)
