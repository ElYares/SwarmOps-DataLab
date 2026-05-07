"""Validation utilities for experiment variable definitions.

This module validates the variable block before the optimizer constructs any
particles. Rejecting malformed schemas early is cheaper and clearer than
discovering problems during a swarm iteration.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from swarmops_optimizer.encoding.variable import MixedVariable, build_variables


def validate_variable_schema(raw_variables: Mapping[str, Mapping[str, Any]]) -> list[MixedVariable]:
    """Validate and build the experiment variable definitions.

    Returns the typed variables when the schema is valid. This makes the
    function useful both as a validator and as the canonical builder used by the
    optimizer entrypoint.
    """

    if not raw_variables:
        raise ValueError("experiment requires at least one variable definition")

    variables = build_variables(raw_variables)
    _validate_unique_names(variables)
    return variables


def validate_position_dimension(
    position: Sequence[float],
    variables: Sequence[MixedVariable],
) -> None:
    """Ensure the encoded vector matches the expected number of variables."""

    if len(position) != len(variables):
        raise ValueError(
            "encoded position dimension does not match variable definitions: "
            f"{len(position)} != {len(variables)}"
        )


def validate_config_keys(
    config: Mapping[str, Any],
    variables: Sequence[MixedVariable],
) -> None:
    """Validate that a decoded configuration covers exactly the declared variables."""

    expected_keys = {variable.name for variable in variables}
    actual_keys = set(config.keys())

    missing = expected_keys - actual_keys
    unexpected = actual_keys - expected_keys

    if missing:
        raise ValueError(
            "configuration is missing required variables: "
            + ", ".join(sorted(missing))
        )
    if unexpected:
        raise ValueError(
            "configuration contains unexpected variables: "
            + ", ".join(sorted(unexpected))
        )


def _validate_unique_names(variables: Sequence[MixedVariable]) -> None:
    names = [variable.name for variable in variables]
    if len(names) != len(set(names)):
        raise ValueError("variable names must be unique")
