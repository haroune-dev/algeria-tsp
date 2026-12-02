"""Plotly figures for the DzTSP Lab dashboard.

Both figures are built from the real route and progress records produced by
the algorithms. No route is generated for display, and no distance is
recomputed here.

The ``stable`` variants keep a fixed trace order so the dashboard can update
only the coordinates with :class:`dash.Patch` instead of rebuilding the whole
figure on every playback tick.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import plotly.graph_objects as go
from dash import Patch

from dztsp.algorithms.results import SearchProgress
from dztsp.data_loader import ALGIERS_NAME, City
from dztsp.route import expand_route

COLOR_BACKGROUND = "rgba(0,0,0,0)"
COLOR_GRID = "#e8edf4"
COLOR_AXIS = "#64748b"
COLOR_CITY = "#334155"
COLOR_ALGIERS = "#e11d48"
COLOR_CURRENT = "#94a3b8"
COLOR_BEST = "#2563eb"
COLOR_CONVERGENCE = "#059669"
COLOR_ORDER = "#1e293b"

CITY_MARKER_SIZE = 9
CITY_LABEL_SIZE = 11
ALGIERS_LABEL_SIZE = 12
ARROW_SIZE = 15
# A white head with a dark blue rim reads as a break in the blue route line,
# so the direction is visible at a glance without another palette colour.
ARROW_COLOR = "#ffffff"
ARROW_OUTLINE = "#1e40af"
ARROW_OUTLINE_WIDTH = 2.0
ARROW_OFFSET_KM = 40.0
MIN_ARROW_LEG_FRACTION = 0.04
BEST_LINE_WIDTH = 3.2
CURRENT_LINE_WIDTH = 1.3
LABEL_BACKGROUND = "rgba(255,255,255,0.86)"
LABEL_COLOR = "#334155"
PLOT_PADDING_KM = 28.0
ROUTE_HOVER = "<b>%{text}</b><br>x = %{x:.1f} km<br>y = %{y:.1f} km<extra></extra>"

# The convergence chart is a shape, not a data table. Algorithms such as Tabu
# Search record one progress snapshot per evaluation (17k+ by default), so
# sending the whole history on every 40 ms playback tick produced ~450 KB
# responses and backed up the Dash callback queue. The full history stays on
# the result; this only bounds what is drawn.
CONVERGENCE_MAX_POINTS = 400

# Hand-tuned label sides for the dense north / centre clusters. Every city is
# still labelled; these offsets only keep neighbouring names from overlapping.
# Anchor and pixel offset for each city label. Labels are annotations, so the
# offsets are exact and do not drift with the figure size: a name never slides
# into the visit number of a neighbouring city.
LABEL_PLACEMENTS: dict[str, tuple[str, str, int, int]] = {
    # city: (xanchor, yanchor, xshift, yshift)
    "Algiers": ("left", "bottom", 8, 6),
    "Blida": ("right", "middle", -10, 0),
    "Médéa": ("right", "top", -10, -4),
    "Sétif": ("left", "bottom", 8, 6),
    "Bordj Bou Arréridj": ("right", "top", -10, -4),
    "Béjaïa": ("left", "bottom", 8, 6),
    "Tizi Ouzou": ("right", "top", -10, -4),
    "Constantine": ("left", "top", 8, -6),
    "Skikda": ("left", "top", 8, -6),
    "Annaba": ("right", "bottom", -8, 6),
    "Batna": ("left", "bottom", 8, 6),
    "Biskra": ("left", "top", 8, -6),
    "El Oued": ("left", "top", 8, -6),
    "Mostaganem": ("left", "top", 8, -6),
    "Mascara": ("left", "top", 8, -6),
    "Oran": ("left", "bottom", 8, 6),
    "Sidi Bel Abbès": ("right", "bottom", -8, 6),
    "Tlemcen": ("left", "top", 8, -6),
    "Chlef": ("left", "bottom", 8, 6),
    "Jijel": ("right", "top", -10, -4),
}
DEFAULT_PLACEMENT: tuple[str, str, int, int] = ("center", "bottom", 0, 8)


def route_figure(
    cities: Sequence[City],
    current_route: Sequence[int] | None = None,
    best_route: Sequence[int] | None = None,
    *,
    current_label: str = "Current route",
    best_label: str = "Best so far",
    stable: bool = False,
) -> go.Figure:
    """Build the Cartesian city/route visualization.

    All cities use their dataset ``x_km`` and ``y_km`` coordinates. Each route
    is expanded with :func:`dztsp.route.expand_route`, so the drawn line always
    starts and ends at Algiers.

    City names are layout annotations that carry their own visit number, so a
    name can never overlap its number, and each label sits on a light
    background above the route lines. Direction arrows are white with a dark
    blue rim, and each one sits close to the city it leaves, so an arrow never
    hides in the blue line nor piles up with the arrows of other legs around a
    crossing point.

    When ``stable`` is true the figure always contains five traces in this
    order: best route, current candidate, direction arrows, cities, Algiers.
    The dashboard can then patch the dynamic traces without touching the static
    layers.
    """
    figure = go.Figure()
    primary_route = best_route if best_route is not None else current_route

    if stable:
        best_x, best_y, best_names = _route_arrays(best_route, cities)
        figure.add_trace(
            go.Scatter(
                x=best_x,
                y=best_y,
                mode="lines",
                name=best_label,
                text=best_names,
                line=dict(color=COLOR_BEST, width=BEST_LINE_WIDTH),
                hovertemplate=ROUTE_HOVER,
                legendrank=1,
                showlegend=bool(best_x),
            )
        )

        current_x, current_y, current_names = _route_arrays(
            current_route, cities
        )
        figure.add_trace(
            go.Scatter(
                x=current_x,
                y=current_y,
                mode="lines",
                name=current_label,
                text=current_names,
                line=dict(
                    color=COLOR_CURRENT,
                    width=CURRENT_LINE_WIDTH,
                    dash="dot",
                ),
                hoverinfo="skip",
                legendrank=2,
                showlegend=bool(current_x),
            )
        )
    else:
        if current_route is not None:
            route_x, route_y, route_names = _route_coordinates(
                current_route, cities
            )
            figure.add_trace(
                go.Scatter(
                    x=route_x,
                    y=route_y,
                    mode="lines",
                    name=current_label,
                    text=route_names,
                    line=dict(color=COLOR_BEST, width=2.6),
                    hovertemplate=ROUTE_HOVER,
                    legendrank=1,
                )
            )

        if (
            best_route is not None
            and (
                current_route is None
                or tuple(best_route) != tuple(current_route)
            )
        ):
            best_x, best_y, best_names = _route_coordinates(best_route, cities)
            figure.add_trace(
                go.Scatter(
                    x=best_x,
                    y=best_y,
                    mode="lines",
                    name=best_label,
                    text=best_names,
                    line=dict(color="#d97706", width=1.8, dash="dash"),
                    hovertemplate=ROUTE_HOVER,
                    legendrank=2,
                )
            )

    arrow_x, arrow_y, arrow_angles = _segment_arrows(primary_route, cities)
    figure.add_trace(
        go.Scatter(
            x=arrow_x,
            y=arrow_y,
            mode="markers",
            marker=dict(
                symbol="arrow",
                size=ARROW_SIZE,
                angle=arrow_angles,
                angleref="up",
                color=ARROW_COLOR,
                line=dict(color=ARROW_OUTLINE, width=ARROW_OUTLINE_WIDTH),
            ),
            name="Direction",
            hoverinfo="skip",
            cliponaxis=False,
            showlegend=False,
        )
    )

    other_cities = [city for city in cities if city.name != ALGIERS_NAME]
    figure.add_trace(
        go.Scatter(
            x=[city.x_km for city in other_cities],
            y=[city.y_km for city in other_cities],
            mode="markers",
            text=[city.name for city in other_cities],
            marker=dict(
                size=CITY_MARKER_SIZE,
                color=COLOR_CITY,
                line=dict(color="white", width=1.5),
            ),
            name="Cities",
            hovertemplate=ROUTE_HOVER,
            cliponaxis=False,
            legendrank=3,
        )
    )

    algiers = next((city for city in cities if city.name == ALGIERS_NAME), None)
    if algiers is not None:
        figure.add_trace(
            go.Scatter(
                x=[algiers.x_km],
                y=[algiers.y_km],
                mode="markers",
                marker=dict(
                    size=18,
                    color=COLOR_ALGIERS,
                    symbol="star",
                    line=dict(color="white", width=1.5),
                ),
                name="Algiers (start / end)",
                hovertemplate=(
                    "<b>Algiers</b><br>"
                    "x = %{x:.1f} km<br>y = %{y:.1f} km<extra></extra>"
                ),
                cliponaxis=False,
                legendrank=4,
            )
        )

    xs = [city.x_km for city in cities]
    ys = [city.y_km for city in cities]
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor=COLOR_BACKGROUND,
        plot_bgcolor="white",
        margin=dict(l=38, r=18, t=12, b=40),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.0,
            x=0,
            font=dict(size=11, color="#475569"),
            bgcolor="rgba(255,255,255,0.88)",
            borderwidth=0,
        ),
        annotations=_city_annotations(cities, primary_route),
        xaxis=dict(
            title=dict(text="x (km)", font=dict(size=12, color=COLOR_AXIS)),
            gridcolor=COLOR_GRID,
            zeroline=False,
            tickfont=dict(size=11, color=COLOR_AXIS),
            range=[
                min(xs) - PLOT_PADDING_KM,
                max(xs) + PLOT_PADDING_KM,
            ],
            # Keep the requested km range instead of letting Plotly widen it
            # to fill a wide panel: the frame stops at the cities, and the
            # surplus width becomes a centred margin.
            constrain="domain",
        ),
        yaxis=dict(
            title=dict(text="y (km)", font=dict(size=12, color=COLOR_AXIS)),
            gridcolor=COLOR_GRID,
            zeroline=False,
            tickfont=dict(size=11, color=COLOR_AXIS),
            range=[
                min(ys) - PLOT_PADDING_KM,
                max(ys) + PLOT_PADDING_KM,
            ],
            scaleanchor="x",
            scaleratio=1,
            constrain="domain",
        ),
        hovermode="closest",
        uirevision="dztsp-route",
    )
    return figure


def route_patch(
    cities: Sequence[City],
    current_route: Sequence[int] | None,
    best_route: Sequence[int] | None,
    *,
    show_current: bool = True,
) -> Patch:
    """Build a patch for a ``route_figure(..., stable=True)`` figure.

    Trace 0 is the best route, trace 1 the current candidate, trace 2 the
    direction arrows, and traces 3 and 4 are the static city and Algiers
    markers. The city labels and their visit numbers live in
    ``layout.annotations`` and follow the best route.
    """
    patch = Patch()

    if best_route is not None:
        best_x, best_y, best_names = _route_arrays(best_route, cities)
        patch["data"][0]["x"] = best_x
        patch["data"][0]["y"] = best_y
        patch["data"][0]["text"] = best_names
        patch["data"][0]["showlegend"] = True
    else:
        patch["data"][0]["x"] = []
        patch["data"][0]["y"] = []
        patch["data"][0]["text"] = []
        patch["data"][0]["showlegend"] = False

    current_is_distinct = (
        show_current
        and current_route is not None
        and (
            best_route is None
            or tuple(current_route) != tuple(best_route)
        )
    )
    if current_is_distinct:
        current_x, current_y, current_names = _route_arrays(
            current_route, cities
        )
        patch["data"][1]["x"] = current_x
        patch["data"][1]["y"] = current_y
        patch["data"][1]["text"] = current_names
        patch["data"][1]["showlegend"] = True
    else:
        patch["data"][1]["x"] = []
        patch["data"][1]["y"] = []
        patch["data"][1]["text"] = []
        patch["data"][1]["showlegend"] = False

    emphasis_route = best_route if best_route is not None else current_route
    arrow_x, arrow_y, arrow_angles = _segment_arrows(emphasis_route, cities)
    patch["data"][2]["x"] = arrow_x
    patch["data"][2]["y"] = arrow_y
    patch["data"][2]["marker"]["angle"] = arrow_angles
    patch["layout"]["annotations"] = _city_annotations(cities, emphasis_route)

    return patch


def _display_history(
    history: Sequence[SearchProgress],
    max_points: int = CONVERGENCE_MAX_POINTS,
) -> tuple[SearchProgress, ...]:
    """Return a bounded view of the run history that keeps every improvement.

    The first and last records are always kept, and every record where
    ``best_distance`` changed is kept at its real evaluation. The remaining
    budget is filled with evenly spaced samples, so the curve stays bounded
    without moving or merging the steps of the best-so-far distance.
    """
    total = len(history)
    if total <= max_points:
        return tuple(history)
    if max_points <= 1:
        return (history[0],)

    change_indices = [0]
    for index in range(1, total):
        if history[index].best_distance != history[index - 1].best_distance:
            change_indices.append(index)

    if len(change_indices) >= max_points:
        # Reserve one slot for the final record so the budget is never
        # exceeded even when every evaluation improves the best distance.
        keep = max_points - 1
        if keep == 1:
            indices = {change_indices[0]}
        else:
            step = (len(change_indices) - 1) / (keep - 1)
            indices = {
                change_indices[round(index * step)]
                for index in range(keep)
            }
        indices.add(total - 1)
        return tuple(history[index] for index in sorted(indices))

    indices = set(change_indices)
    indices.add(total - 1)
    remaining = max_points - len(indices)
    if remaining > 0:
        step = (total - 1) / (remaining + 1)
        for sample in range(1, remaining + 1):
            indices.add(min(total - 1, round(sample * step)))
    return tuple(history[index] for index in sorted(indices))


def convergence_figure(
    history: Sequence[SearchProgress],
    *,
    best_distance: float | None = None,
    stable: bool = False,
) -> go.Figure:
    """Build the best-so-far distance chart from actual progress records.

    Long histories are sampled to ``CONVERGENCE_MAX_POINTS`` for display; the
    underlying progress records are never modified.

    When ``stable`` is true the figure always contains two traces (line and
    latest marker) plus one annotation, ready for :func:`convergence_patch`.
    """
    figure = go.Figure()

    if not history:
        if stable:
            figure.add_trace(_empty_convergence_line())
            figure.add_trace(_empty_convergence_marker())
        figure.add_annotation(
            text="Run an algorithm to see the best-so-far curve.",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
            font=dict(size=13, color="#94a3b8"),
        )
        figure.update_layout(
            template="plotly_white",
            paper_bgcolor=COLOR_BACKGROUND,
            plot_bgcolor="white",
            margin=dict(l=58, r=24, t=36, b=46),
            showlegend=False,
            xaxis=dict(
                title=dict(
                    text="Evaluations", font=dict(size=12, color=COLOR_AXIS)
                ),
                range=[0, 1],
                gridcolor=COLOR_GRID,
                zeroline=False,
                tickfont=dict(size=11, color=COLOR_AXIS),
            ),
            yaxis=dict(
                title=dict(
                    text="Best distance (km)",
                    font=dict(size=12, color=COLOR_AXIS),
                ),
                range=[0, 1],
                gridcolor=COLOR_GRID,
                zeroline=False,
                tickfont=dict(size=11, color=COLOR_AXIS),
            ),
        )
        return figure

    displayed = _display_history(history)
    evaluations = [snapshot.evaluation for snapshot in displayed]
    distances = [snapshot.best_distance for snapshot in displayed]
    final_best = distances[-1] if best_distance is None else best_distance

    figure.add_trace(_convergence_line(evaluations, distances))
    figure.add_trace(_convergence_marker(evaluations, distances))
    figure.add_annotation(
        text=f"Best so far: <b>{final_best:,.2f} km</b>",
        x=0.01,
        y=1.0,
        xref="paper",
        yref="paper",
        xanchor="left",
        yanchor="bottom",
        showarrow=False,
        font=dict(size=12, color="#047857"),
        bgcolor="rgba(236,253,245,0.92)",
        borderpad=5,
    )
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor=COLOR_BACKGROUND,
        plot_bgcolor="white",
        margin=dict(l=58, r=24, t=36, b=46),
        showlegend=False,
        xaxis=dict(
            title=dict(
                text="Evaluations", font=dict(size=12, color=COLOR_AXIS)
            ),
            gridcolor=COLOR_GRID,
            zeroline=False,
            tickfont=dict(size=11, color=COLOR_AXIS),
            range=[0, max(1, evaluations[-1]) * 1.02],
            separatethousands=True,
        ),
        yaxis=dict(
            title=dict(
                text="Best distance (km)", font=dict(size=12, color=COLOR_AXIS)
            ),
            gridcolor=COLOR_GRID,
            zeroline=False,
            tickfont=dict(size=11, color=COLOR_AXIS),
            range=_y_range(distances),
            separatethousands=True,
        ),
        hovermode="closest",
        uirevision="dztsp-convergence",
    )
    return figure


def convergence_patch(
    history: Sequence[SearchProgress],
    *,
    best_distance: float | None = None,
) -> Patch:
    """Build a patch for a ``convergence_figure(..., stable=True)`` figure.

    The history is sampled to ``CONVERGENCE_MAX_POINTS`` so a long run does not
    serialize its entire evaluation list on every playback tick.
    """
    patch = Patch()

    if not history:
        patch["data"][0]["x"] = []
        patch["data"][0]["y"] = []
        patch["data"][1]["x"] = []
        patch["data"][1]["y"] = []
        patch["layout"]["annotations"][0]["text"] = (
            "Run an algorithm to see the best-so-far curve."
        )
        patch["layout"]["annotations"][0]["x"] = 0.5
        patch["layout"]["annotations"][0]["y"] = 0.5
        patch["layout"]["annotations"][0]["xanchor"] = "center"
        patch["layout"]["annotations"][0]["yanchor"] = "middle"
        patch["layout"]["annotations"][0]["font"] = {
            "size": 13,
            "color": "#94a3b8",
        }
        patch["layout"]["annotations"][0]["bgcolor"] = "rgba(0,0,0,0)"
        patch["layout"]["annotations"][0]["borderpad"] = 0
        patch["layout"]["xaxis"]["range"] = [0, 1]
        patch["layout"]["yaxis"]["range"] = [0, 1]
        return patch

    displayed = _display_history(history)
    evaluations = [snapshot.evaluation for snapshot in displayed]
    distances = [snapshot.best_distance for snapshot in displayed]
    final_best = distances[-1] if best_distance is None else best_distance

    patch["data"][0]["x"] = evaluations
    patch["data"][0]["y"] = distances
    patch["data"][1]["x"] = [evaluations[-1]]
    patch["data"][1]["y"] = [distances[-1]]
    patch["layout"]["showlegend"] = False
    patch["layout"]["annotations"][0]["text"] = (
        f"Best so far: <b>{final_best:,.2f} km</b>"
    )
    patch["layout"]["annotations"][0]["x"] = 0.01
    patch["layout"]["annotations"][0]["y"] = 1.0
    patch["layout"]["annotations"][0]["xanchor"] = "left"
    patch["layout"]["annotations"][0]["yanchor"] = "bottom"
    patch["layout"]["annotations"][0]["font"] = {
        "size": 12,
        "color": "#047857",
    }
    patch["layout"]["annotations"][0]["bgcolor"] = (
        "rgba(236,253,245,0.92)"
    )
    patch["layout"]["annotations"][0]["borderpad"] = 5
    patch["layout"]["xaxis"]["range"] = [
        0,
        max(1, evaluations[-1]) * 1.02,
    ]
    patch["layout"]["yaxis"]["range"] = list(_y_range(distances))
    return patch


def _convergence_line(
    evaluations: Sequence[int], distances: Sequence[float]
) -> go.Scatter:
    return go.Scatter(
        x=list(evaluations),
        y=list(distances),
        mode="lines",
        line=dict(color=COLOR_CONVERGENCE, width=2.4, shape="hv"),
        fill="tozeroy",
        fillcolor="rgba(5,150,105,0.08)",
        name="Best so far",
        hovertemplate=(
            "Evaluation %{x:,}<br>Best %{y:,.2f} km<extra></extra>"
        ),
    )


def _convergence_marker(
    evaluations: Sequence[int], distances: Sequence[float]
) -> go.Scatter:
    return go.Scatter(
        x=[evaluations[-1]],
        y=[distances[-1]],
        mode="markers",
        marker=dict(
            size=9,
            color=COLOR_CONVERGENCE,
            line=dict(color="white", width=1.5),
        ),
        name="Latest",
        hovertemplate=(
            "Evaluation %{x:,}<br>Best %{y:,.2f} km<extra></extra>"
        ),
    )


def _empty_convergence_line() -> go.Scatter:
    return go.Scatter(
        x=[],
        y=[],
        mode="lines",
        line=dict(color=COLOR_CONVERGENCE, width=2.4, shape="hv"),
        fill="tozeroy",
        fillcolor="rgba(5,150,105,0.08)",
        name="Best so far",
        hovertemplate=(
            "Evaluation %{x:,}<br>Best %{y:,.2f} km<extra></extra>"
        ),
    )


def _empty_convergence_marker() -> go.Scatter:
    return go.Scatter(
        x=[],
        y=[],
        mode="markers",
        marker=dict(
            size=9,
            color=COLOR_CONVERGENCE,
            line=dict(color="white", width=1.5),
        ),
        name="Latest",
        hovertemplate=(
            "Evaluation %{x:,}<br>Best %{y:,.2f} km<extra></extra>"
        ),
    )


def _y_range(distances: Sequence[float]) -> list[float]:
    minimum = min(distances)
    maximum = max(distances)
    span = max(1.0, maximum - minimum)
    return [max(0.0, minimum - span * 0.12), maximum + span * 0.12]


def _route_coordinates(
    route: Sequence[int], cities: Sequence[City]
) -> tuple[list[float], list[float], list[str]]:
    """Expand a route and return its x, y, and city-name sequences."""
    tour = expand_route(route, cities)
    return (
        [city.x_km for city in tour],
        [city.y_km for city in tour],
        [city.name for city in tour],
    )


def _route_arrays(
    route: Sequence[int] | None, cities: Sequence[City]
) -> tuple[list[float], list[float], list[str]]:
    if route is None:
        return [], [], []
    return _route_coordinates(route, cities)


def _segment_arrows(
    route: Sequence[int] | None, cities: Sequence[City]
) -> tuple[list[float], list[float], list[float]]:
    """Return the position and heading of the arrow on every long enough leg.

    Arrows sit :data:`ARROW_OFFSET_KM` kilometres after the departure city
    (never beyond the middle of a short leg) instead of at a fraction of the
    leg, so each arrow reads as "this leg leaves that city" and arrows from
    different legs do not collect around one crossing point. Legs shorter than
    :data:`MIN_ARROW_LEG_FRACTION` of the plotted span are skipped because
    their arrow would merge with the line in the dense northern cluster.

    Headings are Plotly marker angles: degrees clockwise from up, which is
    ``atan2(dx, dy)`` because the axes share a scale.
    """
    if route is None:
        return [], [], []

    tour = expand_route(route, cities)
    span = max(
        max(city.x_km for city in cities) - min(city.x_km for city in cities),
        max(city.y_km for city in cities) - min(city.y_km for city in cities),
    )
    minimum_leg = max(1e-9, span * MIN_ARROW_LEG_FRACTION)

    mid_x: list[float] = []
    mid_y: list[float] = []
    angles: list[float] = []
    for start, end in zip(tour, tour[1:]):
        dx = end.x_km - start.x_km
        dy = end.y_km - start.y_km
        length = math.hypot(dx, dy)
        if length < minimum_leg:
            continue
        offset = min(ARROW_OFFSET_KM, length * 0.5)
        mid_x.append(start.x_km + dx / length * offset)
        mid_y.append(start.y_km + dy / length * offset)
        angles.append(math.degrees(math.atan2(dx, dy)))
    return mid_x, mid_y, angles


def _visit_order_texts(
    route: Sequence[int] | None, cities: Sequence[City]
) -> list[str]:
    """Label every city with its position in the closed tour, in dataset order.

    Algiers is shown as both the first and last position; the other cities get
    their real visit position, so the numbers read in travel order.
    """
    if route is None:
        return []

    tour = expand_route(route, cities)
    position = {
        city.id: index + 1 for index, city in enumerate(tour[:-1])
    }
    last_position = len(tour)
    return [
        f"1 ↔ {last_position}" if city.name == ALGIERS_NAME
        else str(position[city.id])
        for city in cities
    ]


def _city_annotations(
    cities: Sequence[City], route: Sequence[int] | None
) -> list[dict[str, object]]:
    """Return one label per city: its name plus its position in the tour.

    The name and the visit number share a single annotation, so they cannot
    overlap each other, and the translucent background keeps the label
    readable where a route leg passes underneath it.
    """
    order_texts = _visit_order_texts(route, cities)
    annotations: list[dict[str, object]] = []

    for index, city in enumerate(cities):
        number = order_texts[index] if order_texts else ""
        label = f"<b>{city.name}</b>"
        if number:
            label = f"{label} <sup>{number}</sup>"
        xanchor, yanchor, xshift, yshift = LABEL_PLACEMENTS.get(
            city.name, DEFAULT_PLACEMENT
        )
        is_algiers = city.name == ALGIERS_NAME
        annotations.append(
            {
                "x": city.x_km,
                "y": city.y_km,
                "xref": "x",
                "yref": "y",
                "text": label,
                "showarrow": False,
                "xanchor": xanchor,
                "yanchor": yanchor,
                "xshift": xshift,
                "yshift": yshift,
                "font": {
                    "size": ALGIERS_LABEL_SIZE if is_algiers else CITY_LABEL_SIZE,
                    "color": COLOR_ALGIERS if is_algiers else LABEL_COLOR,
                },
                "bgcolor": LABEL_BACKGROUND,
                "borderpad": 1,
                "captureevents": False,
            }
        )
    return annotations


__all__ = [
    "CONVERGENCE_MAX_POINTS",
    "convergence_figure",
    "convergence_patch",
    "route_figure",
    "route_patch",
]
