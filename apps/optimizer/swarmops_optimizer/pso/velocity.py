"""Velocity update helpers for particle swarm optimization."""

from __future__ import annotations

from random import Random
from typing import Sequence


def initial_velocity(bounds: Sequence[tuple[float, float]], rng: Random) -> list[float]:
    """Generate an initial velocity vector scaled to each dimension span."""

    velocities: list[float] = []
    for lower, upper in bounds:
        span = upper - lower
        if span == 0:
            velocities.append(0.0)
            continue
        velocities.append(rng.uniform(-span, span))
    return velocities


def update_velocity(
    *,
    position: Sequence[float],
    velocity: Sequence[float],
    personal_best: Sequence[float],
    global_best: Sequence[float],
    inertia: float,
    cognitive: float,
    social: float,
    rng: Random,
) -> list[float]:
    """Compute the next velocity vector using the classic PSO formula."""

    next_velocity: list[float] = []
    for index, current_value in enumerate(position):
        r1 = rng.random()
        r2 = rng.random()
        inertia_term = inertia * velocity[index]
        cognitive_term = cognitive * r1 * (personal_best[index] - current_value)
        social_term = social * r2 * (global_best[index] - current_value)
        next_velocity.append(inertia_term + cognitive_term + social_term)
    return next_velocity


def update_position(
    *,
    position: Sequence[float],
    velocity: Sequence[float],
) -> list[float]:
    """Apply velocity to position without clipping.

    Bounds are applied by the optimizer after the movement so that this helper
    remains a pure vector operation.
    """

    return [current + delta for current, delta in zip(position, velocity, strict=True)]
