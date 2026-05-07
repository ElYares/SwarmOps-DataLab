"""Bounds helpers for encoded PSO positions.

The PSO engine updates vectors in continuous space. This module centralizes the
rules that keep those vectors inside the valid domain declared by the variable
definitions.
"""

from __future__ import annotations

from typing import Sequence

from .variable import MixedVariable


def clip(value: float, lower: float, upper: float) -> float:
    """Clamp a scalar value into the inclusive [lower, upper] interval."""

    if lower > upper:
        raise ValueError("lower bound cannot be greater than upper bound")
    return min(max(float(value), lower), upper)


def normalize(value: float, lower: float, upper: float) -> float:
    """Project a scalar from [lower, upper] into [0, 1].

    This helper is useful for later normalization of positions or initialization
    strategies that need a common scale regardless of the original variable
    range.
    """

    if lower >= upper:
        raise ValueError("normalize requires lower < upper")
    clipped = clip(value, lower, upper)
    return (clipped - lower) / (upper - lower)


def denormalize(value: float, lower: float, upper: float) -> float:
    """Project a normalized scalar from [0, 1] back into [lower, upper]."""

    if lower >= upper:
        raise ValueError("denormalize requires lower < upper")
    normalized = clip(value, 0.0, 1.0)
    return lower + normalized * (upper - lower)


def clip_position(position: Sequence[float], variables: Sequence[MixedVariable]) -> list[float]:
    """Clamp each encoded dimension against its variable bounds."""

    _validate_dimensions(position, variables)
    return [
        variable.clip_encoded(value)
        for value, variable in zip(position, variables, strict=True)
    ]


def encoded_bounds(variables: Sequence[MixedVariable]) -> list[tuple[float, float]]:
    """Return the encoded bounds for each dimension in vector order."""

    return [variable.encoded_bounds for variable in variables]


def normalize_position(
    position: Sequence[float],
    variables: Sequence[MixedVariable],
) -> list[float]:
    """Normalize an encoded position into the common [0, 1] vector space."""

    _validate_dimensions(position, variables)
    normalized: list[float] = []
    for value, variable in zip(position, variables, strict=True):
        lower, upper = variable.encoded_bounds
        if lower == upper:
            normalized.append(0.0)
            continue
        normalized.append(normalize(value, lower, upper))
    return normalized


def _validate_dimensions(
    position: Sequence[float],
    variables: Sequence[MixedVariable],
) -> None:
    if len(position) != len(variables):
        raise ValueError(
            "position dimension does not match variable definitions: "
            f"{len(position)} != {len(variables)}"
        )
