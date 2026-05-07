"""Variable contracts for the PSO search space.

This module defines the formal model used by the optimizer to represent mixed
variables. The PSO core only operates on a continuous numeric vector, so every
domain variable must expose:

- its encoded bounds in the continuous search space
- a deterministic decoder from encoded value to domain value
- an encoder from domain value back to numeric space

The rest of the optimizer can treat every variable uniformly through the
``VariableDefinition`` protocol implemented by the dataclasses below.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable, Mapping, Sequence


class VariableType(str, Enum):
    """Supported variable kinds for the initial PSO engine."""

    FLOAT = "float"
    INT = "int"
    BOOL = "bool"
    CATEGORICAL = "categorical"


@dataclass(frozen=True)
class VariableDefinition:
    """Base contract for a variable projected into the PSO search space.

    Subclasses define the exact encoding and decoding behavior for each domain
    type. The encoded space is always numeric because PSO updates positions and
    velocities as vectors of floats.
    """

    name: str
    variable_type: VariableType

    @property
    def encoded_bounds(self) -> tuple[float, float]:
        """Return the lower and upper bounds in encoded space."""
        raise NotImplementedError

    def clip_encoded(self, value: float) -> float:
        """Clamp an encoded value to the valid domain of the variable."""
        lower, upper = self.encoded_bounds
        return min(max(float(value), lower), upper)

    def decode(self, value: float) -> Any:
        """Convert an encoded value into its domain representation."""
        raise NotImplementedError

    def encode(self, value: Any) -> float:
        """Convert a domain value into its encoded numeric representation."""
        raise NotImplementedError

    def to_spec(self) -> dict[str, Any]:
        """Serialize the variable definition into a plain dictionary."""
        raise NotImplementedError


@dataclass(frozen=True)
class FloatVariable(VariableDefinition):
    """Continuous variable with numeric min/max bounds."""

    min_value: float
    max_value: float

    def __post_init__(self) -> None:
        if self.min_value >= self.max_value:
            raise ValueError(
                f"float variable '{self.name}' requires min_value < max_value"
            )

    @property
    def encoded_bounds(self) -> tuple[float, float]:
        return (float(self.min_value), float(self.max_value))

    def decode(self, value: float) -> float:
        return self.clip_encoded(value)

    def encode(self, value: Any) -> float:
        return self.clip_encoded(float(value))

    def to_spec(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "type": self.variable_type.value,
            "min": self.min_value,
            "max": self.max_value,
        }


@dataclass(frozen=True)
class IntVariable(VariableDefinition):
    """Discrete integer variable optimized in continuous space."""

    min_value: int
    max_value: int

    def __post_init__(self) -> None:
        if self.min_value >= self.max_value:
            raise ValueError(
                f"int variable '{self.name}' requires min_value < max_value"
            )

    @property
    def encoded_bounds(self) -> tuple[float, float]:
        return (float(self.min_value), float(self.max_value))

    def decode(self, value: float) -> int:
        clipped = self.clip_encoded(value)
        return int(round(clipped))

    def encode(self, value: Any) -> float:
        integer_value = int(value)
        return self.clip_encoded(float(integer_value))

    def to_spec(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "type": self.variable_type.value,
            "min": self.min_value,
            "max": self.max_value,
        }


@dataclass(frozen=True)
class BoolVariable(VariableDefinition):
    """Boolean variable represented as a clamped value in the [0, 1] interval."""

    threshold: float = 0.5

    def __post_init__(self) -> None:
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError(
                f"bool variable '{self.name}' requires threshold in [0, 1]"
            )

    @property
    def encoded_bounds(self) -> tuple[float, float]:
        return (0.0, 1.0)

    def decode(self, value: float) -> bool:
        clipped = self.clip_encoded(value)
        return clipped >= self.threshold

    def encode(self, value: Any) -> float:
        if isinstance(value, bool):
            return 1.0 if value else 0.0
        if isinstance(value, (int, float)):
            return self.clip_encoded(float(value))
        raise TypeError(f"bool variable '{self.name}' received unsupported value")

    def to_spec(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "type": self.variable_type.value,
            "threshold": self.threshold,
        }


@dataclass(frozen=True)
class CategoricalVariable(VariableDefinition):
    """Categorical variable encoded as a numeric index range.

    A categorical variable is projected to the interval ``[0, n - 1]`` where
    ``n`` is the number of possible values. Decoding rounds the encoded value
    to the closest valid index after clipping.
    """

    values: tuple[str, ...]

    def __post_init__(self) -> None:
        if len(self.values) == 0:
            raise ValueError(
                f"categorical variable '{self.name}' requires at least one value"
            )
        if len(set(self.values)) != len(self.values):
            raise ValueError(
                f"categorical variable '{self.name}' contains duplicate values"
            )

    @property
    def encoded_bounds(self) -> tuple[float, float]:
        return (0.0, float(len(self.values) - 1))

    def decode(self, value: float) -> str:
        clipped = self.clip_encoded(value)
        index = int(round(clipped))
        return self.values[index]

    def encode(self, value: Any) -> float:
        try:
            index = self.values.index(str(value))
        except ValueError as exc:
            raise ValueError(
                f"categorical variable '{self.name}' received unknown value '{value}'"
            ) from exc
        return float(index)

    def to_spec(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "type": self.variable_type.value,
            "values": list(self.values),
        }


MixedVariable = FloatVariable | IntVariable | BoolVariable | CategoricalVariable


def build_variable(name: str, raw_spec: Mapping[str, Any]) -> MixedVariable:
    """Build a typed variable definition from a YAML-like mapping.

    The function is intentionally strict because this contract becomes the
    foundation for particle initialization, decoding and later persistence.
    """

    raw_type = raw_spec.get("type")
    if raw_type is None:
        raise ValueError(f"variable '{name}' is missing required field 'type'")

    try:
        variable_type = VariableType(str(raw_type))
    except ValueError as exc:
        raise ValueError(
            f"variable '{name}' has unsupported type '{raw_type}'"
        ) from exc

    if variable_type is VariableType.FLOAT:
        return FloatVariable(
            name=name,
            variable_type=variable_type,
            min_value=float(raw_spec["min"]),
            max_value=float(raw_spec["max"]),
        )

    if variable_type is VariableType.INT:
        return IntVariable(
            name=name,
            variable_type=variable_type,
            min_value=int(raw_spec["min"]),
            max_value=int(raw_spec["max"]),
        )

    if variable_type is VariableType.BOOL:
        threshold = float(raw_spec.get("threshold", 0.5))
        return BoolVariable(
            name=name,
            variable_type=variable_type,
            threshold=threshold,
        )

    if variable_type is VariableType.CATEGORICAL:
        values = tuple(_coerce_values(raw_spec.get("values"), name))
        return CategoricalVariable(
            name=name,
            variable_type=variable_type,
            values=values,
        )

    raise ValueError(f"variable '{name}' could not be built")


def build_variables(raw_variables: Mapping[str, Mapping[str, Any]]) -> list[MixedVariable]:
    """Build a stable list of typed variables from an experiment spec.

    The input order is preserved because the order becomes the vector layout used
    by particles and decoders.
    """

    return [build_variable(name, spec) for name, spec in raw_variables.items()]


def variable_names(variables: Sequence[MixedVariable]) -> list[str]:
    """Return the stable variable ordering used by the encoded vector."""

    return [variable.name for variable in variables]


def _coerce_values(raw_values: Any, name: str) -> Iterable[str]:
    if not isinstance(raw_values, Sequence) or isinstance(raw_values, (str, bytes)):
        raise ValueError(
            f"categorical variable '{name}' requires a sequence field 'values'"
        )
    return [str(value) for value in raw_values]
