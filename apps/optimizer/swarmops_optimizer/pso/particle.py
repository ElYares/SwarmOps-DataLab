"""Particle state used by the PSO optimizer."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import inf
from typing import Any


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
    current_config: dict[str, Any] | None = None
    current_metrics: dict[str, float] | None = None
    current_fitness: float | None = None

    def __post_init__(self) -> None:
        if not self.best_position:
            self.best_position = list(self.position)

    def register_evaluation(
        self,
        *,
        config: dict[str, Any],
        metrics: dict[str, float],
        fitness: float,
    ) -> bool:
        """Update current state and personal best after an evaluation.

        Returns ``True`` when the evaluation improved the particle's personal
        best.
        """

        self.current_config = dict(config)
        self.current_metrics = dict(metrics)
        self.current_fitness = float(fitness)

        if self.current_fitness < self.best_fitness:
            self.best_fitness = self.current_fitness
            self.best_position = list(self.position)
            self.best_config = dict(config)
            self.best_metrics = dict(metrics)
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
            "current_config": self.current_config,
            "current_metrics": self.current_metrics,
            "current_fitness": self.current_fitness,
        }
