"""PSO optimizer orchestration.

This module wires together:

- variable decoding
- evaluator execution
- optional fitness calculation
- particle updates
- swarm-level best tracking
"""

from __future__ import annotations

from dataclasses import dataclass, field
from random import Random
from typing import Any, Callable, Protocol, Sequence

from swarmops_optimizer.encoding.bounds import clip_position, encoded_bounds
from swarmops_optimizer.encoding.decoder import decode_position, vector_layout
from swarmops_optimizer.encoding.variable import MixedVariable
from swarmops_optimizer.fitness import FitnessResult, FitnessSpec, calculate_fitness

from .particle import EvaluationRecord, Particle
from .swarm import SwarmState
from .velocity import initial_velocity, update_position, update_velocity


@dataclass(frozen=True)
class EvaluationContext:
    """Metadata passed to the evaluator for traceability."""

    iteration: int
    particle_index: int
    position: list[float]
    config: dict[str, Any]


@dataclass(frozen=True)
class EvaluationOutcome:
    """Standardized evaluator response consumed by the optimizer."""

    metrics: dict[str, float] = field(default_factory=dict)
    status: str = "completed"
    duration_ms: int | None = None
    artifacts: list[dict[str, Any]] = field(default_factory=list)
    fitness_score: float | None = None
    fitness_result: FitnessResult | None = None


class Evaluator(Protocol):
    """Callable contract used by the optimizer to score a configuration."""

    def __call__(
        self,
        config: dict[str, Any],
        context: EvaluationContext,
    ) -> EvaluationOutcome: ...


@dataclass(frozen=True)
class OptimizerConfig:
    """Static configuration for a PSO run."""

    particles: int
    iterations: int
    inertia: float
    cognitive: float
    social: float
    seed: int

    def __post_init__(self) -> None:
        if self.particles <= 0:
            raise ValueError("particles must be greater than zero")
        if self.iterations <= 0:
            raise ValueError("iterations must be greater than zero")


@dataclass
class OptimizationResult:
    """Serializable outcome of a full PSO run."""

    swarm: SwarmState
    vector_layout: list[dict[str, Any]]

    @property
    def best_fitness(self) -> float:
        return self.swarm.global_best_fitness

    @property
    def best_config(self) -> dict[str, Any] | None:
        return self.swarm.global_best_config

    def to_dict(self) -> dict[str, Any]:
        return {
            "best_fitness": self.best_fitness,
            "best_config": self.best_config,
            "vector_layout": self.vector_layout,
            "swarm": self.swarm.to_dict(),
        }


class PSOOptimizer:
    """Coordinate particle initialization, evaluation and swarm updates."""

    def __init__(
        self,
        *,
        variables: Sequence[MixedVariable],
        config: OptimizerConfig,
        evaluator: Evaluator,
        fitness_spec: FitnessSpec | None = None,
    ) -> None:
        self.variables = list(variables)
        self.config = config
        self.evaluator = evaluator
        self.fitness_spec = fitness_spec
        self.rng = Random(config.seed)
        self._bounds = encoded_bounds(self.variables)

    def run(self) -> OptimizationResult:
        """Run the full PSO optimization loop."""

        swarm = SwarmState(particles=self._initialize_particles())

        for iteration in range(self.config.iterations):
            swarm.iteration = iteration

            for particle in swarm.particles:
                outcome = self._evaluate_particle(particle, iteration)
                fitness_result = self._resolve_fitness(outcome)

                evaluation = EvaluationRecord.from_components(
                    iteration=iteration,
                    particle_index=particle.index,
                    position=particle.position,
                    config=particle.current_config or {},
                    metrics=fitness_result.raw_metrics,
                    status=outcome.status,
                    duration_ms=outcome.duration_ms,
                    artifacts=outcome.artifacts,
                    fitness_result=fitness_result,
                )

                particle.register_evaluation(
                    config=particle.current_config or {},
                    metrics=fitness_result.raw_metrics,
                    fitness=fitness_result.fitness_score,
                    evaluation=evaluation,
                )
                swarm.register_global_candidate(particle)

            swarm.record_iteration()

            if iteration < self.config.iterations - 1:
                if swarm.global_best_position is None:
                    raise ValueError("global best must exist before moving particles")
                self._advance_particles(swarm.particles, swarm.global_best_position)

        return OptimizationResult(
            swarm=swarm,
            vector_layout=vector_layout(self.variables),
        )

    def _initialize_particles(self) -> list[Particle]:
        particles: list[Particle] = []
        for index in range(self.config.particles):
            position = [
                self.rng.uniform(lower, upper)
                for lower, upper in self._bounds
            ]
            velocity = initial_velocity(self._bounds, self.rng)
            particles.append(Particle(index=index, position=position, velocity=velocity))
        return particles

    def _evaluate_particle(self, particle: Particle, iteration: int) -> EvaluationOutcome:
        config = decode_position(particle.position, self.variables)
        particle.current_config = dict(config)
        context = EvaluationContext(
            iteration=iteration,
            particle_index=particle.index,
            position=list(particle.position),
            config=dict(config),
        )
        return self.evaluator(config, context)

    def _resolve_fitness(self, outcome: EvaluationOutcome) -> FitnessResult:
        if outcome.status != "completed":
            raise ValueError(f"evaluation failed with status '{outcome.status}'")

        if outcome.fitness_result is not None:
            return outcome.fitness_result

        if outcome.fitness_score is not None:
            return FitnessResult(
                raw_metrics=dict(outcome.metrics),
                oriented_metrics=dict(outcome.metrics),
                normalized_metrics=dict(outcome.metrics),
                weighted_contributions={"fitness_score": float(outcome.fitness_score)},
                fitness_score=float(outcome.fitness_score),
            )

        if self.fitness_spec is None:
            raise ValueError(
                "optimizer requires either outcome.fitness_score or a fitness_spec"
            )

        return calculate_fitness(outcome.metrics, self.fitness_spec)

    def _advance_particles(
        self,
        particles: Sequence[Particle],
        global_best_position: Sequence[float],
    ) -> None:
        for particle in particles:
            particle.velocity = update_velocity(
                position=particle.position,
                velocity=particle.velocity,
                personal_best=particle.best_position,
                global_best=global_best_position,
                inertia=self.config.inertia,
                cognitive=self.config.cognitive,
                social=self.config.social,
                rng=self.rng,
            )
            next_position = update_position(
                position=particle.position,
                velocity=particle.velocity,
            )
            particle.position = clip_position(next_position, self.variables)
