# Testing Guide

## Estado actual

Ahorita se pueden probar tres bloques del optimizador:

- contrato de variables mixtas
- encoding / decoding y bounds
- cálculo de fitness

El núcleo PSO también queda cubierto por pruebas unitarias conforme avanza la Fase 1.

## Ejecutar toda la suite del optimizador

Desde la raíz del repositorio:

```bash
python3 -m pytest apps/optimizer/tests
```

Resultado esperado actual:

```text
16 passed
```

Ese número crecerá conforme agreguemos más pruebas del núcleo PSO.

## Probar encoding y decoding manualmente

```bash
PYTHONPATH=apps/optimizer python3 - <<'PY'
from swarmops_optimizer.encoding import build_variables, decode_position, encode_config

variables = build_variables({
    "cpu_limit": {"type": "float", "min": 0.5, "max": 4.0},
    "workers": {"type": "int", "min": 1, "max": 16},
    "cache_enabled": {"type": "bool"},
    "compression": {"type": "categorical", "values": ["snappy", "zstd", "none"]},
})

decoded = decode_position([1.75, 7.6, 0.8, 1.2], variables)
print("decoded:", decoded)

config = {
    "cpu_limit": 2.0,
    "workers": 4,
    "cache_enabled": True,
    "compression": "none",
}
encoded = encode_config(config, variables)
print("encoded:", encoded)
print("roundtrip:", decode_position(encoded, variables))
PY
```

Qué deberías observar:

- `float` se mantiene continuo dentro de bounds
- `int` se redondea al decodificar
- `bool` usa umbral `0.5`
- `categorical` se mapea por índice discreto

## Probar bounds manualmente

```bash
PYTHONPATH=apps/optimizer python3 - <<'PY'
from swarmops_optimizer.encoding import build_variables, clip_position, normalize_position

variables = build_variables({
    "cpu_limit": {"type": "float", "min": 0.5, "max": 4.0},
    "workers": {"type": "int", "min": 1, "max": 16},
    "use_lazy": {"type": "bool"},
})

position = [-1.0, 25.0, 5.0]
print("clipped:", clip_position(position, variables))
print("normalized:", normalize_position(position, variables))
PY
```

Qué deberías observar:

- todos los valores quedan recortados a rango
- la posición normalizada queda en `[0, 1]`

## Probar fitness manualmente

```bash
PYTHONPATH=apps/optimizer python3 - <<'PY'
from swarmops_optimizer.fitness import MetricRange, FitnessSpec, calculate_fitness

spec = FitnessSpec.from_experiment(
    minimize=["p95_latency_ms", "error_rate"],
    maximize=["requests_per_second"],
    weights={
        "p95_latency_ms": 0.5,
        "error_rate": 0.3,
        "requests_per_second": -0.2,
    },
    metric_ranges={
        "p95_latency_ms": MetricRange(100.0, 500.0),
        "error_rate": MetricRange(0.0, 0.1),
        "requests_per_second": MetricRange(1000.0, 5000.0),
    },
)

result = calculate_fitness(
    {
        "p95_latency_ms": 200.0,
        "error_rate": 0.02,
        "requests_per_second": 3000.0,
        "cpu_usage": 0.75,
    },
    spec,
)

print(result.to_dict())
PY
```

Qué deberías observar:

- `requests_per_second` se orienta internamente como minimización
- todas las métricas objetivo terminan normalizadas en `[0, 1]`
- `fitness_score` es la suma ponderada final
- también se devuelve trazabilidad completa

## Probar solo un archivo de tests

```bash
python3 -m pytest apps/optimizer/tests/test_variable_contracts.py
python3 -m pytest apps/optimizer/tests/test_fitness_calculator.py
```

## Regla de interpretación

En el optimizador:

- menor `fitness_score` significa mejor configuración
- mismo input + misma seed debe producir comportamiento comparable
- cualquier configuración decodificada debe respetar sus bounds
