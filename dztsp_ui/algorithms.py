"""Registry and parameter metadata for the six DzTSP search algorithms.

The interface deliberately calls the real algorithm functions from
:mod:`dztsp`; this module only describes how to configure them and how often
to ask them for progress snapshots for the live view.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from numbers import Integral, Real
from typing import Any, Literal

from dztsp import (
    genetic_algorithm,
    hill_climbing,
    local_search,
    random_search,
    simulated_annealing,
    tabu_search,
)
from dztsp.algorithms.results import SearchResult

ParameterKind = Literal["int", "float"]
ProgressUnit = Literal["evaluation", "generation"]

# The interface only offers two randomness modes: a fresh sequence on every
# run, or one fixed seed so equal settings reproduce the equal search.
REPRODUCIBLE_SEED = 42
SEED_MODES: dict[str, int | None] = {
    "different": None,
    "same": REPRODUCIBLE_SEED,
}

TARGET_PROGRESS_FRAMES = 180
DEFAULT_LOCAL_PROGRESS_INTERVAL = 10
RANDOM_SEARCH_DEFAULT_ITERATIONS = 500


@dataclass(frozen=True)
class ParameterSpec:
    """Description of one configurable algorithm parameter."""

    key: str
    label: str
    kind: ParameterKind
    default: int | float
    minimum: float | None = None
    maximum: float | None = None
    step: float | None = None
    help_text: str = ""

    def input_id(self, algorithm_key: str) -> str:
        """Return the deterministic Dash id used by this parameter input."""
        return f"param-{algorithm_key}-{self.key}"


@dataclass(frozen=True)
class AlgorithmSpec:
    """Everything the dashboard needs to run and explain one algorithm."""

    key: str
    name: str
    runner: Callable[..., SearchResult]
    parameters: tuple[ParameterSpec, ...] = ()
    progress_unit: ProgressUnit = "evaluation"
    estimate_evaluations: (
        Callable[[Mapping[str, int | float], int], int | None] | None
    ) = None
    default_progress_interval: int = 1
    reports_improvements: bool = True


def _estimate_simulated_annealing(
    values: Mapping[str, int | float], _city_count: int
) -> int:
    """Estimate the evaluation count of Simulated Annealing from its settings."""
    steps = 1
    temperature = float(values["initial_temperature"])
    minimum = float(values["minimum_temperature"])
    cooling_rate = float(values["cooling_rate"])
    per_level = int(values["iterations_per_temperature"])
    # The real loop stops at the same condition; the cap protects the estimate
    # from an extreme (but still valid) parameter combination.
    while temperature > minimum and steps < 10_000_000:
        steps += per_level
        temperature *= cooling_rate
    return steps


def _estimate_tabu(
    values: Mapping[str, int | float], city_count: int
) -> int:
    """Estimate the evaluation count of Tabu Search from its settings."""
    route_length = max(0, city_count - 1)
    neighbors = route_length * (route_length - 1) // 2
    return 1 + int(values["max_iterations"]) * neighbors


def _estimate_random(
    values: Mapping[str, int | float], _city_count: int
) -> int:
    return int(values["max_iterations"])


def _estimate_genetic(
    values: Mapping[str, int | float], _city_count: int
) -> int:
    return int(values["population_size"]) * (int(values["generations"]) + 1)


ALGORITHM_SPECS: tuple[AlgorithmSpec, ...] = (
    AlgorithmSpec(
        key="random_search",
        name="Random Search",
        runner=random_search,
        parameters=(
            ParameterSpec(
                key="max_iterations",
                label="Iterations",
                kind="int",
                default=RANDOM_SEARCH_DEFAULT_ITERATIONS,
                minimum=1,
                step=1,
                help_text="Number of random tours to evaluate.",
            ),
        ),
        estimate_evaluations=_estimate_random,
    ),
    AlgorithmSpec(
        key="local_search",
        name="Local Search",
        runner=local_search,
        default_progress_interval=DEFAULT_LOCAL_PROGRESS_INTERVAL,
    ),
    AlgorithmSpec(
        key="hill_climbing",
        name="Hill Climbing",
        runner=hill_climbing,
        default_progress_interval=DEFAULT_LOCAL_PROGRESS_INTERVAL,
    ),
    AlgorithmSpec(
        key="simulated_annealing",
        name="Simulated Annealing",
        runner=simulated_annealing,
        parameters=(
            ParameterSpec(
                key="initial_temperature",
                label="Initial temperature",
                kind="float",
                default=100.0,
                minimum=0.000001,
                step=1.0,
                help_text="Starting temperature of the cooling schedule.",
            ),
            ParameterSpec(
                key="cooling_rate",
                label="Cooling rate",
                kind="float",
                default=0.95,
                minimum=0.000001,
                maximum=0.999999,
                step=0.01,
                help_text="Temperature multiplier; must be strictly below 1.",
            ),
            ParameterSpec(
                key="minimum_temperature",
                label="Minimum temperature",
                kind="float",
                default=0.1,
                minimum=0.000001,
                step=0.01,
                help_text="The search stops when the temperature reaches this value.",
            ),
            ParameterSpec(
                key="iterations_per_temperature",
                label="Steps per temperature",
                kind="int",
                default=20,
                minimum=1,
                step=1,
                help_text="Random neighbours evaluated at each temperature level.",
            ),
            ParameterSpec(
                key="stagnation_fraction",
                label="Stagnation fraction",
                kind="float",
                default=0.2,
                minimum=0.0,
                maximum=0.9,
                step=0.05,
                help_text=(
                    "Share of the planned evaluations allowed without an "
                    "improvement; 0 disables the early stop."
                ),
            ),
        ),
        estimate_evaluations=_estimate_simulated_annealing,
    ),
    AlgorithmSpec(
        key="tabu_search",
        name="Tabu Search",
        runner=tabu_search,
        parameters=(
            ParameterSpec(
                key="max_iterations",
                label="Iterations",
                kind="int",
                default=100,
                minimum=1,
                step=1,
                help_text="Maximum number of accepted-move iterations.",
            ),
            ParameterSpec(
                key="tabu_tenure",
                label="Tabu tenure",
                kind="int",
                default=7,
                minimum=1,
                step=1,
                help_text="Recently departed routes kept tabu.",
            ),
        ),
        estimate_evaluations=_estimate_tabu,
    ),
    AlgorithmSpec(
        key="genetic_algorithm",
        name="Genetic Algorithm",
        runner=genetic_algorithm,
        parameters=(
            ParameterSpec(
                key="population_size",
                label="Population size",
                kind="int",
                default=50,
                minimum=2,
                step=1,
                help_text="Number of routes in each generation.",
            ),
            ParameterSpec(
                key="generations",
                label="Generations",
                kind="int",
                default=100,
                minimum=1,
                step=1,
                help_text="Number of complete population replacements.",
            ),
            ParameterSpec(
                key="crossover_probability",
                label="Crossover probability",
                kind="float",
                default=0.8,
                minimum=0.0,
                maximum=1.0,
                step=0.05,
                help_text="Probability that a selected pair undergoes OX crossover.",
            ),
            ParameterSpec(
                key="mutation_probability",
                label="Mutation probability",
                kind="float",
                default=0.1,
                minimum=0.0,
                maximum=1.0,
                step=0.05,
                help_text="Probability of a swap mutation for each child.",
            ),
        ),
        progress_unit="generation",
        estimate_evaluations=_estimate_genetic,
        reports_improvements=False,
    ),
)

SPECS_BY_KEY: dict[str, AlgorithmSpec] = {
    spec.key: spec for spec in ALGORITHM_SPECS
}


def build_algorithm_kwargs(
    spec: AlgorithmSpec,
    raw_values: Mapping[str, Any],
    city_count: int,
) -> dict[str, Any]:
    """Validate dashboard values and build keyword arguments for *spec*.

    Only actual algorithm parameters are returned, plus the common ``seed``
    and the callback-only ``progress_interval`` and ``report_improvements``.
    No mathematical setting is changed by the interface.
    """
    kwargs: dict[str, Any] = {}

    for parameter in spec.parameters:
        raw_value = raw_values.get(parameter.key, parameter.default)
        if raw_value is None:
            raise ValueError(f"{parameter.label} is required.")
        if parameter.kind == "int":
            value: int | float = _coerce_integer(raw_value, parameter.label)
        else:
            value = _coerce_float(raw_value, parameter.label)
        _check_bounds(value, parameter)
        kwargs[parameter.key] = value

    kwargs["seed"] = seed_for_mode(
        raw_values.get("seed_mode", raw_values.get("seed"))
    )
    kwargs["progress_interval"] = progress_interval_for(spec, kwargs, city_count)
    if spec.reports_improvements:
        kwargs["report_improvements"] = True

    if spec.key == "simulated_annealing":
        if kwargs["minimum_temperature"] >= kwargs["initial_temperature"]:
            raise ValueError(
                "Minimum temperature must be lower than initial temperature."
            )
    return kwargs


def progress_interval_for(
    spec: AlgorithmSpec,
    values: Mapping[str, int | float],
    city_count: int,
) -> int:
    """Choose a callback interval that keeps the live view responsive.

    This affects only how often ``progress_callback`` is called. The full
    history and every mathematical decision inside the algorithm are unchanged.
    """
    if spec.progress_unit == "generation":
        generations = int(values["generations"])
        return max(1, math.ceil((generations + 1) / TARGET_PROGRESS_FRAMES))

    estimate = estimated_total_evaluations(spec, values, city_count)
    if estimate is None:
        return spec.default_progress_interval
    return max(1, math.ceil(estimate / TARGET_PROGRESS_FRAMES))


def estimated_total_evaluations(
    spec: AlgorithmSpec,
    values: Mapping[str, int | float],
    city_count: int,
) -> int | None:
    """Return an estimated evaluation budget, or ``None`` when unbounded."""
    if spec.estimate_evaluations is None:
        return None
    return spec.estimate_evaluations(values, city_count)


def seed_for_mode(value: Any) -> int | None:
    """Resolve the interface randomness choice into an algorithm seed.

    ``"same"`` returns the fixed :data:`REPRODUCIBLE_SEED`, ``"different"``
    (and an empty choice) returns ``None`` so every run draws a fresh
    sequence. An explicit integer seed stays accepted for programmatic
    callers.
    """
    if isinstance(value, str) and value in SEED_MODES:
        return SEED_MODES[value]
    return parse_seed(value)


def parse_seed(value: Any) -> int | None:
    """Parse an optional integer seed from a Dash input value."""
    if value is None:
        return None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return int(text, 10)
        except ValueError as error:
            raise ValueError("Seed must be an integer, for example 42.") from error
    if isinstance(value, bool):
        raise ValueError("Seed must be an integer, for example 42.")
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real):
        number = float(value)
        if math.isfinite(number) and number.is_integer():
            return int(number)
    raise ValueError("Seed must be an integer, for example 42.")


def parameter_defaults(spec: AlgorithmSpec) -> dict[str, int | float]:
    """Return the default values for one algorithm's own parameters."""
    return {parameter.key: parameter.default for parameter in spec.parameters}


def _coerce_integer(value: Any, label: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{label} must be a whole number.")
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real):
        number = float(value)
        if math.isfinite(number) and number.is_integer():
            return int(number)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            pass
    raise ValueError(f"{label} must be a whole number.")


def _coerce_float(value: Any, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label} must be a number.")
    if isinstance(value, Real):
        number = float(value)
        if math.isfinite(number):
            return number
    if isinstance(value, str):
        try:
            number = float(value.strip())
        except ValueError:
            number = math.nan
        if math.isfinite(number):
            return number
    raise ValueError(f"{label} must be a finite number.")


def _check_bounds(value: int | float, parameter: ParameterSpec) -> None:
    if parameter.minimum is not None and value < parameter.minimum:
        raise ValueError(
            f"{parameter.label} must be at least {parameter.minimum:g}."
        )
    if parameter.maximum is not None and value > parameter.maximum:
        raise ValueError(
            f"{parameter.label} must be at most {parameter.maximum:g}."
        )
