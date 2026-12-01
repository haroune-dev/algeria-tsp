"""Tests for Dash application construction."""

from __future__ import annotations

from dztsp import load_cities, build_distance_matrix
from dztsp_ui.algorithms import SPECS_BY_KEY
from dztsp_ui.dashboard import create_app
from dztsp_ui.layout import parameter_control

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
