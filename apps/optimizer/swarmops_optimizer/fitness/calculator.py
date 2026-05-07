"""Fitness calculator for weighted multi-metric PSO evaluation.

The calculator converts raw evaluation metrics into a single scalar
``fitness_score`` while preserving a detailed breakdown useful for debugging,
reporting and persistence.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .normalization import (
    MetricRange,
    ObjectiveDirection,
    build_objective_directions,
    normalize_metrics,
    orient_metrics,
    orient_range,
)


@dataclass(frozen=True)
class FitnessResult:
    """Structured output of a fitness evaluation."""

    raw_metrics: dict[str, float]
    oriented_metrics: dict[str, float]
    normalized_metrics: dict[str, float]
    weighted_contributions: dict[str, float]
    fitness_score: float

    def to_dict(self) -> dict[str, object]:
        """Serialize the result into a persistence-friendly plain dictionary."""

        return {
            "raw_metrics": self.raw_metrics,
            "oriented_metrics": self.oriented_metrics,
            "normalized_metrics": self.normalized_metrics,
            "weighted_contributions": self.weighted_contributions,
            "fitness_score": self.fitness_score,
        }


@dataclass(frozen=True)
class FitnessSpec:
    """Immutable configuration required to calculate a fitness score.

    ``metric_ranges`` are expressed in raw metric space. The calculator orients
    them internally according to the objective direction.
    """

    directions: dict[str, ObjectiveDirection]
    weights: dict[str, float]
    metric_ranges: dict[str, MetricRange]

    def __post_init__(self) -> None:
        objective_metrics = set(self.directions.keys())
        if objective_metrics != set(self.weights.keys()):
            missing_weights = objective_metrics - set(self.weights.keys())
            extra_weights = set(self.weights.keys()) - objective_metrics
            fragments: list[str] = []
            if missing_weights:
                fragments.append(
                    "missing weights for " + ", ".join(sorted(missing_weights))
                )
            if extra_weights:
                fragments.append(
                    "unexpected weights for " + ", ".join(sorted(extra_weights))
                )
            raise ValueError("invalid weight configuration: " + "; ".join(fragments))

        if objective_metrics != set(self.metric_ranges.keys()):
            missing_ranges = objective_metrics - set(self.metric_ranges.keys())
            extra_ranges = set(self.metric_ranges.keys()) - objective_metrics
            fragments = []
            if missing_ranges:
                fragments.append(
                    "missing ranges for " + ", ".join(sorted(missing_ranges))
                )
            if extra_ranges:
                fragments.append(
                    "unexpected ranges for " + ", ".join(sorted(extra_ranges))
                )
            raise ValueError("invalid metric range configuration: " + "; ".join(fragments))

        for metric_name, weight in self.weights.items():
            if weight == 0:
                raise ValueError(f"weight for metric '{metric_name}' cannot be zero")

            direction = self.directions[metric_name]
            if direction is ObjectiveDirection.MINIMIZE and weight < 0:
                raise ValueError(
                    f"minimize metric '{metric_name}' cannot use a negative weight"
                )

    @classmethod
    def from_experiment(
        cls,
        *,
        minimize: list[str],
        maximize: list[str],
        weights: Mapping[str, float],
        metric_ranges: Mapping[str, MetricRange],
    ) -> FitnessSpec:
        """Build a validated fitness specification from experiment sections."""

        directions = build_objective_directions(minimize, maximize)
        return cls(
            directions=directions,
            weights={name: float(weight) for name, weight in weights.items()},
            metric_ranges=dict(metric_ranges),
        )

    def effective_weight(self, metric_name: str) -> float:
        """Return the non-signed weight used after objective orientation.

        Maximize metrics often appear in YAML with a negative sign. Once the
        metric is oriented into minimization space the sign is no longer needed,
        so the calculator uses the absolute magnitude.
        """

        return abs(self.weights[metric_name])


def calculate_fitness(
    raw_metrics: Mapping[str, float],
    spec: FitnessSpec,
) -> FitnessResult:
    """Calculate a weighted fitness score with a full metric breakdown."""

    oriented_metrics = orient_metrics(raw_metrics, spec.directions)
    oriented_ranges = {
        metric_name: orient_range(metric_range, spec.directions[metric_name])
        for metric_name, metric_range in spec.metric_ranges.items()
    }
    normalized_metrics = normalize_metrics(oriented_metrics, oriented_ranges)

    weighted_contributions = {
        metric_name: normalized_metrics[metric_name] * spec.effective_weight(metric_name)
        for metric_name in spec.directions
    }
    fitness_score = sum(weighted_contributions.values())

    # Preserve all raw metrics, not only the objective ones, because later
    # persistence and reports may need supplemental values.
    raw_metric_copy = {name: float(value) for name, value in raw_metrics.items()}

    return FitnessResult(
        raw_metrics=raw_metric_copy,
        oriented_metrics=oriented_metrics,
        normalized_metrics=normalized_metrics,
        weighted_contributions=weighted_contributions,
        fitness_score=fitness_score,
    )
