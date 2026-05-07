"""Swarm state and iteration history for the PSO optimizer."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import inf
from typing import Any

from .particle import Particle


@dataclass
class IterationRecord:
    """Serializable snapshot of the best known swarm state at an iteration."""

    iteration: int
    global_best_fitness: float
    global_best_position: list[float]
    global_best_config: dict[str, Any] | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "iteration": self.iteration,
            "global_best_fitness": self.global_best_fitness,
            "global_best_position": list(self.global_best_position),
            "global_best_config": self.global_best_config,
        }


@dataclass
class SwarmState:
    """Global PSO state shared across all particles."""

    particles: list[Particle]
    iteration: int = 0
    global_best_position: list[float] | None = None
    global_best_fitness: float = inf
    global_best_config: dict[str, Any] | None = None
    global_best_metrics: dict[str, float] | None = None
    history: list[IterationRecord] = field(default_factory=list)

    def register_global_candidate(self, particle: Particle) -> bool:
        """Update the global best if a particle improved the swarm."""

        if particle.current_fitness is None:
            raise ValueError("particle must be evaluated before updating global best")

        if particle.current_fitness < self.global_best_fitness:
            self.global_best_fitness = particle.current_fitness
            self.global_best_position = list(particle.position)
            self.global_best_config = (
                dict(particle.current_config) if particle.current_config else None
            )
            self.global_best_metrics = (
                dict(particle.current_metrics) if particle.current_metrics else None
            )
            return True
        return False

    def record_iteration(self) -> None:
        """Persist a serializable snapshot of the current best swarm state."""

        if self.global_best_position is None:
            raise ValueError("cannot record iteration before a global best exists")

        self.history.append(
            IterationRecord(
                iteration=self.iteration,
                global_best_fitness=self.global_best_fitness,
                global_best_position=list(self.global_best_position),
                global_best_config=(
                    dict(self.global_best_config) if self.global_best_config else None
                ),
            )
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "iteration": self.iteration,
            "global_best_position": list(self.global_best_position)
            if self.global_best_position
            else None,
            "global_best_fitness": self.global_best_fitness,
            "global_best_config": self.global_best_config,
            "global_best_metrics": self.global_best_metrics,
            "particles": [particle.to_dict() for particle in self.particles],
            "history": [record.to_dict() for record in self.history],
        }
