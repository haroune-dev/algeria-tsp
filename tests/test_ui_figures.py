"""Tests for the Plotly figure helpers."""

from __future__ import annotations

import math

import pytest

from dztsp import City, build_distance_matrix, expand_route, load_cities
from dztsp.algorithms.results import SearchProgress
from dztsp_ui.figures import (
    ARROW_COLOR,
    ARROW_OFFSET_KM,
    ARROW_OUTLINE,
    CONVERGENCE_MAX_POINTS,
    convergence_figure,
    convergence_patch,
    route_figure,
    route_patch,
)

CITIES = load_cities()
MATRIX = build_distance_matrix(CITIES)
ALGIERS = next(city for city in CITIES if city.name == "Algiers")


def test_route_figure_contains_all_city_labels():
    figure = route_figure(CITIES)
    labels = " ".join(
        str(annotation.text) for annotation in figure.layout.annotations
    )
    for city in CITIES:
        assert city.name in labels


def test_route_figure_marks_algiers_as_star():
    figure = route_figure(CITIES)
    algiers_traces = [
        trace for trace in figure.data if getattr(trace, "name", "") == "Algiers (start / end)"
    ]
    assert len(algiers_traces) == 1
    assert algiers_traces[0].marker.symbol == "star"


def test_route_figure_city_coordinates_match_dataset():
    figure = route_figure(CITIES)
    city_trace = next(trace for trace in figure.data if trace.name == "Cities")
    assert list(city_trace.x) == [city.x_km for city in CITIES if city.name != "Algiers"]
    assert list(city_trace.y) == [city.y_km for city in CITIES if city.name != "Algiers"]


def test_route_figure_draws_a_valid_route_from_algiers_to_algiers():
    route = tuple(city.id for city in CITIES if city.name != "Algiers")
    figure = route_figure(CITIES, current_route=route)
    current_trace = next(trace for trace in figure.data if trace.name == "Current route")
    assert current_trace.x[0] == ALGIERS.x_km
    assert current_trace.y[0] == ALGIERS.y_km
    assert current_trace.x[-1] == ALGIERS.x_km
    assert current_trace.y[-1] == ALGIERS.y_km
    assert len(current_trace.x) == len(CITIES) + 1


def test_route_figure_route_order_matches_supplied_route():
    route = tuple(reversed([city.id for city in CITIES if city.name != "Algiers"]))
    full = expand_route(route, CITIES)
    figure = route_figure(CITIES, current_route=route)
    current_trace = next(trace for trace in figure.data if trace.name == "Current route")
    assert list(current_trace.x) == [city.x_km for city in full]
    assert list(current_trace.y) == [city.y_km for city in full]


def test_route_figure_best_route_is_dashed_when_different():
    route_a = tuple(city.id for city in CITIES if city.name != "Algiers")
    route_b = tuple(reversed(route_a))
    figure = route_figure(CITIES, current_route=route_a, best_route=route_b)
    best_trace = next(trace for trace in figure.data if trace.name == "Best so far")
    assert "dash" in str(best_trace.line.dash)


def test_route_figure_omits_best_trace_when_identical():
    route = tuple(city.id for city in CITIES if city.name != "Algiers")
    figure = route_figure(CITIES, current_route=route, best_route=route)
    names = [trace.name for trace in figure.data]
    assert "Best so far" not in names


def test_route_figure_puts_each_visit_number_on_its_own_city_label():
    route = tuple(
        reversed([city.id for city in CITIES if city.name != "Algiers"])
    )
    figure = route_figure(CITIES, current_route=route)
    labels = {
        (annotation.x, annotation.y): str(annotation.text)
        for annotation in figure.layout.annotations
    }

    for position, city_id in enumerate(route, start=2):
        city = next(city for city in CITIES if city.id == city_id)
        label = labels[(city.x_km, city.y_km)]
        assert city.name in label
        assert f"<sup>{position}</sup>" in label


def test_route_figure_marks_algiers_order_as_start_and_end():
    route = tuple(city.id for city in CITIES if city.name != "Algiers")
    figure = route_figure(CITIES, current_route=route)
    label = next(
        str(annotation.text)
        for annotation in figure.layout.annotations
        if annotation.x == ALGIERS.x_km and annotation.y == ALGIERS.y_km
    )

    assert f"1 ↔ {len(CITIES) + 1}" in label


def test_route_figure_labels_have_a_readable_background():
    figure = route_figure(CITIES)
    assert len(figure.layout.annotations) == len(CITIES)
    assert all(annotation.bgcolor for annotation in figure.layout.annotations)


def test_route_figure_places_arrows_on_every_long_enough_leg():
    route = tuple(city.id for city in CITIES if city.name != "Algiers")
    figure = route_figure(CITIES, current_route=route)
    arrow_trace = next(trace for trace in figure.data if trace.name == "Direction")
    tour = expand_route(route, CITIES)
    legs = list(zip(tour, tour[1:]))

    assert len(arrow_trace.x) == len(legs)

    for (start, end), x, y, angle in zip(
        legs, arrow_trace.x, arrow_trace.y, arrow_trace.marker.angle
    ):
        # Every arrow sits a fixed distance after the city it leaves, so it
        # reads as "this leg departs from here" instead of floating halfway.
        length = math.hypot(end.x_km - start.x_km, end.y_km - start.y_km)
        offset = min(ARROW_OFFSET_KM, length * 0.5)
        assert x == pytest.approx(start.x_km + (end.x_km - start.x_km) / length * offset)
        assert y == pytest.approx(start.y_km + (end.y_km - start.y_km) / length * offset)
        assert math.hypot(x - start.x_km, y - start.y_km) == pytest.approx(offset)
        assert angle == pytest.approx(
            math.degrees(math.atan2(end.x_km - start.x_km, end.y_km - start.y_km))
        )

    # The last leg is the mandatory return from the final city to Algiers.
    return_length = math.hypot(
        ALGIERS.x_km - tour[-2].x_km, ALGIERS.y_km - tour[-2].y_km
    )
    assert arrow_trace.x[-1] == pytest.approx(
        tour[-2].x_km
        + (ALGIERS.x_km - tour[-2].x_km)
        / return_length
        * min(ARROW_OFFSET_KM, return_length * 0.5)
    )


def test_route_figure_arrow_colour_differs_from_the_route_line():
    route = tuple(city.id for city in CITIES if city.name != "Algiers")
    figure = route_figure(CITIES, current_route=route)
    route_trace = next(
        trace for trace in figure.data if trace.name == "Current route"
    )
    arrow_trace = next(trace for trace in figure.data if trace.name == "Direction")

    # A white head with a dark rim stands out against the blue route line.
    assert arrow_trace.marker.color == ARROW_COLOR
    assert arrow_trace.marker.color != route_trace.line.color
    assert arrow_trace.marker.line.color == ARROW_OUTLINE
    assert arrow_trace.marker.color != arrow_trace.marker.line.color


def test_route_figure_skips_legs_too_short_for_an_arrow():
    cities = [
        City(0, "Algiers", 0.0, 0.0, 0.0, 0.0),
        City(1, "Near", 0.0, 0.0, 5.0, 0.0),
        City(2, "Far", 0.0, 0.0, 800.0, 0.0),
        City(3, "East", 0.0, 0.0, 800.0, 400.0),
    ]
    figure = route_figure(cities, current_route=(1, 2, 3))
    arrow_trace = next(trace for trace in figure.data if trace.name == "Direction")

    # Algiers -> Near is only 5 km long; an arrow there would be a smudge.
    assert len(arrow_trace.x) == 3


def test_route_patch_updates_arrows_and_city_labels():
    route = tuple(city.id for city in CITIES if city.name != "Algiers")
    stable = route_figure(CITIES, stable=True)
    assert [trace.name for trace in stable.data] == [
        "Best so far",
        "Current route",
        "Direction",
        "Cities",
        "Algiers (start / end)",
    ]

    patch = route_patch(CITIES, None, route)
    assignments = {
        tuple(operation["location"]): operation["params"]["value"]
        for operation in patch.to_plotly_json()["operations"]
    }
    arrows = assignments[("data", 2, "x")]
    assert arrows
    assert len(assignments[("data", 2, "marker", "angle")]) == len(arrows)

    annotations = assignments[("layout", "annotations")]
    assert len(annotations) == len(CITIES)
    expected_order = [
        "1 ↔ 21" if city.name == "Algiers" else str(route.index(city.id) + 2)
        for city in CITIES
    ]
    for annotation, number in zip(annotations, expected_order):
        assert f"<sup>{number}</sup>" in annotation["text"]


def test_route_patch_clears_arrows_and_numbers_without_a_route():
    patch = route_patch(CITIES, None, None)
    assignments = {
        tuple(operation["location"]): operation["params"]["value"]
        for operation in patch.to_plotly_json()["operations"]
    }
    assert assignments[("data", 2, "x")] == []
    assert assignments[("data", 2, "y")] == []
    assert assignments[("data", 2, "marker", "angle")] == []
    annotations = assignments[("layout", "annotations")]
    assert len(annotations) == len(CITIES)
    assert all("<sup>" not in annotation["text"] for annotation in annotations)


def test_convergence_figure_is_empty_before_a_run():
    figure = convergence_figure(())
    assert figure.data == ()
    assert "Run an algorithm" in str(figure.layout.annotations)


def test_convergence_figure_uses_real_progress_values():
    from dztsp.algorithms.results import SearchProgress

    progress = SearchProgress(
        evaluation=5,
        current_route=(1, 2, 3),
        current_distance=10.0,
        best_route=(1, 2, 3),
        best_distance=7.5,
    )
    figure = convergence_figure((progress,))
    assert list(figure.data[0].x) == [5]
    assert list(figure.data[0].y) == [7.5]


def test_convergence_figure_final_point_is_marked():
    from dztsp.algorithms.results import SearchProgress

    points = [
        SearchProgress(1, (1,), 5.0, (1,), 5.0),
        SearchProgress(2, (1,), 4.0, (1,), 4.0),
    ]
    figure = convergence_figure(points)
    marker_trace = figure.data[1]
    assert marker_trace.x[0] == 2
    assert marker_trace.y[0] == 4.0


def test_convergence_figure_keeps_every_best_distance_change():
    changes = {11: 990.0, 12: 970.0, 300: 940.0, 1000: 900.0}
    best_distance = 1000.0
    points = []
    for evaluation in range(1, 1001):
        best_distance = changes.get(evaluation, best_distance)
        points.append(
            SearchProgress(
                evaluation=evaluation,
                current_route=(1, 2, 3),
                current_distance=best_distance,
                best_route=(1, 2, 3),
                best_distance=best_distance,
            )
        )

    figure = convergence_figure(tuple(points))
    drawn = set(figure.data[0].x)

    assert all(evaluation in drawn for evaluation in changes)
    assert len(figure.data[0].x) <= CONVERGENCE_MAX_POINTS


def test_convergence_figure_respects_budget_when_last_change_is_not_final():
    points = [
        SearchProgress(
            evaluation=evaluation,
            current_route=(1, 2, 3),
            current_distance=1000.0 - min(evaluation, 500),
            best_route=(1, 2, 3),
            best_distance=1000.0 - min(evaluation, 500),
        )
        for evaluation in range(1, 1001)
    ]

    figure = convergence_figure(tuple(points))

    assert len(figure.data[0].x) <= CONVERGENCE_MAX_POINTS
    assert figure.data[0].x[-1] == 1000


def _long_history(count: int) -> tuple[SearchProgress, ...]:
    return tuple(
        SearchProgress(
            evaluation=index,
            current_route=(1, 2, 3),
            current_distance=1000.0 - index * 0.01,
            best_route=(1, 2, 3),
            best_distance=1000.0 - index * 0.01,
        )
        for index in range(1, count + 1)
    )


def test_convergence_figure_bounds_the_points_drawn_for_long_runs():
    history = _long_history(5000)
    figure = convergence_figure(history)

    assert len(figure.data[0].x) <= CONVERGENCE_MAX_POINTS
    assert figure.data[0].x[0] == 1
    assert figure.data[0].x[-1] == 5000
    assert figure.data[0].y[-1] == pytest.approx(history[-1].best_distance)
    assert list(figure.data[1].x) == [5000]
    assert figure.data[1].y[0] == pytest.approx(history[-1].best_distance)


def test_convergence_patch_bounds_the_payload_for_long_runs():
    history = _long_history(5000)
    patch = convergence_patch(history)
    assignments = {
        tuple(operation["location"]): operation["params"]["value"]
        for operation in patch.to_plotly_json()["operations"]
    }

    x_values = assignments[("data", 0, "x")]
    y_values = assignments[("data", 0, "y")]
    assert len(x_values) <= CONVERGENCE_MAX_POINTS
    assert len(y_values) <= CONVERGENCE_MAX_POINTS
    assert x_values[0] == 1
    assert x_values[-1] == 5000
    assert y_values[-1] == pytest.approx(history[-1].best_distance)
    assert assignments[("data", 1, "x")] == [5000]
