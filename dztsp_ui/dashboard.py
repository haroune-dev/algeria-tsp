"""Dash application factory and callback wiring for DzTSP Lab."""

from __future__ import annotations

import threading
import uuid
from typing import Any

import dash
from dash import Input, Output, State, callback_context, html, no_update

from dztsp.data_loader import City, load_cities
from dztsp.distance import build_distance_matrix

from .algorithms import ALGORITHM_SPECS, SPECS_BY_KEY
from .controller import DashboardController, UiStatus
from .figures import convergence_patch, route_patch
from .layout import (
    build_layout,
    route_order_panel,
    stat_cards,
    summary_panel,
)

PROJECT_ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]

SESSION_CONTROLLERS: dict[str, DashboardController] = {}
_SESSION_LOCK = threading.Lock()


def _get_controller(
    session_id: str | None, cities: list[City], matrix
) -> DashboardController:
    if not session_id:
        session_id = "default"
    with _SESSION_LOCK:
        controller = SESSION_CONTROLLERS.get(session_id)
        if controller is None:
            controller = DashboardController(cities, matrix)
            SESSION_CONTROLLERS[session_id] = controller
    return controller


PARAMETER_IDS: list[str] = [
    "param-random_search-max_iterations",
    "param-simulated_annealing-initial_temperature",
    "param-simulated_annealing-cooling_rate",
    "param-simulated_annealing-minimum_temperature",
    "param-simulated_annealing-iterations_per_temperature",
    "param-simulated_annealing-stagnation_fraction",
    "param-tabu_search-max_iterations",
    "param-tabu_search-tabu_tenure",
    "param-genetic_algorithm-population_size",
    "param-genetic_algorithm-generations",
    "param-genetic_algorithm-crossover_probability",
    "param-genetic_algorithm-mutation_probability",
]

# Random search and the GA show the global best as the main line. Their
# "current" candidate changes on almost every frame and would otherwise turn
# the map into a flickering slideshow.
CALM_CURRENT_ALGORITHMS = {"random_search", "genetic_algorithm"}


def create_app(controller: DashboardController | None = None) -> dash.Dash:
    """Create a configured Dash application."""
    if controller is None:
        cities = load_cities()
        matrix = build_distance_matrix(cities)
        default_controller = DashboardController(cities, matrix)
    else:
        cities = list(controller.cities)
        matrix = controller.distance_matrix
        default_controller = controller
    initial_view = default_controller.view()

    app = dash.Dash(
        __name__,
        title="DzTSP Lab",
        description="Travelling Salesperson Problem search algorithms laboratory",
        assets_folder=str(PROJECT_ROOT / "assets"),
        suppress_callback_exceptions=True,
        meta_tags=[
            {"name": "viewport", "content": "width=device-width, initial-scale=1"}
        ],
    )

    app.layout = build_layout(
        ALGORITHM_SPECS,
        default_controller.algorithm_key,
        initial_view,
        cities,
    )

    _register_callbacks(app, cities, matrix, default_controller)
    app._dztsp_default_controller = default_controller
    return app


def _register_callbacks(
    app: dash.Dash, cities: list[City], matrix, default_controller=None
) -> None:
    specs_by_key = SPECS_BY_KEY

    def _controller_for(session_id):
        if default_controller is not None:
            return default_controller
        return _get_controller(session_id, cities, matrix)

    @app.callback(
        Output("session-id", "data"),
        Input("session-id", "modified_timestamp"),
        State("session-id", "data"),
        prevent_initial_call=False,
    )
    def _ensure_session_id(_timestamp, current_value):
        if current_value:
            return current_value
        return str(uuid.uuid4())

    @app.callback(
        Output("group-random_search", "style"),
        Output("group-local_search", "style"),
        Output("group-hill_climbing", "style"),
        Output("group-simulated_annealing", "style"),
        Output("group-tabu_search", "style"),
        Output("group-genetic_algorithm", "style"),
        Output("algorithm-current", "children"),
        Output("alert", "children", allow_duplicate=True),
        Input("algorithm-select", "value"),
        prevent_initial_call=True,
    )
    def _update_algorithm_panel(selected_key: str):
        spec = specs_by_key[selected_key]
        return (
            _group_style(selected_key, "random_search"),
            _group_style(selected_key, "local_search"),
            _group_style(selected_key, "hill_climbing"),
            _group_style(selected_key, "simulated_annealing"),
            _group_style(selected_key, "tabu_search"),
            _group_style(selected_key, "genetic_algorithm"),
            spec.name,
            "",
        )

    @app.callback(
        Output("pane-route", "style"),
        Output("pane-convergence", "style"),
        Output("pane-summary", "style"),
        Output("tab-route", "className"),
        Output("tab-convergence", "className"),
        Output("tab-summary", "className"),
        Output("active-tab", "data"),
        Input("tab-route", "n_clicks"),
        Input("tab-convergence", "n_clicks"),
        Input("tab-summary", "n_clicks"),
        prevent_initial_call=True,
    )
    def _switch_tab(_route_clicks, _convergence_clicks, _summary_clicks):
        active = {
            "tab-route": "route",
            "tab-convergence": "convergence",
            "tab-summary": "summary",
        }.get(callback_context.triggered_id, "route")

        def pane(name: str) -> dict[str, str]:
            # An active pane must not force a display mode: the route pane uses
            # CSS grid on wide screens and a flex column on tablets. Writing
            # display:block here would override both.
            return _pane_style(active, name)

        def tab_class(name: str) -> str:
            return "tab-button tab-active" if name == active else "tab-button"

        return (
            pane("route"),
            pane("convergence"),
            pane("summary"),
            tab_class("route"),
            tab_class("convergence"),
            tab_class("summary"),
            active,
        )

    @app.callback(
        Output("app-shell", "className"),
        Output("focus-button", "children"),
        Input("focus-button", "n_clicks"),
        State("app-shell", "className"),
        prevent_initial_call=True,
    )
    def _toggle_focus(_clicks, current_classes):
        classes = (current_classes or "app-shell").split()
        if "focus-mode" in classes:
            classes.remove("focus-mode")
            label = "Focus"
        else:
            classes.append("focus-mode")
            label = "Exit focus"
        return " ".join(classes), label

    @app.callback(
        Output("stats-row", "children"),
        Output("route-graph", "figure"),
        Output("convergence-graph", "figure"),
        Output("summary-panel", "children"),
        Output("alert", "children"),
        Output("run-button", "disabled"),
        Output("pause-button", "disabled"),
        Output("resume-button", "disabled"),
        Output("stop-button", "disabled"),
        Output("step-button", "disabled"),
        Output("algorithm-select", "disabled"),
        Output("algorithm-picker", "className"),
        Output("tick-interval", "disabled"),
        Output("route-order", "children"),
        Input("run-button", "n_clicks"),
        Input("pause-button", "n_clicks"),
        Input("resume-button", "n_clicks"),
        Input("stop-button", "n_clicks"),
        Input("step-button", "n_clicks"),
        Input("tick-interval", "n_intervals"),
        Input("speed-select", "value"),
        State("session-id", "data"),
        State("algorithm-select", "value"),
        State("seed-mode", "value"),
        *[
            State(parameter_id, "value")
            for parameter_id in PARAMETER_IDS
        ],
        prevent_initial_call=True,
    )
    def _handle_interaction(
        _run_clicks,
        _pause_clicks,
        _resume_clicks,
        _stop_clicks,
        _step_clicks,
        _tick_count,
        speed_value,
        session_id,
        selected_algorithm,
        seed_mode,
        *parameter_values,
    ):
        controller = _controller_for(session_id)
        triggered_id = callback_context.triggered_id

        if triggered_id == "speed-select":
            try:
                controller.set_speed(speed_value)
            except ValueError as error:
                return _render(controller, cities, alert=str(error))
            return no_update

        if triggered_id == "tick-interval":
            changed = controller.tick()
            # When the run is no longer running (finished, stopped or paused),
            # a client that did not receive that final frame keeps polling and
            # would stay frozen on its last played frame forever. Re-send the
            # full state so every open page catches up; the interval is
            # disabled by that same render, so this happens once per client.
            if not changed and controller.status is UiStatus.RUNNING:
                return no_update
            return _render(controller, cities)

        if triggered_id == "run-button":
            raw_values = _raw_values_from_inputs(
                selected_algorithm, seed_mode, parameter_values
            )
            try:
                # The UI can show a speed that the server never received if a
                # value did not change (for example after reloading a page
                # while another page had switched to Instant). Re-apply the
                # visible speed when Run is pressed so playback always honors
                # the setting the user sees.
                controller.set_speed(speed_value)
                controller.start_run(selected_algorithm, raw_values)
            except (ValueError, RuntimeError) as error:
                return _render(controller, cities, alert=str(error))
            return _render(controller, cities, alert="")

        if triggered_id == "pause-button":
            controller.pause()
            return _render(controller, cities, alert="")

        if triggered_id == "resume-button":
            controller.resume()
            return _render(controller, cities, alert="")

        if triggered_id == "stop-button":
            controller.stop()
            return _render(controller, cities, alert="")

        if triggered_id == "step-button":
            controller.step()
            return _render(controller, cities, alert="")

        return no_update

    # Resize the Plotly canvas after a tab switch or after focus mode changes
    # the available width/height. These are visual-only clientside callbacks.
    app.clientside_callback(
        """
        function(tab) {
            setTimeout(function() {
                var ids = {
                    route: 'route-graph',
                    convergence: 'convergence-graph'
                };
                var id = ids[tab];
                if (!id) { return; }
                var element = document.getElementById(id);
                if (element && window.Plotly) {
                    window.Plotly.Plots.resize(element);
                }
            }, 80);
            return tab;
        }
        """,
        Output("tab-resize", "data"),
        Input("active-tab", "data"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        """
        function(className) {
            setTimeout(function() {
                ['route-graph', 'convergence-graph'].forEach(function(id) {
                    var element = document.getElementById(id);
                    if (element && window.Plotly) {
                        window.Plotly.Plots.resize(element);
                    }
                });
            }, 120);
            return className;
        }
        """,
        Output("focus-resize", "data"),
        Input("app-shell", "className"),
        prevent_initial_call=True,
    )


def _raw_values_from_inputs(
    selected_algorithm: str,
    seed_mode: Any,
    parameter_values: tuple[Any, ...],
) -> dict[str, Any]:
    raw: dict[str, Any] = {"seed_mode": seed_mode}
    spec = SPECS_BY_KEY[selected_algorithm]
    id_to_value = dict(zip(PARAMETER_IDS, parameter_values))

    for parameter in spec.parameters:
        control_id = parameter.input_id(selected_algorithm)
        if control_id in id_to_value:
            raw[parameter.key] = id_to_value[control_id]
    return raw


def _group_style(selected_key: str, group_key: str) -> dict[str, str]:
    return {"display": "block" if selected_key == group_key else "none"}


def _pane_style(active: str, pane: str) -> dict[str, str]:
    """Return the inline style for a tab pane.

    The active pane deliberately gets no display property: the route pane has
    its own responsive grid/flex layout, and an inline ``display:block`` would
    override it after the first tab switch.
    """
    return {} if active == pane else {"display": "none"}


def _render(
    controller: DashboardController,
    cities: list[City],
    alert: str | None = None,
) -> tuple:
    view = controller.view()
    status = view.status

    if alert is None:
        if status is UiStatus.ERROR and view.error:
            alert = view.error
        else:
            alert = ""

    current_route, best_route = controller.display_routes(view)
    primary_route = best_route if best_route is not None else current_route
    candidate_route = current_route if best_route is not None else None
    # The current candidate is always drawn faintly while a run is active so
    # the viewer can see the search move between routes on every frame, even
    # for algorithms whose global best changes only rarely.
    show_current = status in (UiStatus.RUNNING, UiStatus.PAUSED)
    route_update = route_patch(
        cities,
        candidate_route,
        primary_route,
        show_current=show_current,
    )

    convergence_history = controller.history_for_display()
    best_distance = view.best_distance
    if status is UiStatus.COMPLETED and view.result is not None:
        best_distance = view.result.best_distance
    convergence_update = convergence_patch(
        convergence_history,
        best_distance=best_distance,
    )

    summary = summary_panel(view, cities)
    stats = stat_cards(view)
    route_order = route_order_panel(
        primary_route,
        cities,
        best_distance=best_distance,
    )

    active = status in (UiStatus.RUNNING, UiStatus.PAUSED)
    return (
        stats,
        route_update,
        convergence_update,
        summary,
        alert,
        active,
        status is not UiStatus.RUNNING,
        status is not UiStatus.PAUSED,
        status not in (UiStatus.RUNNING, UiStatus.PAUSED),
        status is not UiStatus.PAUSED,
        active,
        "algorithm-select is-disabled" if active else "algorithm-select",
        status is not UiStatus.RUNNING,
        route_order,
    )
