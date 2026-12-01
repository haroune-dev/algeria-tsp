"""Layout construction for the DzTSP Lab dashboard."""

from __future__ import annotations

from collections.abc import Sequence

from dash import dcc, html

from dztsp.algorithms.results import SearchResult
from dztsp.data_loader import City
from dztsp.route import expand_route

from .algorithms import (
    ALGORITHM_SPECS,
    AlgorithmSpec,
    ParameterSpec,
    SPECS_BY_KEY,
    parameter_defaults,
)
from .controller import DashboardView, UiStatus
from .figures import convergence_figure, route_figure


def build_layout(
    specs: Sequence[AlgorithmSpec],
    initial_key: str,
    initial_view: DashboardView,
    cities: Sequence[City],
) -> html.Div:
    """Build the full-page dashboard layout.

    The route graph is the main stage. Settings sit in a panel that is always
    visible to its left, the convergence chart and the final summary are
    sibling tabs, and focus mode hides the header, the statistics strip and
    the settings panel so the active view can use the whole viewport.
    """
    initial_spec = SPECS_BY_KEY[initial_key]
    specs_list = list(specs)

    return html.Div(
        id="app-shell",
        className="app-shell",
        children=[
            _header(specs_list, initial_spec, initial_view),
            html.Main(
                className="dashboard",
                children=[
                    _settings_panel(specs_list, initial_spec, cities),
                    html.Section(
                        className="visual-area",
                        children=[
                            html.Div(
                                id="stats-row",
                                className="stats-grid",
                                children=stat_cards(initial_view),
                            ),
                            html.Div(
                                className="stage card",
                                children=[
                                    _stage_toolbar(),
                                    html.Div(
                                        className="stage-content",
                                        children=[
                                            html.Div(
                                                id="pane-route",
                                                className="stage-pane route-pane",
                                                children=[
                                                    dcc.Graph(
                                                        id="route-graph",
                                                        figure=route_figure(
                                                            cities,
                                                            stable=True,
                                                            current_label=(
                                                                "Current candidate"
                                                            ),
                                                            best_label="Best route",
                                                        ),
                                                        config={
                                                            "displayModeBar": True,
                                                            "displaylogo": False,
                                                            "responsive": True,
                                                        },
                                                        className="route-graph",
                                                        style={"height": "100%"},
                                                    ),
                                                    html.Div(
                                                        id="route-order",
                                                        className=(
                                                            "route-order-slot"
                                                        ),
                                                        children=route_order_panel(
                                                            _best_route_from_view(
                                                                initial_view
                                                            ),
                                                            cities,
                                                            best_distance=(
                                                                initial_view
                                                                .best_distance
                                                            ),
                                                        ),
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                id="pane-convergence",
                                                className="stage-pane",
                                                style={"display": "none"},
                                                children=[
                                                    dcc.Graph(
                                                        id="convergence-graph",
                                                        figure=convergence_figure(
                                                            (), stable=True
                                                        ),
                                                        config={
                                                            "displayModeBar": True,
                                                            "displaylogo": False,
                                                            "responsive": True,
                                                        },
                                                        className="convergence-graph",
                                                        style={"height": "100%"},
                                                    )
                                                ],
                                            ),
                                            html.Div(
                                                id="pane-summary",
                                                className=(
                                                    "stage-pane summary-pane"
                                                ),
                                                style={"display": "none"},
                                                children=[
                                                    html.Div(
                                                        id="summary-panel",
                                                        className="summary-card",
                                                        children=(
                                                            summary_placeholder()
                                                        ),
                                                    )
                                                ],
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            dcc.Interval(
                id="tick-interval",
                interval=40,
                n_intervals=0,
                disabled=True,
            ),
            dcc.Store(id="session-id", storage_type="session", data=None),
            dcc.Store(id="active-tab", data="route"),
            dcc.Store(id="tab-resize", data=0),
            dcc.Store(id="focus-resize", data=0),
        ],
    )


def parameter_group(spec: AlgorithmSpec, initial_key: str) -> html.Div:
    """Render one algorithm's parameter controls, hidden unless selected."""
    visible = spec.key == initial_key
    return html.Div(
        id=f"group-{spec.key}",
        className="parameter-group",
        style={"display": "block" if visible else "none"},
        children=[
            html.H3(spec.name, className="parameter-group-title"),
            *[
                parameter_control(spec.key, parameter)
                for parameter in spec.parameters
            ],
            (
                html.P(
                    "This algorithm has no algorithm-specific parameters.",
                    className="empty-parameters",
                )
                if not spec.parameters
                else None
            ),
        ],
    )


def parameter_control(algorithm_key: str, parameter: ParameterSpec) -> html.Div:
    """Render one numeric parameter input with its help text.

    Float parameters use ``step="any"`` and leave range checks to the server.
    The browser computes the valid ``step`` grid from ``min``; with a tiny
    minimum such as ``0.000001`` ordinary values like ``100`` or ``0.95``
    become step mismatches, and Dash then submits ``null`` for them. Integer
    parameters keep their aligned ``min``/``max``/``step`` attributes.
    """
    control_id = parameter.input_id(algorithm_key)
    is_float = parameter.kind == "float"
    return html.Div(
        className="field-group",
        children=[
            html.Label(parameter.label, htmlFor=control_id),
            dcc.Input(
                id=control_id,
                type="number",
                value=parameter.default,
                min=None if is_float else parameter.minimum,
                max=None if is_float else parameter.maximum,
                step="any" if is_float else parameter.step,
                debounce=False,
                className=(
                    "text-input parameter-float" if is_float else "text-input"
                ),
            ),
            html.Small(parameter.help_text, className="field-help"),
        ],
    )


def _header(
    specs: Sequence[AlgorithmSpec],
    initial_spec: AlgorithmSpec,
    initial_view: DashboardView,
) -> html.Header:
    return html.Header(
        className="app-header",
        children=[
            html.Div(
                className="header-main",
                children=[
                    html.Div(
                        className="brand",
                        children=[
                            html.Div("Dz", className="brand-mark"),
                            html.Div(
                                className="brand-text",
                                children=[
                                    html.H1("DzTSP Lab"),
                                    html.P("TSP Search Algorithms Laboratory"),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        className="header-field algorithm-field",
                        children=[
                            html.Span("Algorithm", className="header-label"),
                            html.Div(
                                id="algorithm-picker",
                                className="algorithm-select",
                                children=[
                                    html.Div(
                                        className="algorithm-selected",
                                        children=[
                                            html.Span(
                                                initial_spec.name,
                                                id="algorithm-current",
                                                className="algorithm-value",
                                            ),
                                            html.Span(
                                                className="algorithm-arrow",
                                                **{"aria-hidden": "true"},
                                            ),
                                        ],
                                    ),
                                    dcc.RadioItems(
                                        id="algorithm-select",
                                        options=[
                                            {
                                                "label": spec.name,
                                                "value": spec.key,
                                            }
                                            for spec in specs
                                        ],
                                        value=initial_spec.key,
                                        inputClassName="algorithm-input",
                                        labelClassName="algorithm-option",
                                        className="algorithm-options",
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        className="header-field playback-field",
                        children=[
                            html.Span("Playback", className="header-label"),
                            html.Div(
                                className="transport-cluster",
                                children=[
                                    html.Button(
                                        "Run",
                                        id="run-button",
                                        n_clicks=0,
                                        className=(
                                            "transport-button "
                                            "transport-primary"
                                        ),
                                    ),
                                    html.Button(
                                        "Pause",
                                        id="pause-button",
                                        n_clicks=0,
                                        disabled=True,
                                        className="transport-button",
                                    ),
                                    html.Button(
                                        "Resume",
                                        id="resume-button",
                                        n_clicks=0,
                                        disabled=True,
                                        className="transport-button",
                                    ),
                                    html.Button(
                                        "Step",
                                        id="step-button",
                                        n_clicks=0,
                                        disabled=True,
                                        className="transport-button",
                                    ),
                                    html.Button(
                                        "Stop",
                                        id="stop-button",
                                        n_clicks=0,
                                        disabled=True,
                                        className=(
                                            "transport-button "
                                            "transport-danger"
                                        ),
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        className="header-field speed-field",
                        children=[
                            html.Span("Speed", className="header-label"),
                            dcc.RadioItems(
                                id="speed-select",
                                options=[
                                    {"label": "Slow", "value": "Slow"},
                                    {"label": "Normal", "value": "Normal"},
                                    {"label": "Fast", "value": "Fast"},
                                    {"label": "Instant", "value": "Instant"},
                                ],
                                value=initial_view.speed,
                                inline=True,
                                inputClassName="speed-input",
                                labelClassName="speed-label",
                                className="speed-selector speed-selector-inline",
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )


def _settings_panel(
    specs: Sequence[AlgorithmSpec],
    initial_spec: AlgorithmSpec,
    cities: Sequence[City],
) -> html.Aside:
    """Render the always-visible experiment setup beside the stage."""
    return html.Aside(
        id="settings-panel",
        className="settings-panel card",
        children=[
            html.Div(
                className="panel-header",
                children=[
                    html.H2("Experiment setup"),
                    html.P(
                        "Choose an algorithm, tune its parameters, "
                        "and launch a run."
                    ),
                ],
            ),
            html.P(
                "All %d cities stay fixed." % len(cities),
                className="panel-note",
            ),
            html.Div(
                id="parameters-panel",
                className="parameters-panel",
                children=[
                    parameter_group(spec, initial_spec.key)
                    for spec in specs
                ],
            ),
            html.Div(
                className="field-group",
                children=[
                    html.Label("Randomness", htmlFor="seed-mode"),
                    dcc.RadioItems(
                        id="seed-mode",
                        options=[
                            {
                                "label": "Different every run",
                                "value": "different",
                            },
                            {"label": "Same every run", "value": "same"},
                        ],
                        value="different",
                        inputClassName="seed-mode-input",
                        labelClassName="seed-mode-label",
                        className="seed-mode-selector",
                    ),
                    html.Small(
                        "Same every run reuses seed 42, so identical "
                        "settings reproduce the identical search.",
                        className="field-help",
                    ),
                ],
            ),
        ],
    )


def _stage_toolbar() -> html.Div:
    return html.Div(
        className="stage-toolbar",
        children=[
            html.Div(
                className="stage-tabs",
                children=[
                    html.Button(
                        "Live route",
                        id="tab-route",
                        n_clicks=0,
                        className="tab-button tab-active",
                    ),
                    html.Button(
                        "Convergence",
                        id="tab-convergence",
                        n_clicks=0,
                        className="tab-button",
                    ),
                    html.Button(
                        "Summary",
                        id="tab-summary",
                        n_clicks=0,
                        className="tab-button",
                    ),
                ],
            ),
            html.Div(id="alert", className="alert alert-inline", children=""),
            html.Button(
                "Focus",
                id="focus-button",
                n_clicks=0,
                className="button button-secondary focus-button",
            ),
        ],
    )


def stat_cards(view: DashboardView) -> list[html.Div]:
    """Render the live statistics row from a dashboard view."""
    evaluations = f"{view.evaluations:,}" if view.evaluations else "0"
    current_distance = (
        f"{view.current_distance:,.1f} km"
        if view.current_distance is not None
        else "—"
    )
    best_distance = (
        f"{view.best_distance:,.1f} km"
        if view.best_distance is not None
        else "—"
    )
    elapsed = f"{view.elapsed_seconds:.2f} s"
    progress_text, progress_fraction = _progress_text(view)

    cards = [
        _stat_card("Evaluations", evaluations, "Real algorithm evaluations"),
        _stat_card("Current route", current_distance, "Best of the current state"),
        _stat_card("Best so far", best_distance, "Global best during this run"),
        _stat_card("Elapsed", elapsed, "Wall-clock execution time"),
        _stat_card(
            "Progress",
            progress_text,
            "Live playback position",
            progress_fraction,
        ),
    ]
    return cards


def _stat_card(
    label: str,
    value: str,
    meta: str,
    progress: float | None = None,
) -> html.Div:
    children = [
        html.Span(label, className="stat-label"),
        html.Span(value, className="stat-value"),
        html.Span(meta, className="stat-meta"),
    ]
    if progress is not None:
        children.append(
            html.Div(
                className="progress-track",
                children=[
                    html.Div(
                        className="progress-fill",
                        style={"width": f"{max(0.0, min(1.0, progress)) * 100:.0f}%"},
                    )
                ],
            )
        )
    return html.Div(className="stat-card", children=children)


def _progress_text(view: DashboardView) -> tuple[str, float | None]:
    if view.status is UiStatus.IDLE:
        return "Idle", None
    if view.status is UiStatus.COMPLETED:
        return "100%", 1.0

    if view.generation is not None and view.total_generations:
        return (
            f"Gen {view.generation} / {view.total_generations}",
            view.progress_fraction,
        )

    if view.progress_fraction is not None:
        return f"{view.progress_fraction * 100:.0f}%", view.progress_fraction

    return f"{view.playhead} / {view.frame_count}", None


def _best_route_from_view(view: DashboardView) -> tuple[int, ...] | None:
    """Return the tour the route panel should show for *view*."""
    if view.status is UiStatus.COMPLETED and view.result is not None:
        return view.result.best_route
    if view.progress is not None:
        return view.progress.best_route
    return None


def route_order_panel(
    route: Sequence[int] | None,
    cities: Sequence[City],
    *,
    best_distance: float | None = None,
) -> html.Div:
    """Render the best route as a wrapping chain of city names.

    The chain is display-only and uses the same route tuple as the map. It
    deliberately has no visit numbers: the map already labels every stop, and
    the panel is meant to read like a sentence. The browser wraps between legs
    when space runs out, so the panel never needs horizontal scrolling.
    """
    distance = (
        f"{best_distance:,.1f} km" if best_distance is not None else "—"
    )

    if route is None:
        body = html.P(
            "Start a run to see the best tour order here.",
            className="route-order-empty",
        )
    else:
        names = _route_names(route, cities)
        body = html.Div(
            className="route-order-chain",
            dir="ltr",
            **{"aria-label": "Best route: " + ", ".join(names)},
            children=_route_legs(names),
        )

    return html.Div(
        className="route-order-panel",
        children=[
            html.Div(
                className="route-order-heading",
                children=[
                    html.Span("Best route", className="route-order-title"),
                    html.Span(distance, className="route-order-distance"),
                ],
            ),
            body,
            html.P(
                "Algiers is fixed at the start and end of every tour.",
                className="route-order-note",
            ),
        ],
    )


def _route_legs(names: Sequence[str]) -> list[html.Span]:
    """Build wrapping ``city →`` legs, marking Algiers at both ends."""
    last_index = len(names) - 1
    legs: list[html.Span] = []

    for index, name in enumerate(names):
        classes = "route-order-city"
        if index in (0, last_index):
            classes += " route-order-endpoint"

        if index == last_index:
            legs.append(html.Span(name, className=classes))
        else:
            legs.append(
                html.Span(
                    className="route-order-leg",
                    children=[
                        html.Span(name, className=classes),
                        html.Span(
                            "→",
                            className="route-order-arrow",
                            **{"aria-hidden": "true"},
                        ),
                    ],
                )
            )

    return legs


def summary_placeholder() -> html.Div:
    return html.Div(
        className="summary-empty",
        children=[
            html.H2("Run summary"),
            html.P(
                "Run an algorithm to see its best route, configured parameters, "
                "and final statistics."
            ),
        ],
    )


def summary_panel(view: DashboardView, cities: Sequence[City]) -> html.Div:
    """Render the final (or partial) summary card."""
    if view.status is UiStatus.IDLE:
        return summary_placeholder()

    if view.status in (UiStatus.RUNNING, UiStatus.PAUSED):
        progress = view.progress
        route = None
        if progress is not None:
            route = _route_names(progress.best_route, cities)
        return html.Div(
            children=[
                html.H2("Run paused" if view.status is UiStatus.PAUSED else "Run in progress"),
                html.P(
                    "The run is paused. Best route found so far is shown below."
                    if view.status is UiStatus.PAUSED
                    else "The algorithm is still running. Best route found so far "
                    "is shown below."
                ),
                _summary_metrics(
                    algorithm_name=view.algorithm_name,
                    distance=view.best_distance or 0.0,
                    evaluations=view.evaluations,
                    generations=view.generation,
                    elapsed=view.elapsed_seconds,
                    parameters=view.parameters,
                ) if view.best_distance is not None else None,
                _route_block(route) if route else None,
            ],
        )

    if view.status is UiStatus.ERROR:
        return html.Div(
            className="summary-error",
            children=[
                html.H2("Run summary"),
                html.P("The run ended with an error."),
                html.Pre(view.error or "Unknown error", className="error-text"),
            ],
        )

    if view.status is UiStatus.STOPPED:
        progress = view.progress
        if progress is None:
            return summary_placeholder()
        route = _route_names(progress.best_route, cities)
        return html.Div(
            children=[
                html.H2("Run stopped"),
                html.P(
                    "The run was stopped by the user. The best route found so "
                    "far is shown below."
                ),
                _summary_metrics(
                    algorithm_name=view.algorithm_name,
                    distance=progress.best_distance,
                    evaluations=progress.evaluation,
                    generations=view.generation,
                    elapsed=view.elapsed_seconds,
                    parameters=view.parameters,
                ),
                _route_block(route),
                html.P(
                    "Heuristic result — not a proof of global optimality.",
                    className="summary-note",
                ),
            ],
        )

    if view.result is None:
        return summary_placeholder()

    result: SearchResult = view.result
    route = _route_names(result.best_route, cities)
    generations = result.generations if result.generations is not None else None
    return html.Div(
        children=[
            html.H2("Run summary"),
            _summary_metrics(
                algorithm_name=result.algorithm_name,
                distance=result.best_distance,
                evaluations=result.evaluations,
                generations=generations,
                elapsed=result.elapsed_seconds,
                parameters=view.parameters,
            ),
            _route_block(route),
            html.P(
                "Heuristic result — not a proof of global optimality.",
                className="summary-note",
            ),
        ],
    )


def _summary_metrics(
    *,
    algorithm_name: str,
    distance: float,
    evaluations: int,
    generations: int | None,
    elapsed: float,
    parameters: dict[str, int | float | None],
) -> html.Div:
    items = [
        ("Algorithm", algorithm_name),
        ("Best distance", f"{distance:,.3f} km"),
        ("Evaluations", f"{evaluations:,}"),
        ("Elapsed time", f"{elapsed:.3f} s"),
    ]
    if generations is not None:
        items.append(("Generations", f"{generations:,}"))

    parameter_items = []
    for key, value in parameters.items():
        if key == "seed":
            text = "random" if value is None else f"{value} (same every run)"
        elif value is None:
            text = "None"
        elif isinstance(value, float):
            text = f"{value:g}"
        else:
            text = f"{value:,}" if isinstance(value, int) else str(value)
        parameter_items.append(f"{_label_for_parameter(key)}: {text}")

    return html.Div(
        className="summary-metrics",
        children=[
            html.Div(
                className="summary-metric",
                children=[html.Span(label), html.Strong(value)],
            )
            for label, value in items
        ]
        + [
            html.Div(
                className="summary-parameters",
                children=[
                    html.Span("Configured parameters", className="summary-label"),
                    html.P(" · ".join(parameter_items)),
                ],
            )
        ],
    )


def _route_block(route_names: list[str]) -> html.Div:
    return html.Div(
        className="route-summary",
        children=[
            html.Span("Best route", className="summary-label"),
            html.P(" → ".join(route_names)),
        ],
    )


def _route_names(route: Sequence[int], cities: Sequence[City]) -> list[str]:
    return [city.name for city in expand_route(route, cities)]


def _label_for_parameter(key: str) -> str:
    labels = {
        "max_iterations": "Iterations",
        "initial_temperature": "Initial temperature",
        "cooling_rate": "Cooling rate",
        "minimum_temperature": "Minimum temperature",
        "iterations_per_temperature": "Steps per temperature",
        "tabu_tenure": "Tabu tenure",
        "population_size": "Population size",
        "generations": "Generations",
        "crossover_probability": "Crossover probability",
        "mutation_probability": "Mutation probability",
        "seed": "Seed",
    }
    return labels.get(key, key.replace("_", " ").title())
