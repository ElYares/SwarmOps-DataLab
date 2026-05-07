"""Variable encoding and decoding utilities."""

from .bounds import clip_position, denormalize, encoded_bounds, normalize, normalize_position
from .decoder import decode_position, encode_config, vector_layout
from .variable import (
    BoolVariable,
    CategoricalVariable,
    FloatVariable,
    IntVariable,
    MixedVariable,
    VariableDefinition,
    VariableType,
    build_variable,
    build_variables,
    variable_names,
)

__all__ = [
    "BoolVariable",
    "CategoricalVariable",
    "FloatVariable",
    "IntVariable",
    "MixedVariable",
    "VariableDefinition",
    "VariableType",
    "build_variable",
    "build_variables",
    "clip_position",
    "decode_position",
    "denormalize",
    "encode_config",
    "encoded_bounds",
    "normalize",
    "normalize_position",
    "variable_names",
    "vector_layout",
]
