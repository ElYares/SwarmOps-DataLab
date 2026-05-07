"""Decoding and encoding helpers for mixed-variable PSO configurations."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from .bounds import clip_position
from .variable import MixedVariable


def decode_position(
    position: Sequence[float],
    variables: Sequence[MixedVariable],
) -> dict[str, Any]:
    """Decode an encoded PSO position into a domain-level configuration.

    The function first clips the position to guarantee stable decoding even if
    a previous velocity update overshot the declared bounds.
    """

    clipped_position = clip_position(position, variables)
    return {
        variable.name: variable.decode(value)
        for value, variable in zip(clipped_position, variables, strict=True)
    }


def encode_config(
    config: Mapping[str, Any],
    variables: Sequence[MixedVariable],
) -> list[float]:
    """Encode a domain configuration into the numeric search-space vector."""

    encoded: list[float] = []
    for variable in variables:
        if variable.name not in config:
            raise KeyError(
                f"configuration is missing required variable '{variable.name}'"
            )
        encoded.append(variable.encode(config[variable.name]))
    return encoded


def vector_layout(variables: Sequence[MixedVariable]) -> list[dict[str, Any]]:
    """Describe the order and bounds of the encoded vector.

    This metadata is useful later for debugging, persistence and report
    generation because it makes the numeric vector self-describing.
    """

    layout: list[dict[str, Any]] = []
    for index, variable in enumerate(variables):
        lower, upper = variable.encoded_bounds
        layout.append(
            {
                "index": index,
                "name": variable.name,
                "type": variable.variable_type.value,
                "lower_bound": lower,
                "upper_bound": upper,
            }
        )
    return layout
