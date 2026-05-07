"""Tests for the core PSO implementation."""

from __future__ import annotations

from math import cos, pi

import pytest

from swarmops_optimizer.encoding import build_variables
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
