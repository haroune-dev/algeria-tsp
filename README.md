# DzTSP — Foundation and Search Algorithms

> Detailed Arabic walkthroughs:
> [Phase 1 — Foundation](README_AR.md) ·
> [Phase 2A — Random Search](README_PHASE2A_AR.md) ·
> [Phase 2B — Local Search & Hill Climbing](README_PHASE2B_AR.md) ·
> [Phase 2C — Simulated Annealing & Tabu Search](README_PHASE2C_AR.md) ·
> [Phase 3 — Interactive Dashboard](README_PHASE3_AR.md) ·
> [Phase 5 — Genetic Algorithm](README_PHASE5_AR.md)

DzTSP is an educational project for comparing six metaheuristic algorithms on
the Traveling Salesman Problem (TSP) using 20 Algerian cities. Phase 1 provides
the shared foundation: dataset loading, Euclidean distances, the distance
matrix, and validated route representation/evaluation. Phase 2A added Random
Search together with reusable result and progress records. Phase 2B added Local
Search (first improvement) and Hill Climbing (best improvement), both using a
shared swap neighborhood. Phase 2C adds Simulated Annealing and Tabu Search.
Phase 5 adds the Genetic Algorithm with roulette-wheel selection, order
crossover, and swap mutation. Phase 3 adds the interactive DzTSP Lab
dashboard (Dash/Plotly). The Dash/Plotly interface is implemented.

## Problem definition

Find a short closed tour that:

- starts at Algiers,
- visits each of the other 19 cities exactly once,
- returns to Algiers,
- minimizes the total Euclidean distance.

## Dataset

The source of truth is `data/algeria_20_cities_xy.csv`, with columns:

```text
city,lat,lon,x_km,y_km
```

The assignment text refers to `latitude` and `longitude`; the supplied CSV uses
`lat` and `lon`, and those are the headers the loader reads explicitly.

The loader validates the columns, numeric values, coordinate ranges, duplicate
names, the total of 20 cities, and the presence of exactly one `Algiers`. It
preserves the original names (including accents such as `Sétif` and `Béjaïa`)
and assigns stable 0-based city IDs from the original row order, so Algiers has
ID 0.

All distance calculations use the projected `x_km` and `y_km` coordinates.
`lat` and `lon` remain available as city attributes for display, but are not
used in the objective. No Haversine formula, road distance, map service, API, or
coordinate normalization is used.

## Route representation

A route contains only the **19 non-Algiers city IDs**, in visiting order:

```python
route = (city_id_1, city_id_2, ..., city_id_19)
```

Algiers is implicit at both ends, so the complete tour is:

```text
Algiers -> city_id_1 -> city_id_2 -> ... -> city_id_19 -> Algiers
```

Because Algiers is never stored in the route tuple, it cannot accidentally
appear in the middle of a tour. Route validation rejects wrong lengths,
duplicates, unknown IDs, non-integer IDs, and any route containing Algiers.
`expand_route()` returns the full 21-city tour, with Algiers at the beginning and
end, which is convenient for future visualization.

## Distance

For cities `A` and `B`, the distance in kilometers is:

$$
d(A,B) = \sqrt{(x_A - x_B)^2 + (y_A - y_B)^2}
$$

A single symmetric `20 x 20` NumPy matrix is built once. `matrix[i][j]` is the
distance from city ID `i` to city ID `j`; future search algorithms should reuse
this matrix rather than recomputing distances.

The total distance of a route includes the mandatory return to Algiers:

$$
D(R) = d(A, C_1) + \sum_{i=1}^{18} d(C_i, C_{i+1}) + d(C_{19}, A)
$$

## Project structure

```text
DzTSP/
├── data/
│   └── algeria_20_cities_xy.csv
├── dztsp/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── distance.py
│   ├── route.py
│   └── algorithms/
│       ├── __init__.py
│       ├── genetic_algorithm.py
│       ├── hill_climbing.py
│       ├── local_search.py
│       ├── neighborhood.py
│       ├── random_search.py
│       ├── results.py
│       ├── simulated_annealing.py
│       └── tabu_search.py
├── scripts/
│   └── verify_foundation.py
├── tests/
│   ├── conftest.py
│   ├── test_data_loader.py
│   ├── test_distance.py
│   ├── test_genetic_algorithm.py
│   ├── test_hill_climbing.py
│   ├── test_local_search.py
│   ├── test_neighborhood.py
│   ├── test_random_search.py
│   ├── test_route.py
│   ├── test_simulated_annealing.py
│   └── test_tabu_search.py
├── pytest.ini
├── requirements.txt
├── README.md
├── README_AR.md
├── README_PHASE2A_AR.md
├── README_PHASE2B_AR.md
├── README_PHASE2C_AR.md
├── README_PHASE5_AR.md
└── .gitignore
```

The supplied project specification (`Projet3_2026_2027.pdf`) remains in the
repository root.

## Random Search (Phase 2A)

Random Search is the simplest metaheuristic in the project. It does not improve
a route through local changes; it samples random valid tours and remembers the
best one.

### Idea and workflow

For every iteration:

1. Generate a random valid route containing the 19 non-Algiers city IDs using
   the existing `random_route()` helper.
2. Evaluate the complete closed-tour distance using `route_distance()`, which
   includes the mandatory return to Algiers.
3. Compare the sampled distance with the best distance found so far.
4. Replace the best route only when the new distance is **strictly smaller**.
5. Record one `SearchProgress` snapshot in the convergence history.

This is a minimization problem: a lower distance means a better tour. The loop
runs for exactly `max_iterations` evaluations; there is no hidden time limit or
hard-coded iteration cap.

The implementation is in `dztsp/algorithms/random_search.py` and uses only the
Phase 1 route and distance APIs. Distance calculation is not reimplemented.

### Iterations and randomness

- `max_iterations` is required and must be a positive integer.
- `seed` creates a local `random.Random(seed)` instance. The global Python
  random state is never modified.
- The same cities, iteration count, and seed reproduce the same routes,
  distances, and history. Without a seed, the search is nondeterministic.

### Convergence history

Each evaluated route adds one immutable `SearchProgress` record to
`result.history`:

- `evaluation` starts at 1 and ends at `max_iterations`.
- `current_route` and `current_distance` describe the sampled route.
- `best_route` and `best_distance` describe the best tour so far.

The best-so-far distance can only decrease or stay the same, and the final
history entry agrees with the returned `SearchResult`. The history is ready for
a future convergence chart with evaluated routes on the X-axis and best-so-far
distance in kilometers on the Y-axis.

### Progress callbacks

`progress_callback` is optional. When provided, it receives a `SearchProgress`
snapshot. `progress_interval` controls batching: for example, an interval of 100
reports evaluations 100, 200, 300, and so on. The final evaluation is always
reported exactly once, even when it does not fall on an interval boundary.

Callbacks are only notifications. They are not required to run the algorithm and
do not affect search decisions. No UI framework is imported or required.

### Example usage

```python
from dztsp import build_distance_matrix, expand_route, load_cities, random_search

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = random_search(
    cities,
    distance_matrix,
    max_iterations=10_000,
    seed=42,
)

print(f"Best distance: {result.best_distance:.3f} km")
print(f"Evaluated routes: {result.evaluations}")

full_tour = expand_route(result.best_route, cities)
print(" -> ".join(city.name for city in full_tour))
```

To receive batched progress updates:

```python
def show_progress(progress):
    print(progress.evaluation, f"{progress.best_distance:.3f} km")

result = random_search(
    cities,
    distance_matrix,
    max_iterations=10_000,
    seed=42,
    progress_interval=500,
    progress_callback=show_progress,
)
```

## Shared swap neighborhood

Local Search, Hill Climbing, and Tabu Search explore the same neighborhood. A
neighbor is created by choosing two different positions in the current route and
swapping their city IDs:

```python
route = (1, 2, 3, 4, 5)
# Swap positions 0 and 1:
neighbor = (2, 1, 3, 4, 5)
```

The helper `swap_neighbors(route)` in `dztsp/algorithms/neighborhood.py` yields
neighbors in a fixed order: `i` runs from left to right, and for each `i`, `j`
runs from `i + 1` to the end. It never modifies the input route. For `n` route
positions the neighborhood contains exactly `n * (n - 1) / 2` unique neighbors.
A real internal route has 19 cities, so it has:

$$
\binom{19}{2} = 171
$$

swap neighbors. Local Search, Hill Climbing, and Tabu Search all use this one
helper; neighborhood generation is not duplicated. Simulated Annealing samples
one of these swaps directly instead of scanning the whole neighborhood.

## Local Search — First Improvement

The initial solution is either a valid `initial_route` supplied by the caller or
a reproducible random route generated with a local `random.Random(seed)`.

1. Evaluate the initial route. This is objective evaluation number 1.
2. Generate its swap neighbors in the deterministic order.
3. Evaluate neighbors one at a time.
4. As soon as a neighbor is **strictly shorter** than the current route,
   accept it, stop scanning the old neighborhood, and restart from the new
   route.
5. If the complete scan finds no improving neighbor, stop.

First Improvement does **not** evaluate the remaining old neighbors after an
improvement, even if one of them would be better. This is what distinguishes it
from Best Improvement. The search ends at a local minimum with respect to the
swap neighborhood; it is not guaranteed to be the global minimum.

The evaluation count is the initial evaluation plus every neighbor that was
actually evaluated. Because scans stop early, this count depends on the
instance and on the initial route.

```python
from dztsp import build_distance_matrix, load_cities, local_search

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = local_search(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)       # Local Search (First Improvement)
print(result.best_distance)        # km
print(result.evaluations)          # objective evaluations
```

Passing an explicit valid route makes the search independent of the seed:

```python
result = local_search(
    cities,
    distance_matrix,
    initial_route=route,
    progress_interval=100,
    progress_callback=lambda progress: print(progress.evaluation),
)
```

## Hill Climbing — Best Improvement

Hill Climbing is a local-search strategy, not an unrelated algorithm family.
For this project it is implemented with **Best Improvement** (steepest descent)
to keep it clearly distinguishable from Local Search.

The initial solution is chosen in the same way: an explicit valid route, or a
seeded random route.

1. Evaluate the initial route. This is objective evaluation number 1.
2. Generate the complete swap neighborhood.
3. Evaluate every neighbor. Track the neighbor with the smallest distance,
   keeping the first one encountered when distances are equal.
4. After the entire neighborhood has been examined, accept the best neighbor
   only if it is **strictly shorter** than the current route.
5. Otherwise stop. If a move was accepted, repeat from the new route.

Unlike First Improvement, the algorithm never accepts the first improving
neighbor automatically. It must finish the scan and compare all neighbors. The
current accepted route stays unchanged during the scan; the best-so-far route
may improve as better neighbors are evaluated. The final solution is again a
local minimum with respect to the swap neighborhood, not necessarily the global
minimum.

The evaluation count is the initial evaluation plus every neighbor evaluated.
Since every iteration examines the full neighborhood, Hill Climbing usually
performs more evaluations than First Improvement for the same instance.

```python
from dztsp import build_distance_matrix, hill_climbing, load_cities

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = hill_climbing(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)       # Hill Climbing (Best Improvement)
print(result.best_distance)        # km
print(result.evaluations)          # objective evaluations
```

To compare both methods fairly, give them the same initial route:

```python
local_result = local_search(cities, distance_matrix, initial_route=route)
hill_result = hill_climbing(cities, distance_matrix, initial_route=route)
```

### Comparison

| Aspect | Local Search | Hill Climbing |
|---|---|---|
| Improvement strategy | First Improvement | Best Improvement |
| Neighbor evaluation | Stops at the first strictly improving neighbor | Evaluates the complete neighborhood |
| Accepted move | First improving neighbor in deterministic order | Smallest-distance neighbor, first one on ties |
| Work per iteration | Variable; may stop early | Always the full `n(n-1)/2` neighborhood |
| Typical evaluation count | Lower | Higher |
| Stopping condition | A full scan finds no improvement | The best neighbor is not strictly better |
| Final solution | Swap local minimum | Swap local minimum |

The distinction is honest: both are local-search methods. The project lists
them as two entries, and this implementation gives each entry a different,
clearly observable improvement rule.

## Simulated Annealing (Phase 2C)

Simulated Annealing (SA) starts from one route and deliberately accepts some
worse routes so it can escape a local minimum. Temperature controls how
adventurous the search is: a high temperature accepts many worsening moves,
while a low temperature behaves almost like a greedy improvement search.

### Workflow and acceptance rule

The initial route is evaluated first. Then, at every step:

1. Choose two different route positions uniformly at random and swap them to
   build one candidate neighbor.
2. Evaluate the candidate with `route_distance()`.
3. Compute the gain in objective value:

$$
\Delta = D(R_{\text{current}}) - D(R_{\text{candidate}})
$$

4. Accept the candidate when `Delta >= 0`, which includes both improving and
   equal-cost moves. When `Delta < 0`, draw `r` uniformly from `[0, 1)` and
   accept only when `r < exp(Delta / T)`.
5. Update the best route only when the accepted candidate is **strictly**
   shorter than the best route found so far.
6. After `iterations_per_temperature` candidates, cool geometrically:

$$
T_{k+1} = \alpha \, T_k
$$

7. Stop when the next temperature would be at or below
   `minimum_temperature`. The last level above the threshold is still fully
   evaluated.
8. Optionally stop earlier when `stagnation_fraction × budget` consecutive
   evaluations bring no improvement, with
   `budget = 1 + levels × iterations_per_temperature`.

The acceptance probability is therefore:

$$
P(\text{accept}) =
\begin{cases}
1, & \Delta \ge 0,\\
e^{\Delta/T}, & \Delta < 0.
\end{cases}
$$

### Numerical example

Suppose a candidate is 2 km longer than the current route (`Delta = -2`) and the
temperature is `T = 1`:

$$
P = e^{-2/1} = e^{-2} \approx 0.1353
$$

There is about a **13.53%** chance of accepting that worse move. At `T = 10` the
same move has probability `e^{-0.2} ≈ 0.8187`, and at a very low temperature it
is almost always rejected. This is why cooling gradually turns the exploratory
search into a local improvement search.

### Defaults and safeguards

| Parameter | Default | Role |
|---|---:|---|
| `initial_temperature` | `100.0` | Starting temperature `T_0` |
| `cooling_rate` | `0.95` | Geometric factor `alpha` |
| `minimum_temperature` | `0.1` | Stop when the next level reaches this value |
| `iterations_per_temperature` | `20` | Candidates evaluated at each level |
| `stagnation_fraction` | `None` | Share of the planned evaluations allowed without improvement; `0`/`None` disables the early stop |
| `seed` | `None` | Local `random.Random(seed)` for swap selection |
| `progress_interval` | `1` | Callback batching interval |

All temperatures must be finite and positive, `0 < cooling_rate < 1`, and
`minimum_temperature` must be strictly lower than `initial_temperature`.
Iteration counts must be positive integers, and `stagnation_fraction` must be
in `[0, 1)` (or `None` to disable it). A defensive check also stops cooling
if floating-point multiplication underflows to zero or no longer changes the
temperature, so the loop cannot spin forever.

With the default schedule, the temperatures above `0.1` are
`100, 95, 90.25, ...`, giving 135 levels. The evaluation count is therefore:

$$
1 + 135 \times 20 = 2701
$$

for a real 19-city route. The best distance never increases; the current
distance may increase whenever a worse move is accepted.

### Example usage

```python
from dztsp import build_distance_matrix, load_cities, simulated_annealing

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = simulated_annealing(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)       # Simulated Annealing
print(f"{result.best_distance:.3f} km")
print(result.evaluations)          # 2701 with the default schedule
```

A custom schedule and an explicit shared starting route:

```python
result = simulated_annealing(
    cities,
    distance_matrix,
    initial_route=route,
    seed=2026,
    initial_temperature=50.0,
    cooling_rate=0.90,
    minimum_temperature=0.05,
    iterations_per_temperature=25,
    progress_interval=100,
    progress_callback=lambda progress: print(progress.best_distance),
)
```

An explicit `initial_route` fixes the starting tour, but the seed still controls
the random swaps, so different seeds may explore differently from the same
route.

## Tabu Search (Phase 2C)

Tabu Search is a deterministic memory-based improvement over Hill Climbing. It
still accepts the best neighbor it can find, but it also accepts worse moves
when necessary and uses a short-term memory to avoid immediately undoing recent
changes.

### The tabu route list

Tabu Search maintains a FIFO `deque` (`tabu_routes`) of the most recently
departed routes, up to `tabu_tenure` routes (default `7`):

```text
[route_1, route_2, route_3]
```

Any neighbor route currently present in `tabu_routes` is ignored during the
neighborhood scan. Once a move is accepted, the route being left is appended to
`tabu_routes`, and if its length exceeds `tabu_tenure`, the oldest route is
removed (`popleft()`).

### Workflow

1. Evaluate the initial route. This is evaluation 1.
2. Generate the **complete** swap neighborhood (`171` neighbors for a real
   route) and evaluate every neighbor.
3. Ignore any neighbor route that is in `tabu_routes`.
4. Choose the admissible neighbor with the smallest distance, keeping the first
   one encountered on ties.
5. Accept that neighbor even when it is worse than the current route, then add
   the departed route to `tabu_routes` and expire the oldest route if the list
   length exceeds `tabu_tenure`.
6. Stop after `max_iterations` accepted moves, earlier when a quarter of the
   iterations pass without improving the best route, or when every neighbor is
   in `tabu_routes`.
7. Track the best route separately; accepting worse moves may worsen the current
   route, but the best distance never increases.

### Defaults and evaluation count

| Parameter | Default | Role |
|---|---:|---|
| `max_iterations` | `100` | Maximum number of accepted-move iterations |
| `tabu_tenure` | `7` | Number of recently departed routes kept tabu |
| `stagnation_fraction` | `0.25` | Share of iterations allowed without improving the best route; `0` disables the check |
| `seed` | `None` | Local `random.Random(seed)` for the initial route only |
| `progress_interval` | `1` | Callback batching interval |

One iteration evaluates all 171 neighbors, so the theoretical ceiling is:

$$
1 + 171 \times 100 = 17101
$$

objective evaluations. The run stops earlier in practice: after a quarter of the
iterations (`25` with the default `100`) pass without improving the best route.
On the real dataset that ends the search after `56`–`62` iterations (`9577`–
`10603` evaluations) with the same best distance as the full run. Early
termination when the whole neighborhood is tabu can reduce the count further.

### Example usage

```python
from dztsp import build_distance_matrix, load_cities, tabu_search

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = tabu_search(
    cities,
    distance_matrix,
    seed=42,
)

print(result.algorithm_name)       # Tabu Search
print(f"{result.best_distance:.3f} km")
print(result.evaluations)
```

Using the same starting route as the other search algorithms:

```python
sa_result = simulated_annealing(
    cities, distance_matrix, initial_route=route, seed=2026
)
tabu_result = tabu_search(
    cities, distance_matrix, initial_route=route, seed=2026
)
```

With an explicit initial route, Tabu Search itself is deterministic; the seed
only affects the random route generated when `initial_route` is omitted.

## Genetic Algorithm (Phase 5)

> Arabic walkthrough: [Phase 5 — Genetic Algorithm](README_PHASE5_AR.md).

The Genetic Algorithm (GA) evolves a whole population of routes instead of
following one current route. Each generation uses fitness-based roulette
selection, order crossover (OX), and swap mutation. The best route found in the
entire run is stored separately for reporting, but it is **never copied** into
the next population: this implementation deliberately has no elitism.

### Fitness and roulette-wheel selection

The objective remains the route distance `D(R)`. Fitness is only a selection
score:

$$
f(R) = \frac{1}{1 + D(R)}.
$$

Shorter routes get larger positive fitness. For a population of `N`
individuals, the selection probability is:

$$
P(i) = \frac{f_i}{\sum_{j=1}^{N} f_j}.
$$

Cumulative probabilities are built in population order. A random number `r` in
`[0, 1)` selects the first individual whose cumulative interval contains `r`.
Selection is with replacement, so a parent may be selected repeatedly. Weaker
individuals are not removed automatically; they simply receive smaller
intervals.

### Order crossover (OX)

For two parents, two distinct cut positions are chosen and sorted. The segment
between them is copied from the first parent into the same positions of the
child. The remaining positions are filled, starting after the second cut and
wrapping around, with the cities of the second parent in their cyclic order,
skipping cities already present in the copied segment. The second child repeats
the process with the parents reversed and the same cuts.

This is necessary because ordinary one-point crossover can duplicate some
cities and lose others when it joins two permutations. OX copies each city
exactly once and preserves the relative order of the second parent, so every
child remains a valid route.

### Swap mutation

For each child, a random decision is made using `mutation_probability`. When
mutation is applied, two different positions are chosen and their cities are
swapped. This changes exactly two positions and cannot introduce duplicates,
lose a city, or add Algiers.

### No elitism and global best tracking

The next population is built only from roulette selection, OX, and mutation.
The best individual of the current population is **not** copied automatically,
and it may disappear after replacement. A separate `best_route`/`best_distance`
record is updated whenever any evaluated route is strictly shorter. That record
is used only for reporting and for the returned `SearchResult`; it never
influences selection, crossover, mutation, or population replacement.

Because of this distinction, the best individual in the current population may
become worse from one generation to the next, while the recorded global best
distance never increases. The history stores one `SearchProgress` snapshot for
the initial population and one after each generation, so it has
`generations + 1` entries. In each snapshot, `current_route` and
`current_distance` are the best individual of that population, while
`best_route` and `best_distance` are the global best-so-far. The `evaluation`
field is the cumulative number of objective evaluations completed by the end of
that population. `SearchResult.generations` and `SearchResult.parameters` expose
the generation count and the configured GA parameters.

### Defaults and evaluation count

| Parameter | Default | Role |
|---|---:|---|
| `population_size` | `50` | Number of routes in each population |
| `generations` | `100` | Number of population replacements |
| `crossover_probability` | `0.8` | Probability of applying OX to a selected pair |
| `mutation_probability` | `0.1` | Probability of applying swap mutation to a child |
| `seed` | `None` | Local `random.Random(seed)` |
| `progress_interval` | `1` | Report every N generations; initial and final are always reported |

The initial population is evaluated once, and then every generation evaluates a
complete new population. With the defaults this is:

$$
50 \times (100 + 1) = 5050
$$

objective evaluations.

### Example usage

```python
from dztsp import build_distance_matrix, genetic_algorithm, load_cities

cities = load_cities()
distance_matrix = build_distance_matrix(cities)

result = genetic_algorithm(
    cities,
    distance_matrix,
    population_size=50,
    generations=100,
    crossover_probability=0.8,
    mutation_probability=0.1,
    seed=2026,
)

print(result.algorithm_name)          # Genetic Algorithm
print(f"{result.best_distance:.3f} km")
print(result.evaluations)             # 5050 with the defaults
print(result.generations)             # 100
print(result.parameters)

initial_population_best = result.history[0].current_distance
print(f"initial population best: {initial_population_best:.3f} km")
print(f"best after the last generation: {result.history[-1].best_distance:.3f} km")
```

The GA has no explicit starting route, so `seed` controls the initial
population, parent selection, crossover cuts, and mutation decisions. The same
seed and parameters reproduce the same run.

### Comparison of the five search algorithms

| Aspect | Local Search | Hill Climbing | Simulated Annealing | Tabu Search | Genetic Algorithm |
|---|---|---|---|---|---|
| Search unit | One route | One route | One route | One route | Whole population |
| Neighborhood use | First improving swap | Complete swap scan | One random swap per step | Complete swap scan | Population-wide recombination |
| Accepts worse moves | No | No | Yes, with probability `exp(Delta/T)` | Yes, best admissible | No explicit rule; selection may lose good routes |
| Memory / guidance | None | None | Temperature schedule | FIFO tabu list of recent routes | Fitness, roulette selection, OX, swap mutation |
| Tie handling | First improving | First best | Not applicable | First best admissible | First interval in population order |
| Main stopping rule | No improving neighbor | No strictly better neighbor | Temperature threshold | `max_iterations` or no admissible move | `generations` |
| Default evaluation scale | Instance-dependent | Instance-dependent | `2701` with defaults | Up to `17101` with defaults | `5050` with defaults |
| Final solution | Swap local minimum | Swap local minimum | Best evaluated route | Best evaluated route | Best evaluated route, without elitism |

Local Search and Hill Climbing are greedy and can stop at the first local
minimum. Simulated Annealing can leave it by accepting worse moves
probabilistically, while Tabu Search leaves it deterministically and prevents an
immediate reversal through its tabu list. The Genetic Algorithm explores with a
population and recombination instead, but without elitism it does not guarantee
that the best individual survives a generation.

## Evaluation counting and history

For every search algorithm, an objective evaluation is one call to
`route_distance()` for a candidate route:

- For single-route searches, the initial route is evaluation 1.
- The Genetic Algorithm evaluates its entire initial population first.
- Every evaluated candidate, neighbor, or population member adds one
  evaluation.
- `SearchResult.evaluations` is the total number of objective evaluations.
- Single-route searches record exactly one `SearchProgress` snapshot per
  evaluation, not one per accepted move.
- The Genetic Algorithm records one snapshot for the initial population and
  one after each generation, so its history has `generations + 1` entries.

`current_route` and `current_distance` describe the route currently accepted by
the algorithm at the moment of the snapshot. `best_route` and `best_distance`
describe the best solution evaluated so far. In Local Search, strict
first-improvement moves mean the current and best pairs are identical in every
snapshot. During a Hill Climbing or Tabu Search neighborhood scan,
`current_route` remains the old accepted route while a better neighbor may
already update `best_route`; after a move is accepted, the next snapshots use the
new current route. Simulated Annealing accepts or rejects each candidate
immediately, so its current route can improve, stay equal, or worsen from one
snapshot to the next, while its best route changes only on a strict improvement.

In the Genetic Algorithm, each snapshot describes the best member of one
population (the initial population or a generation), while `best_route` and
`best_distance` are the global-best record. The `best_distance` sequence
therefore never increases. `SearchResult.generations` reports the number of
completed generations, and `SearchResult.parameters` stores the GA
configuration.

Local Search and Hill Climbing always finish with the current route equal to the
best route. Random Search, Simulated Annealing, Tabu Search, and the Genetic
Algorithm may finish with a current route that is worse than the best route,
because they evaluate worse routes, accept them deliberately, or replace the
population without elitism. In every algorithm, the final history entry's
`best_route` and `best_distance` match the returned `SearchResult`, and the best
distance always includes the return leg to Algiers. This history is ready for a
convergence chart with evaluations (or generations for the GA) on the X-axis and
best-so-far distance in kilometers on the Y-axis.

## Environment setup

Python 3.10 or newer is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If the system Python does not provide `ensurepip`, the environment can be
created with `uv` instead:

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

Dependencies at this stage are only NumPy, Pandas, and pytest. Random Search,
Local Search, Hill Climbing, Simulated Annealing, Tabu Search, and the Genetic
Algorithm did not require any new dependency. Dash and Plotly will be added in
the visualization phase.

## Foundation verification

The verification script loads the real dataset, checks the distance matrix, the
Algiers–Oran reference distance, and a reproducible random closed tour:

```bash
python scripts/verify_foundation.py
```

A successful run ends with `All foundation checks passed.`

## Running the dashboard (Phase 3)

```bash
.venv/bin/python app.py
```

Then open `http://127.0.0.1:8050` in a browser. The dashboard runs one
algorithm at a time, streams real progress, and clears its chart on every
new run.

## Running the tests

```bash
python -m pytest
```

The tests cover the real dataset, loader failure cases, distance properties and
the reference distance, route validation, route expansion, return-to-Algiers
distance accounting, exact distance on a small hand-built dataset, and seeded
random route reproducibility. The Random Search tests additionally cover exact
evaluation counts, valid best routes, return-leg accounting, non-increasing
best-so-far histories, final-snapshot consistency, seed reproducibility,
invalid iteration counts, progress callbacks and batching, and independence
from the global random state. Neighborhood tests cover the `n(n-1)/2` size,
uniqueness, permutation validity, exactly two changed positions, deterministic
order, immutability of the input, and the 171 neighbors of a real route. Local
Search and Hill Climbing tests cover first-improvement versus best-improvement
behavior, complete versus early neighborhood scans, tie handling, stopping
conditions, evaluation counting, history consistency, callbacks, seed
reproducibility, explicit initial routes, and end-to-end runs on the real data.
The Simulated Annealing tests additionally cover the acceptance rule for
improving, equal, and worsening candidates, high- and low-temperature behavior,
the exact `exp(Delta/T)` boundary, geometric cooling and evaluation counts,
one-swap transitions, parameter validation, callbacks, reproducibility, and the
real dataset. The Tabu Search tests cover complete neighborhood scans,
best-admissible selection, tie order, worse-move acceptance, tabu blocking,
no-aspiration tabu blocking, stopping when every neighbor is tabu, the `1 + 171 * 100` default
evaluation count on real data, validation, callbacks, and reproducibility. The
Genetic Algorithm tests cover initial-population validity, the fitness formula,
roulette-wheel selection with replacement, OX validity for every cut pair,
swap mutation, exact evaluation counts, generation-level, non-increasing
global-best history, the absence of elitism during population replacement,
metadata, validation, callbacks, seed reproducibility, independence from the
global random state, and an end-to-end run on the real dataset.

## Current scope

Implemented: project structure, dataset loading and validation, city
representation, Euclidean distance, distance matrix generation, route
representation and validation, route expansion, total route distance, random
valid route generation, Random Search, Local Search (first improvement), Hill
Climbing (best improvement), Simulated Annealing, Tabu Search, the Genetic
Algorithm (roulette-wheel selection, order crossover, swap mutation, no
elitism), the shared swap neighborhood, reusable
`SearchProgress`/`SearchResult` records, generation and parameter metadata,
convergence history, progress callbacks, the interactive Dash/Plotly
dashboard (Phase 3), tests, and the foundation verification script.

Not implemented yet: comparison sessions (Phase 4), multi-algorithm
convergence overlays, and final comparative analysis.
