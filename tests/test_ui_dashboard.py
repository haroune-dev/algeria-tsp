"""Tests for Dash application construction."""

from __future__ import annotations

from dztsp import load_cities, build_distance_matrix, expand_route
from dztsp_ui.algorithms import SPECS_BY_KEY
from dztsp_ui.controller import DashboardController
from dztsp_ui.dashboard import PARAMETER_IDS, _pane_style, _render, create_app
from dztsp_ui.layout import parameter_control, route_order_panel, stat_cards

CITIES = load_cities()
MATRIX = build_distance_matrix(CITIES)


def test_create_app_initializes_successfully():
    app = create_app()
    assert app.title == "DzTSP Lab"
    assert app.layout is not None


def test_algorithm_selector_contains_all_six_algorithms():
    app = create_app()
    layout_str = str(app.layout)
    for name in [
        "Random Search",
        "Local Search",
        "Hill Climbing",
        "Simulated Annealing",
        "Tabu Search",
        "Genetic Algorithm",
    ]:
        assert name in layout_str


def test_layout_contains_route_and_convergence_graphs():
    app = create_app()
    ids = []

    def collect(node):
        iid = getattr(node, "id", None)
        if isinstance(iid, str):
            ids.append(iid)
        for child in getattr(node, "children", []) or []:
            if isinstance(child, (list, tuple)):
                for item in child:
                    collect(item)
            else:
                collect(child)

    collect(app.layout)
    assert "route-graph" in ids
    assert "convergence-graph" in ids
    assert "route-order" in ids
    assert "tick-interval" in ids
    assert "session-id" in ids


def test_default_controller_is_idle():
    app = create_app()
    controller = app._dztsp_default_controller
    assert controller.view().status.value == "Idle"


def test_layout_mentions_city_count_dynamically():
    app = create_app()
    assert "All %d cities stay fixed." % len(CITIES) in str(app.layout)


def test_float_parameter_inputs_accept_any_decimal_value():
    for spec in SPECS_BY_KEY.values():
        for parameter in spec.parameters:
            control = parameter_control(spec.key, parameter)
            input_component = control.children[1]

            if parameter.kind == "float":
                # Free-form decimals: no browser step grid and no HTML range
                # rejection, so Dash never replaces the typed value with null.
                assert input_component.step == "any"
                assert input_component.min is None
                assert input_component.max is None
                assert "parameter-float" in input_component.className
            else:
                assert input_component.step == parameter.step
                assert input_component.min == parameter.minimum
                assert input_component.max == parameter.maximum
                assert input_component.className == "text-input"


def _walk_components(node):
    yield node
    children = getattr(node, "children", None)
    if isinstance(children, (list, tuple)):
        for child in children:
            yield from _walk_components(child)
    elif children is not None:
        yield from _walk_components(children)


def _components_with_class(root, class_name):
    matches = []
    for component in _walk_components(root):
        classes = getattr(component, "className", None)
        if isinstance(classes, str) and class_name in classes.split():
            matches.append(component)
    return matches


def test_route_order_panel_wraps_the_best_route_without_visit_numbers():
    route = tuple(
        reversed([city.id for city in CITIES if city.name != "Algiers"])
    )
    panel = route_order_panel(route, CITIES, best_distance=1234.5)

    chain = _components_with_class(panel, "route-order-chain")
    assert len(chain) == 1
    assert chain[0].dir == "ltr"

    expected = [city.name for city in expand_route(route, CITIES)]
    city_names = _components_with_class(chain[0], "route-order-city")
    assert [city.children for city in city_names] == expected
    assert not any(
        any(character.isdigit() for character in str(city.children))
        for city in city_names
    )

    arrows = _components_with_class(chain[0], "route-order-arrow")
    assert len(arrows) == len(expected) - 1
    assert all(arrow.children == "→" for arrow in arrows)

    endpoints = _components_with_class(chain[0], "route-order-endpoint")
    assert [endpoint.children for endpoint in endpoints] == [
        "Algiers",
        "Algiers",
    ]

    distance = _components_with_class(panel, "route-order-distance")
    assert distance[0].children == "1,234.5 km"


def test_route_order_panel_has_an_idle_placeholder():
    panel = route_order_panel(None, CITIES)

    assert len(_components_with_class(panel, "route-order-empty")) == 1
    assert not _components_with_class(panel, "route-order-chain")
    distance = _components_with_class(panel, "route-order-distance")
    assert distance[0].children == "—"


def test_active_tab_pane_does_not_override_its_layout():
    # The route pane is a CSS grid on desktop and a flex column on tablets.
    # Tab switching must not leave an inline display:block behind.
    assert _pane_style("route", "route") == {}
    assert _pane_style("route", "convergence") == {"display": "none"}
    assert _pane_style("summary", "route") == {"display": "none"}


def test_render_includes_the_route_order_panel():
    controller = DashboardController(CITIES, MATRIX)
    rendered = _render(controller, list(CITIES))

    assert any(
        getattr(component, "className", "") == "route-order-panel"
        for component in rendered
    )


def test_stats_row_has_only_the_global_metrics():
    controller = DashboardController(CITIES, MATRIX)
    cards = stat_cards(controller.view())
    labels = [card.children[0].children for card in cards]

    assert labels == ["Evaluations", "Elapsed", "Progress"]


def test_simulated_annealing_stagnation_fraction_is_hidden_from_ui():
    app = create_app()
    layout_str = str(app.layout)
    assert "param-simulated_annealing-stagnation_fraction" not in PARAMETER_IDS
    assert "param-simulated_annealing-stagnation_fraction" not in layout_str
    assert "Stagnation fraction" not in layout_str
