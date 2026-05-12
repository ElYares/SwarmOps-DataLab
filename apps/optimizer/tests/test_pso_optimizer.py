"""Tests for the core PSO implementation."""

from __future__ import annotations

from math import cos, pi

import pytest

from swarmops_optimizer.encoding import build_variables
from swarmops_optimizer.fitness import FitnessSpec, MetricRange
from swarmops_optimizer.pso.optimizer import (
    EvaluationContext,
    EvaluationOutcome,
    OptimizerConfig,
    PSOOptimizer,
)


def sphere_evaluator(config: dict[str, float], _: EvaluationContext) -> EvaluationOutcome:
    fitness = sum(value**2 for value in config.values())
    return EvaluationOutcome(
        metrics={"sphere": fitness},
        fitness_score=fitness,
    )


def rastrigin_evaluator(config: dict[str, float], _: EvaluationContext) -> EvaluationOutcome:
    values = list(config.values())
    fitness = 10 * len(values) + sum(
        value**2 - 10 * cos(2 * pi * value) for value in values
    )
    return EvaluationOutcome(
        metrics={"rastrigin": fitness},
        fitness_score=fitness,
    )


def mixed_evaluator(config: dict[str, object], _: EvaluationContext) -> EvaluationOutcome:
    fitness = 0.0
    fitness += abs(int(config["workers"]) - 5)
    fitness += 0.0 if bool(config["use_lazy"]) else 1.0
    fitness += 0.0 if str(config["compression"]) == "zstd" else 1.0
    return EvaluationOutcome(
        metrics={"mixed_score": fitness},
        fitness_score=fitness,
    )


def metrics_only_sphere_evaluator(
    config: dict[str, float], _: EvaluationContext
) -> EvaluationOutcome:
    fitness = sum(value**2 for value in config.values())
    return EvaluationOutcome(
        metrics={
            "p95_latency_ms": 100.0 + fitness * 100.0,
            "error_rate": fitness / 10.0,
            "requests_per_second": 5000.0 - fitness * 1000.0,
        },
        duration_ms=25,
        artifacts=[{"kind": "trace", "path": "artifacts/sphere.json"}],
    )


def test_pso_optimizer_improves_sphere_function() -> None:
    variables = build_variables(
        {
            "x": {"type": "float", "min": -5.12, "max": 5.12},
            "y": {"type": "float", "min": -5.12, "max": 5.12},
        }
    )
    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=20,
            iterations=30,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=42,
        ),
        evaluator=sphere_evaluator,
    )

    result = optimizer.run()

    assert result.best_fitness < 0.05
    assert result.best_config is not None
    assert len(result.swarm.history) == 30


def test_pso_optimizer_improves_rastrigin_function() -> None:
    variables = build_variables(
        {
            "x": {"type": "float", "min": -5.12, "max": 5.12},
            "y": {"type": "float", "min": -5.12, "max": 5.12},
        }
    )
    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=30,
            iterations=40,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=42,
        ),
        evaluator=rastrigin_evaluator,
    )

    result = optimizer.run()

    assert result.best_fitness < 5.0


def test_pso_optimizer_supports_mixed_variables_and_reproducible_runs() -> None:
    variables = build_variables(
        {
            "workers": {"type": "int", "min": 1, "max": 12},
            "use_lazy": {"type": "bool"},
            "compression": {
                "type": "categorical",
                "values": ["snappy", "zstd", "none"],
            },
        }
    )

    config = OptimizerConfig(
        particles=12,
        iterations=20,
        inertia=0.7,
        cognitive=1.5,
        social=1.5,
        seed=7,
    )

    first = PSOOptimizer(variables=variables, config=config, evaluator=mixed_evaluator).run()
    second = PSOOptimizer(variables=variables, config=config, evaluator=mixed_evaluator).run()

    assert first.best_fitness == pytest.approx(0.0)
    assert first.best_config == {"workers": 5, "use_lazy": True, "compression": "zstd"}
    assert second.best_fitness == pytest.approx(first.best_fitness)
    assert second.best_config == first.best_config


def test_pso_optimizer_calculates_fitness_from_metrics_and_spec() -> None:
    variables = build_variables(
        {
            "x": {"type": "float", "min": -5.12, "max": 5.12},
            "y": {"type": "float", "min": -5.12, "max": 5.12},
        }
    )
    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=20,
            iterations=25,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=42,
        ),
        evaluator=metrics_only_sphere_evaluator,
        fitness_spec=FitnessSpec.from_experiment(
            minimize=["p95_latency_ms", "error_rate"],
            maximize=["requests_per_second"],
            weights={
                "p95_latency_ms": 0.5,
                "error_rate": 0.3,
                "requests_per_second": -0.2,
            },
            metric_ranges={
                "p95_latency_ms": MetricRange(100.0, 600.0),
                "error_rate": MetricRange(0.0, 1.0),
                "requests_per_second": MetricRange(-5000.0, 5000.0),
            },
        ),
    )

    result = optimizer.run()

    assert result.best_fitness < 0.02
    assert result.best_config is not None
    assert result.swarm.global_best_metrics is not None
    assert "p95_latency_ms" in result.swarm.global_best_metrics


def test_optimizer_result_is_serializable() -> None:
    variables = build_variables({"x": {"type": "float", "min": -1.0, "max": 1.0}})
    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=5,
            iterations=5,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=1,
        ),
        evaluator=sphere_evaluator,
    )

    result = optimizer.run().to_dict()

    assert "best_fitness" in result
    assert "vector_layout" in result
    assert "swarm" in result


def test_optimizer_serializes_evaluation_trace() -> None:
    variables = build_variables({"x": {"type": "float", "min": -1.0, "max": 1.0}})
    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=3,
            iterations=4,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=3,
        ),
        evaluator=metrics_only_sphere_evaluator,
        fitness_spec=FitnessSpec.from_experiment(
            minimize=["p95_latency_ms", "error_rate"],
            maximize=["requests_per_second"],
            weights={
                "p95_latency_ms": 0.5,
                "error_rate": 0.3,
                "requests_per_second": -0.2,
            },
            metric_ranges={
                "p95_latency_ms": MetricRange(100.0, 300.0),
                "error_rate": MetricRange(0.0, 0.5),
                "requests_per_second": MetricRange(4000.0, 5000.0),
            },
        ),
    )

    result = optimizer.run().to_dict()
    particle = result["swarm"]["particles"][0]
    evaluation = particle["evaluation_history"][0]

    assert particle["current_evaluation"] is not None
    assert particle["best_evaluation"] is not None
    assert evaluation["status"] == "completed"
    assert evaluation["duration_ms"] == 25
    assert evaluation["artifacts"] == [
        {"kind": "trace", "path": "artifacts/sphere.json"}
    ]
    assert "fitness_breakdown" in evaluation


def test_optimizer_rejects_non_completed_evaluation_status() -> None:
    variables = build_variables({"x": {"type": "float", "min": -1.0, "max": 1.0}})

    def failed_evaluator(
        config: dict[str, float], _: EvaluationContext
    ) -> EvaluationOutcome:
        return EvaluationOutcome(
            metrics={"sphere": sum(value**2 for value in config.values())},
            status="failed",
        )

    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=3,
            iterations=3,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=5,
        ),
        evaluator=failed_evaluator,
    )

    with pytest.raises(ValueError, match="evaluation failed with status 'failed'"):
        optimizer.run()


def test_optimizer_requires_fitness_score_or_fitness_spec() -> None:
    variables = build_variables({"x": {"type": "float", "min": -1.0, "max": 1.0}})

    def metrics_only_evaluator(
        config: dict[str, float], _: EvaluationContext
    ) -> EvaluationOutcome:
        return EvaluationOutcome(metrics={"sphere": sum(value**2 for value in config.values())})

    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=3,
            iterations=3,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=5,
        ),
        evaluator=metrics_only_evaluator,
    )

    with pytest.raises(
        ValueError,
        match="optimizer requires either outcome.fitness_score or a fitness_spec",
    ):
        optimizer.run()


def test_optimizer_history_global_best_is_monotonic() -> None:
    variables = build_variables(
        {
            "x": {"type": "float", "min": -5.12, "max": 5.12},
            "y": {"type": "float", "min": -5.12, "max": 5.12},
        }
    )
    optimizer = PSOOptimizer(
        variables=variables,
        config=OptimizerConfig(
            particles=12,
            iterations=10,
            inertia=0.7,
            cognitive=1.5,
            social=1.5,
            seed=9,
        ),
        evaluator=sphere_evaluator,
    )

    result = optimizer.run()
    history = result.swarm.history

    assert len(history) == 10
    assert all(
        current.global_best_fitness <= previous.global_best_fitness
        for previous, current in zip(history, history[1:])
    )
