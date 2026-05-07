"""Tests for the mixed-variable encoding contract."""

from swarmops_optimizer.constraints.validator import (
    validate_config_keys,
    validate_position_dimension,
    validate_variable_schema,
)
from swarmops_optimizer.encoding.bounds import (
    clip_position,
    denormalize,
    normalize,
    normalize_position,
)
from swarmops_optimizer.encoding.decoder import decode_position, encode_config, vector_layout
from swarmops_optimizer.encoding.variable import (
    BoolVariable,
    CategoricalVariable,
    FloatVariable,
    IntVariable,
    VariableType,
    build_variables,
)


def test_build_variables_preserves_declared_order() -> None:
    variables = build_variables(
        {
            "cpu_limit": {"type": "float", "min": 0.5, "max": 4.0},
            "workers": {"type": "int", "min": 1, "max": 16},
            "cache_enabled": {"type": "bool"},
            "compression": {
                "type": "categorical",
                "values": ["snappy", "zstd", "none"],
            },
        }
    )

    assert [variable.name for variable in variables] == [
        "cpu_limit",
        "workers",
        "cache_enabled",
        "compression",
    ]


def test_decode_position_supports_mixed_variable_types() -> None:
    variables = [
        FloatVariable("cpu_limit", VariableType.FLOAT, 0.5, 4.0),
        IntVariable("workers", VariableType.INT, 1, 16),
        BoolVariable("cache_enabled", VariableType.BOOL),
        CategoricalVariable(
            "compression",
            VariableType.CATEGORICAL,
            ("snappy", "zstd", "none"),
        ),
    ]

    decoded = decode_position([1.75, 7.6, 0.8, 1.2], variables)

    assert decoded == {
        "cpu_limit": 1.75,
        "workers": 8,
        "cache_enabled": True,
        "compression": "zstd",
    }


def test_encode_config_round_trips_with_decode() -> None:
    variables = build_variables(
        {
            "memory_limit_mb": {"type": "int", "min": 256, "max": 4096},
            "use_lazy": {"type": "bool"},
            "compression": {
                "type": "categorical",
                "values": ["snappy", "zstd", "none"],
            },
        }
    )
    config = {
        "memory_limit_mb": 1024,
        "use_lazy": True,
        "compression": "none",
    }

    encoded = encode_config(config, variables)
    decoded = decode_position(encoded, variables)

    assert decoded == config


def test_clip_and_normalize_position_respect_variable_bounds() -> None:
    variables = build_variables(
        {
            "cpu_limit": {"type": "float", "min": 0.5, "max": 4.0},
            "workers": {"type": "int", "min": 1, "max": 16},
            "use_lazy": {"type": "bool"},
        }
    )

    clipped = clip_position([-1.0, 25.0, 5.0], variables)
    normalized = normalize_position(clipped, variables)

    assert clipped == [0.5, 16.0, 1.0]
    assert normalized == [0.0, 1.0, 1.0]


def test_scalar_normalize_and_denormalize_round_trip() -> None:
    normalized = normalize(7.5, 5.0, 10.0)
    denormalized = denormalize(normalized, 5.0, 10.0)

    assert normalized == 0.5
    assert denormalized == 7.5


def test_schema_validation_rejects_empty_variable_blocks() -> None:
    try:
        validate_variable_schema({})
    except ValueError as exc:
        assert str(exc) == "experiment requires at least one variable definition"
    else:
        raise AssertionError("expected schema validation to fail")


def test_position_dimension_validation_rejects_wrong_vector_size() -> None:
    variables = build_variables({"workers": {"type": "int", "min": 1, "max": 16}})

    try:
        validate_position_dimension([1.0, 2.0], variables)
    except ValueError as exc:
        assert "dimension does not match" in str(exc)
    else:
        raise AssertionError("expected position validation to fail")


def test_config_key_validation_rejects_missing_and_unexpected_keys() -> None:
    variables = build_variables(
        {
            "workers": {"type": "int", "min": 1, "max": 16},
            "use_lazy": {"type": "bool"},
        }
    )

    try:
        validate_config_keys({"workers": 4}, variables)
    except ValueError as exc:
        assert "missing required variables" in str(exc)
    else:
        raise AssertionError("expected missing-key validation to fail")

    try:
        validate_config_keys(
            {"workers": 4, "use_lazy": False, "unknown": 1},
            variables,
        )
    except ValueError as exc:
        assert "unexpected variables" in str(exc)
    else:
        raise AssertionError("expected unexpected-key validation to fail")


def test_vector_layout_exposes_encoded_metadata() -> None:
    variables = build_variables(
        {
            "compression": {
                "type": "categorical",
                "values": ["snappy", "zstd", "none"],
            }
        }
    )

    layout = vector_layout(variables)

    assert layout == [
        {
            "index": 0,
            "name": "compression",
            "type": "categorical",
            "lower_bound": 0.0,
            "upper_bound": 2.0,
        }
    ]
