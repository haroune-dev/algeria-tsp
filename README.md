# DzTSP

A small project for the traveling salesman problem (TSP), using 20 Algerian cities, six search algorithms, and a dashboard for watching the search run.

The tour starts in Algiers, visits each of the other 19 cities once, and returns to Algiers. Distances are calculated from the projected coordinates in `data/algeria_20_cities_xy.csv`, so the whole project works offline.

## Running the dashboard

Python 3.10 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:8050>.

On Windows, activate the environment with `.venv\Scripts\activate`.

Pick an algorithm, adjust its settings, and press Start. The map shows the best route found so far, next to the evaluation count, elapsed time, and a convergence chart. A run can be paused, advanced one step at a time, resumed, or stopped.

## Algorithms

| Algorithm | Short description |
|---|---|
| Random Search | Evaluates random tours and keeps the best one. |
| Local Search | Accepts the first neighbor that improves the tour. |
| Hill Climbing | Checks the whole neighborhood and takes the best neighbor. |
| Simulated Annealing | Sometimes accepts worse tours, with a temperature that drops over time. |
| Tabu Search | Scans the neighborhood but blocks recently visited tours. |
| Genetic Algorithm | Evolves a population with roulette-wheel selection, order crossover, and swap mutation. |

All algorithms work on the same route representation and return the same result type. Simulated Annealing and Tabu Search also stop early when they stop finding improvements. The dashboard hides that setting and uses a fixed fraction of the evaluation budget.

## Using the code without the dashboard

The algorithms live in `dztsp/algorithms/` and have no dependency on Dash or Plotly.

```python
from dztsp import build_distance_matrix, expand_route, load_cities, local_search

cities = load_cities()
distances = build_distance_matrix(cities)

result = local_search(cities, distances, seed=42)

print(f"{result.best_distance:.1f} km")
print(result.best_route)
print(result.evaluations)

for city in expand_route(result.best_route, cities):
    print(city.name)
```

Every algorithm returns a `SearchResult` with the best route, best distance, evaluation count, elapsed time, seed, and the recorded history. Passing the same seed produces the same run.

## Data and route representation

The dataset has 20 rows with these columns:

```text
city,lat,lon,x_km,y_km
```

Algiers is city 0 and is fixed at both ends of the tour. A route only stores the other 19 city IDs:

```python
route = (city_id_1, city_id_2, ..., city_id_19)
```

This keeps Algiers from appearing in the middle of a route. `expand_route()` returns the full 21-city loop when you need it, for example to display the order or draw the map.

## Tests

```bash
python -m pytest
```

The suite covers the loader, distances, route validation, every algorithm, the improvement history, and the dashboard helpers. It finishes in a few seconds.

## Project layout

```text
data/          20 cities with coordinates
dztsp/         data loading, distances, routes, algorithms
dztsp_ui/      Dash app, controllers, and Plotly figures
tests/         pytest suite
scripts/       foundation verification script
app.py         dashboard entry point
```

## More documentation

The detailed write-ups are in Arabic:

- [Foundation](README_AR.md)
- [Random Search](README_PHASE2A_AR.md)
- [Local Search and Hill Climbing](README_PHASE2B_AR.md)
- [Simulated Annealing and Tabu Search](README_PHASE2C_AR.md)
- [Dashboard](README_PHASE3_AR.md)
- [Genetic Algorithm](README_PHASE5_AR.md)

## Status

Phases 1, 2, 3, and 5 are implemented. Phase 4 (side-by-side comparison of several runs) and the final comparative analysis are not.
