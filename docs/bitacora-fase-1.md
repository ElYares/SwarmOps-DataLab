# Bitácora Fase 1

## Contexto

Durante la Fase 1 se probaron manualmente tres bloques del optimizador:

- encoding y decoding de variables mixtas
- cálculo de fitness
- ejecución del PSO sobre una función `Sphere`

La corrida se ejecutó con:

```bash
PYTHONPATH=apps/optimizer python3 apps/optimizer/examples/demo_runner.py
```

## Salida observada

```text
=== Encoding Demo ===
decoded: {'cpu_limit': 1.75, 'workers': 8, 'cache_enabled': True, 'compression': 'zstd'}
clipped: [0.5, 16.0, 1.0, 2.0]
encoded: [2.0, 4.0, 1.0, 2.0]
roundtrip: {'cpu_limit': 2.0, 'workers': 4, 'cache_enabled': True, 'compression': 'none'}

=== FITNESS RESULT===
{'raw_metrics': {'p95_latency_ms': 200.0, 'error_rate': 0.02, 'requests_per_second': 3000.0}, 'oriented_metrics': {'p95_latency_ms': 200.0, 'error_rate': 0.02, 'requests_per_second': -3000.0}, 'normalized_metrics': {'p95_latency_ms': 0.25, 'error_rate': 0.19999999999999998, 'requests_per_second': 0.5}, 'weighted_contributions': {'p95_latency_ms': 0.125, 'error_rate': 0.05999999999999999, 'requests_per_second': 0.1}, 'fitness_score': 0.285}

=== PSO DEMO ===
best_fitness: 0.00019093074846646276
best_config: {'x': 0.013794671256544488, 'y': -0.0007986196781497867}
history_len: 30
```

## Interpretación de la salida

## 1. Encoding Demo

```text
decoded: {'cpu_limit': 1.75, 'workers': 8, 'cache_enabled': True, 'compression': 'zstd'}
```

Aquí se tomó una posición numérica interna del PSO y se convirtió a una configuración real.

Interpretación:

- `cpu_limit = 1.75`
  porque es `float` y se mantiene continuo dentro de bounds
- `workers = 8`
  porque el valor continuo se redondeó desde `7.6`
- `cache_enabled = True`
  porque el valor estaba por arriba del umbral `0.5`
- `compression = "zstd"`
  porque el índice numérico cayó en la categoría correspondiente

Luego:

```text
clipped: [0.5, 16.0, 1.0, 2.0]
```

Esto confirma que `clip_position()` recortó valores fuera de rango:

- `cpu_limit` se recortó al mínimo `0.5`
- `workers` se recortó al máximo `16`
- `cache_enabled` se recortó a `1.0`
- `compression` se recortó al índice máximo válido `2.0`

Luego:

```text
encoded: [2.0, 4.0, 1.0, 2.0]
roundtrip: {'cpu_limit': 2.0, 'workers': 4, 'cache_enabled': True, 'compression': 'none'}
```

Aquí se probó el camino inverso:

- una configuración real se convirtió a vector numérico
- luego se volvió a decodificar
- el resultado se mantuvo consistente

Conclusión del bloque:

- `encode_config()` y `decode_position()` están alineados
- la proyección entre espacio del PSO y configuración real es estable

## 2. Fitness Result

Primero:

```text
'raw_metrics': {'p95_latency_ms': 200.0, 'error_rate': 0.02, 'requests_per_second': 3000.0}
```

Estas son las métricas originales tal como las recibiría el motor desde un evaluador.

Después:

```text
'oriented_metrics': {'p95_latency_ms': 200.0, 'error_rate': 0.02, 'requests_per_second': -3000.0}
```

Aquí se aplicó la orientación de objetivos:

- `p95_latency_ms` y `error_rate` se dejan igual porque son métricas a minimizar
- `requests_per_second` se invierte a negativo porque era una métrica a maximizar

Esto permite trabajar internamente con una sola regla:

- menor fitness = mejor configuración

Después:

```text
'normalized_metrics': {'p95_latency_ms': 0.25, 'error_rate': 0.19999999999999998, 'requests_per_second': 0.5}
```

Cada métrica se llevó a escala `[0, 1]` usando sus rangos de referencia:

- `p95_latency_ms = 200` en rango `100-500` da `0.25`
- `error_rate = 0.02` en rango `0.0-0.1` da `0.2`
- `requests_per_second = 3000` en rango `1000-5000` da `0.5` después de orientación

Nota:

- `0.19999999999999998` es ruido normal de punto flotante en Python

Después:

```text
'weighted_contributions': {'p95_latency_ms': 0.125, 'error_rate': 0.05999999999999999, 'requests_per_second': 0.1}
```

Aquí se multiplicó cada métrica normalizada por su peso:

- `0.25 * 0.5 = 0.125`
- `0.2 * 0.3 = 0.06`
- `0.5 * 0.2 = 0.1`

Finalmente:

```text
'fitness_score': 0.285
```

Se sumaron las contribuciones:

- `0.125 + 0.06 + 0.1 = 0.285`

Conclusión del bloque:

- el pipeline de fitness está funcionando
- la orientación de métricas `maximize` funciona
- la normalización y ponderación producen una señal única interpretable

## 3. PSO Demo

```text
best_fitness: 0.00019093074846646276
best_config: {'x': 0.013794671256544488, 'y': -0.0007986196781497867}
history_len: 30
```

En esta prueba se ejecutó PSO sobre la función:

```text
Sphere(x, y) = x² + y²
```

El óptimo global teórico es:

```text
x = 0
y = 0
fitness = 0
```

El resultado obtenido indica:

- el optimizador encontró una configuración muy cercana a `(0, 0)`
- el `best_fitness` quedó muy cerca de `0`
- `history_len = 30` confirma que se registró una entrada por iteración

Conclusión del bloque:

- las partículas se inicializan correctamente
- el cálculo de velocidad y movimiento funciona
- el swarm actualiza mejor local y mejor global
- el optimizador converge razonablemente en una función simple

## Qué hace cada función principal

## En `encoding/variable.py`

### `build_variable(name, raw_spec)`

Construye una variable tipada desde un spec parecido al YAML.

### `build_variables(raw_variables)`

Construye toda la lista de variables preservando orden.

### `FloatVariable.decode(value)`

Deja el valor continuo dentro de bounds.

### `IntVariable.decode(value)`

Recorta y redondea a entero.

### `BoolVariable.decode(value)`

Convierte un valor en `[0,1]` a `True/False` con umbral.

### `CategoricalVariable.decode(value)`

Convierte un índice numérico a una categoría válida.

### `encode(value)`

Hace el camino inverso: valor real a espacio numérico del PSO.

## En `encoding/bounds.py`

### `clip(value, lower, upper)`

Recorta un valor escalar a un rango.

### `clip_position(position, variables)`

Recorta una posición completa usando los bounds declarados.

### `normalize(value, lower, upper)`

Lleva un valor a escala `[0,1]`.

### `denormalize(value, lower, upper)`

Hace el camino inverso desde `[0,1]`.

### `normalize_position(position, variables)`

Normaliza todas las dimensiones de una posición.

## En `encoding/decoder.py`

### `decode_position(position, variables)`

Convierte un vector del PSO a configuración real usable.

### `encode_config(config, variables)`

Convierte una configuración real a vector numérico.

### `vector_layout(variables)`

Describe el layout del vector: orden, tipo e intervalo por dimensión.

## En `constraints/validator.py`

### `validate_variable_schema(raw_variables)`

Valida el bloque de variables del experimento.

### `validate_position_dimension(position, variables)`

Valida que el vector tenga la dimensión correcta.

### `validate_config_keys(config, variables)`

Valida que la configuración tenga exactamente las variables esperadas.

## En `fitness/normalization.py`

### `build_objective_directions(minimize, maximize)`

Construye el mapa de dirección de cada métrica.

### `orient_value(value, direction)`

Convierte una métrica a espacio interno de minimización.

### `orient_range(metric_range, direction)`

Orienta el rango de referencia para normalizar correctamente.

### `normalize_metric(value, metric_range)`

Aplica min-max scaling con clipping.

### `normalize_metrics(oriented_metrics, oriented_ranges)`

Normaliza todas las métricas objetivo.

## En `fitness/calculator.py`

### `FitnessSpec.from_experiment(...)`

Construye la especificación de fitness desde objetivos, pesos y rangos.

### `calculate_fitness(raw_metrics, spec)`

Ejecuta el pipeline completo:

- orientación
- normalización
- ponderación
- suma del `fitness_score`
- generación de trazabilidad completa

### `FitnessResult.to_dict()`

Serializa el resultado para impresión, persistencia o reportes.

## En `pso/particle.py`

### `Particle.register_evaluation(...)`

Guarda la evaluación actual y actualiza el mejor local si hubo mejora.

## En `pso/velocity.py`

### `initial_velocity(bounds, rng)`

Genera la velocidad inicial aleatoria.

### `update_velocity(...)`

Aplica la fórmula clásica de PSO.

### `update_position(position, velocity)`

Mueve la partícula en espacio continuo.

## En `pso/swarm.py`

### `SwarmState.register_global_candidate(particle)`

Actualiza el mejor global del swarm.

### `SwarmState.record_iteration()`

Guarda un snapshot del mejor estado global por iteración.

## En `pso/optimizer.py`

### `PSOOptimizer.run()`

Ejecuta el ciclo completo del optimizador.

### `_initialize_particles()`

Inicializa partículas y velocidades.

### `_evaluate_particle()`

Decodifica la posición y llama al evaluador.

### `_resolve_fitness()`

Resuelve el fitness desde el evaluador o lo calcula si se pasa un `FitnessSpec`.

### `_advance_particles()`

Actualiza velocidad y posición del swarm.

## Conclusión general

La salida observada confirma que ya funcionan correctamente:

- representación de variables mixtas
- clipping y decoding
- cálculo de fitness con trazabilidad
- convergencia básica del PSO
- historial por iteración
- reproducibilidad razonable con `seed`

## Validación automatizada ya existente

Además de la corrida manual, la librería ya cuenta con pruebas automatizadas para:

- contrato de variables mixtas
- bounds, clipping y vector layout
- normalización y cálculo de fitness
- convergencia sobre `Sphere`
- convergencia sobre `Rastrigin`
- soporte de variables mixtas en PSO
- reproducibilidad por `seed`
- serialización del resultado del optimizador

## Ajustes de cierre agregados después de la demo manual

Después de validar el demo, se reforzó el cierre de Fase 1 con estos puntos:

- prueba de integración del flujo `evaluator -> metrics -> fitness_spec -> calculate_fitness`
- trazabilidad serializable por evaluación con:
  - `iteration`
  - `particle_index`
  - `position`
  - `config`
  - `metrics`
  - `status`
  - `duration_ms`
  - `artifacts`
  - `fitness_score`
  - `fitness_breakdown`
- pruebas de borde para:
  - `status != completed`
  - falta de `fitness_score` y `fitness_spec`
  - monotonicidad del `global_best` en el historial

## Estado real de Fase 1

La fase ya no está en arranque. El núcleo técnico del optimizador quedó funcional y probado a nivel local.

Lo pendiente ya no es construir el PSO base, sino cerrar el contrato que consumirá la futura capa de API/workers:

- shape final de persistencia de runs y evaluations
- validaciones adicionales del evaluador
- acoplamiento formal con los contratos de Fase 2

## Siguiente paso sugerido

El siguiente paso natural ya no es otra demo matemática. Lo correcto es preparar el contrato de integración para Fase 2:

- definir payload de run/evaluation persistible
- mapear el resultado del optimizador al modelo de API
- conectar un evaluador simplificado más cercano al dominio real
