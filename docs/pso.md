# PSO Design

## Propósito

El motor PSO será el componente que decide qué configuración candidata evaluar en cada iteración. Su responsabilidad es explorar el espacio de búsqueda, aprender de resultados previos y converger hacia mejores configuraciones.

## Requisitos del motor

El PSO del MVP debe:

- ser reproducible con `seed`
- soportar variables `float`, `int`, `bool` y `categorical`
- mantener `local_best` y `global_best`
- respetar límites
- operar desacoplado del backend y de la infraestructura
- producir trazabilidad por iteración y partícula

## Modelo conceptual

Cada partícula representa una configuración candidata del experimento.

Ejemplo en modo ETL:

```text
{
  "chunk_size": 50000,
  "workers": 4,
  "batch_size": 10000,
  "compression": "zstd",
  "use_lazy": true
}
```

Ejemplo en modo deploy:

```text
{
  "cpu_limit": 2.0,
  "memory_limit_mb": 1024,
  "workers": 8,
  "db_pool_size": 30,
  "cache_enabled": true
}
```

## Estrategia para variables mixtas

### Float

Se representa en continuo y se recorta por bounds.

### Int

Se optimiza en continuo y se discretiza en el decoder.

### Bool

Se puede modelar como valor continuo en `[0, 1]` y luego convertir por umbral.

### Categorical

Se codifica como índice numérico o proyección discreta. La decodificación debe ser estable y reproducible.

## Ciclo esperado del algoritmo

1. inicializar partículas
2. decodificar configuración candidata
3. ejecutar evaluación externa
4. recibir métricas
5. normalizar y calcular fitness
6. actualizar `local_best`
7. actualizar `global_best`
8. actualizar velocidad
9. actualizar posición
10. repetir hasta agotar iteraciones

## Fórmula base

El diseño inicial seguirá la forma clásica:

```text
v(t+1) = w * v(t) + c1 * r1 * (pbest - x) + c2 * r2 * (gbest - x)
x(t+1) = x(t) + v(t+1)
```

Donde:

- `w`: inercia
- `c1`: componente cognitivo
- `c2`: componente social
- `r1`, `r2`: factores aleatorios reproducibles

## Fitness

El sistema debe convertir métricas heterogéneas en una señal única de comparación.

Diseño base:

- métricas a minimizar permanecen con signo positivo
- métricas a maximizar se invierten internamente
- cada métrica debe normalizarse antes de ponderarse
- el fitness final es una suma ponderada

## Contrato entre PSO y evaluador

Entrada del evaluador:

- configuración candidata decodificada
- contexto del experimento
- metadata del run e iteración

Salida del evaluador:

```json
{
  "metrics": {
    "execution_time_seconds": 12.3,
    "memory_peak_mb": 512,
    "rows_processed": 1000000,
    "failed_rows": 0,
    "rows_per_second": 81300
  },
  "status": "completed",
  "artifacts": [],
  "duration_ms": 12345
}
```

El PSO no decide cómo se obtienen las métricas; solo las consume.

## Reproducibilidad

Cada run debe registrar:

- seed
- versión del algoritmo
- parámetros PSO
- variables del experimento
- métricas por evaluación
- mejor global por iteración

## Pruebas previstas

### Matemáticas

- función Sphere
- función Rastrigin

### Funcionales

- variables mixtas
- bounds correctos
- determinismo con la misma seed
- estabilidad del decoder

## Evolución futura

- estrategias de penalización por constraints
- paralelización de evaluaciones
- MOPSO
- integración con pagmo2
- comparación entre motores Python y C++
