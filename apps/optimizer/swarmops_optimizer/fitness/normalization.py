"""Metric orientation and normalization helpers for fitness calculation.

The optimizer compares heterogeneous metrics such as latency, error rate and
rows per second. This module converts those metrics into a common minimization
space and then normalizes them to a comparable scale.

Two transformations happen here:

1. Objective orientation:
   - metrics to minimize remain unchanged
   - metrics to maximize are inverted so that lower is still better
2. Range normalization:
   - oriented values are projected into the [0, 1] interval using min-max

The result is a stable input for the weighted fitness calculator.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence


class ObjectiveDirection(str, Enum):
    """Optimization direction declared for a metric."""

    MINIMIZE = "minimize"
    MAXIMIZE = "maximize"


@dataclass(frozen=True)
class MetricRange:
    """Reference range used to normalize a metric.

    Ranges are declared in the raw metric space. For maximize objectives the
    calculator will orient the range before normalization.
    """

    min_value: float
    max_value: float

    def __post_init__(self) -> None:
        if self.min_value > self.max_value:
            raise ValueError("metric range requires min_value <= max_value")


def build_objective_directions(
    minimize: Sequence[str],
    maximize: Sequence[str],
) -> dict[str, ObjectiveDirection]:
    """Build the direction map for the declared objective metrics."""

    overlap = set(minimize).intersection(maximize)
    if overlap:
        metrics = ", ".join(sorted(overlap))
        raise ValueError(f"objective metrics cannot be both minimize and maximize: {metrics}")

    directions = {metric: ObjectiveDirection.MINIMIZE for metric in minimize}
    directions.update({metric: ObjectiveDirection.MAXIMIZE for metric in maximize})

    if not directions:
        raise ValueError("fitness requires at least one objective metric")

    return directions


def orient_value(value: float, direction: ObjectiveDirection) -> float:
    """Project a metric value into the internal minimization space."""

    numeric_value = float(value)
    if direction is ObjectiveDirection.MINIMIZE:
        return numeric_value
    return -numeric_value


def orient_range(metric_range: MetricRange, direction: ObjectiveDirection) -> MetricRange:
    """Orient a raw metric range into the internal minimization space."""

    if direction is ObjectiveDirection.MINIMIZE:
        return metric_range

    return MetricRange(
        min_value=-metric_range.max_value,
        max_value=-metric_range.min_value,
    )


def orient_metrics(
    raw_metrics: Mapping[str, float],
    directions: Mapping[str, ObjectiveDirection],
) -> dict[str, float]:
    """Orient the objective metrics into the internal minimization space."""

    oriented: dict[str, float] = {}
    for metric_name, direction in directions.items():
        if metric_name not in raw_metrics:
            raise KeyError(f"raw metrics are missing required objective '{metric_name}'")
        oriented[metric_name] = orient_value(raw_metrics[metric_name], direction)
    return oriented


def normalize_metric(value: float, metric_range: MetricRange) -> float:
    """Normalize a scalar into the [0, 1] interval using min-max scaling.

    Values are clipped defensively so the fitness remains bounded even if a run
    produces a metric outside the expected reference range.
    """

    if metric_range.min_value == metric_range.max_value:
        return 0.0

    clipped = min(max(float(value), metric_range.min_value), metric_range.max_value)
    return (clipped - metric_range.min_value) / (
        metric_range.max_value - metric_range.min_value
    )


def normalize_metrics(
    oriented_metrics: Mapping[str, float],
    oriented_ranges: Mapping[str, MetricRange],
) -> dict[str, float]:
    """Normalize all oriented objective metrics using their reference ranges."""

    normalized: dict[str, float] = {}
    for metric_name, metric_value in oriented_metrics.items():
        if metric_name not in oriented_ranges:
            raise KeyError(f"normalization range is missing required metric '{metric_name}'")
        normalized[metric_name] = normalize_metric(
            metric_value,
            oriented_ranges[metric_name],
        )
    return normalized
