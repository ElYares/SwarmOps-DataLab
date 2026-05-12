"""PSO primitives and swarm orchestration."""

from .optimizer import (
    EvaluationContext,
    EvaluationOutcome,
    OptimizationResult,
    OptimizerConfig,
    PSOOptimizer,
)
from .particle import EvaluationRecord, Particle
from .swarm import IterationRecord, SwarmState
from .velocity import initial_velocity, update_position, update_velocity

__all__ = [
    "EvaluationContext",
    "EvaluationRecord",
    "EvaluationOutcome",
    "IterationRecord",
    "OptimizationResult",
    "OptimizerConfig",
    "PSOOptimizer",
    "Particle",
    "SwarmState",
    "initial_velocity",
    "update_position",
    "update_velocity",
]
