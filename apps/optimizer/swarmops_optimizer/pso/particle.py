"""Particle state used by the PSO optimizer."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import inf
from typing import Any

from swarmops_optimizer.fitness import FitnessResult


@dataclass(frozen=True)
class EvaluationRecord:
    """Serializable trace of a single particle evaluation."""

    iteration: int
    particle_index: int
    position: list[float]
    config: dict[str, Any]
    metrics: dict[str, float]
    status: str
    duration_ms: int | None
    artifacts: list[dict[str, Any]]
    fitness_score: float
    fitness_breakdown: dict[str, object]

    def to_dict(self) -> dict[str, Any]:
        return {
            "iteration": self.iteration,
            "particle_index": self.particle_index,
            "position": list(self.position),
            "config": self.config,
            "metrics": self.metrics,
            "status": self.status,
            "duration_ms": self.duration_ms,
            "artifacts": self.artifacts,
            "fitness_score": self.fitness_score,
            "fitness_breakdown": self.fitness_breakdown,
        }

    @classmethod
    def from_components(
        cls,
        *,
        iteration: int,
        particle_index: int,
        position: list[float],
        config: dict[str, Any],
        metrics: dict[str, float],
        status: str,
        duration_ms: int | None,
        artifacts: list[dict[str, Any]],
        fitness_result: FitnessResult,
    ) -> EvaluationRecord:
        return cls(
            iteration=iteration,
            particle_index=particle_index,
            position=list(position),
            config=dict(config),
            metrics=dict(metrics),
            status=status,
            duration_ms=duration_ms,
            artifacts=[dict(artifact) for artifact in artifacts],
            fitness_score=fitness_result.fitness_score,
            fitness_breakdown=fitness_result.to_dict(),
        )


@dataclass
class Particle:
    """A single PSO particle and its tracked best state.

    The optimizer updates position and velocity in encoded numeric space, while
    decoded configs and metrics are preserved for traceability and persistence.
    """

    index: int
    position: list[float]
    velocity: list[float]
    best_position: list[float] = field(default_factory=list)
    best_fitness: float = inf
    best_config: dict[str, Any] | None = None
    best_metrics: dict[str, float] | None = None
    best_evaluation: EvaluationRecord | None = None
    current_config: dict[str, Any] | None = None
    current_metrics: dict[str, float] | None = None
    current_fitness: float | None = None
    current_evaluation: EvaluationRecord | None = None
    evaluation_history: list[EvaluationRecord] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.best_position:
            self.best_position = list(self.position)

    def register_evaluation(
        self,
        *,
        config: dict[str, Any],
        metrics: dict[str, float],
        fitness: float,
        evaluation: EvaluationRecord,
    ) -> bool:
        """Update current state and personal best after an evaluation.

        Returns ``True`` when the evaluation improved the particle's personal
        best.
        """

        self.current_config = dict(config)
        self.current_metrics = dict(metrics)
        self.current_fitness = float(fitness)
        self.current_evaluation = evaluation
        self.evaluation_history.append(evaluation)

        if self.current_fitness < self.best_fitness:
            self.best_fitness = self.current_fitness
            self.best_position = list(self.position)
            self.best_config = dict(config)
            self.best_metrics = dict(metrics)
            self.best_evaluation = evaluation
            return True
        return False

    def to_dict(self) -> dict[str, Any]:
        """Serialize the particle into a persistence-friendly structure."""

        return {
            "index": self.index,
            "position": list(self.position),
            "velocity": list(self.velocity),
            "best_position": list(self.best_position),
            "best_fitness": self.best_fitness,
            "best_config": self.best_config,
            "best_metrics": self.best_metrics,
            "best_evaluation": (
                self.best_evaluation.to_dict() if self.best_evaluation else None
            ),
            "current_config": self.current_config,
            "current_metrics": self.current_metrics,
            "current_fitness": self.current_fitness,
            "current_evaluation": (
                self.current_evaluation.to_dict()
                if self.current_evaluation
                else None
            ),
            "evaluation_history": [
                evaluation.to_dict() for evaluation in self.evaluation_history
            ],
        }
