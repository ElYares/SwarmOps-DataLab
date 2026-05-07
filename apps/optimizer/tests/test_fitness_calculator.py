"""Tests for fitness normalization and weighted score calculation."""

import pytest

from swarmops_optimizer.fitness.calculator import FitnessSpec, calculate_fitness
from swarmops_optimizer.fitness.normalization import (
    MetricRange,
    ObjectiveDirection,
    build_objective_directions,
    normalize_metric,
    orient_range,
    orient_value,
)


def test_build_objective_directions_rejects_overlap() -> None:
    with pytest.raises(ValueError, match="cannot be both minimize and maximize"):
        build_objective_directions(["latency"], ["latency"])


def test_orient_value_and_range_for_maximize_metrics() -> None:
    assert orient_value(2500, ObjectiveDirection.MAXIMIZE) == -2500.0
    assert orient_range(
        MetricRange(1000, 5000),
        ObjectiveDirection.MAXIMIZE,
    ) == MetricRange(-5000, -1000)


def test_normalize_metric_clips_values_outside_expected_range() -> None:
    metric_range = MetricRange(100.0, 500.0)

    assert normalize_metric(50.0, metric_range) == 0.0
    assert normalize_metric(600.0, metric_range) == 1.0
    assert normalize_metric(300.0, metric_range) == 0.5


def test_calculate_fitness_returns_full_breakdown() -> None:
    spec = FitnessSpec.from_experiment(
        minimize=["p95_latency_ms", "error_rate"],
        maximize=["requests_per_second"],
        weights={
            "p95_latency_ms": 0.5,
            "error_rate": 0.3,
            "requests_per_second": -0.2,
        },
        metric_ranges={
            "p95_latency_ms": MetricRange(100.0, 500.0),
            "error_rate": MetricRange(0.0, 0.1),
            "requests_per_second": MetricRange(1000.0, 5000.0),
        },
    )

    result = calculate_fitness(
        {
            "p95_latency_ms": 200.0,
            "error_rate": 0.02,
            "requests_per_second": 3000.0,
            "cpu_usage": 0.75,
        },
        spec,
    )

    assert result.raw_metrics["cpu_usage"] == 0.75
    assert result.oriented_metrics == {
        "p95_latency_ms": 200.0,
        "error_rate": 0.02,
        "requests_per_second": -3000.0,
    }
    assert result.normalized_metrics["p95_latency_ms"] == pytest.approx(0.25)
    assert result.normalized_metrics["error_rate"] == pytest.approx(0.2)
    assert result.normalized_metrics["requests_per_second"] == pytest.approx(0.5)
    assert result.weighted_contributions["p95_latency_ms"] == pytest.approx(0.125)
    assert result.weighted_contributions["error_rate"] == pytest.approx(0.06)
    assert result.weighted_contributions["requests_per_second"] == pytest.approx(0.1)
    assert result.fitness_score == pytest.approx(0.285)


def test_calculate_fitness_requires_all_objective_metrics() -> None:
    spec = FitnessSpec.from_experiment(
        minimize=["execution_time_seconds"],
        maximize=[],
        weights={"execution_time_seconds": 1.0},
        metric_ranges={"execution_time_seconds": MetricRange(5.0, 20.0)},
    )

    with pytest.raises(KeyError, match="execution_time_seconds"):
        calculate_fitness({}, spec)


def test_fitness_spec_rejects_negative_weight_for_minimize_metric() -> None:
    with pytest.raises(ValueError, match="cannot use a negative weight"):
        FitnessSpec.from_experiment(
            minimize=["execution_time_seconds"],
            maximize=[],
            weights={"execution_time_seconds": -1.0},
            metric_ranges={"execution_time_seconds": MetricRange(5.0, 20.0)},
        )


def test_fitness_spec_rejects_missing_weight_or_range() -> None:
    with pytest.raises(ValueError, match="missing weights"):
        FitnessSpec.from_experiment(
            minimize=["execution_time_seconds"],
            maximize=[],
            weights={},
            metric_ranges={"execution_time_seconds": MetricRange(5.0, 20.0)},
        )

    with pytest.raises(ValueError, match="missing ranges"):
        FitnessSpec.from_experiment(
            minimize=["execution_time_seconds"],
            maximize=[],
            weights={"execution_time_seconds": 1.0},
            metric_ranges={},
        )
