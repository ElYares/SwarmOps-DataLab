# ETL Mode

## Objetivo

El modo ETL optimiza pipelines de transformación de datos midiendo desempeño y calidad de salida bajo diferentes configuraciones candidatas.

## Caso de uso del MVP

El primer pipeline demo transformará un dataset de órdenes hacia formatos analíticos locales como Parquet y opcionalmente DuckDB.

Variables candidatas típicas:

- `chunk_size`
- `workers`
- `batch_size`
- `compression`
- `use_lazy`

## Flujo conceptual

```text
experiment YAML
  -> API / CLI
  -> Redis job
  -> ETL Worker
  -> PSO
  -> ETL Runner
  -> métricas
  -> fitness
  -> PostgreSQL + artifacts
  -> reporte Markdown
```

## Responsabilidades del ETL Runner

- cargar dataset de entrada
- recibir parámetros dinámicos
- ejecutar pipeline
- escribir salida
- generar métricas estructuradas
- devolver estado y artefactos

El ETL Runner no debe contener lógica de optimización.

## Métricas mínimas del modo ETL

- `execution_time_seconds`
- `memory_peak_mb`
- `rows_processed`
- `failed_rows`
- `rows_per_second`
- `output_size_mb`

## Artefactos esperados

- salida Parquet
- salida DuckDB opcional
- métricas crudas en JSON
- logs del pipeline
- reporte final del run

## Contrato esperado del pipeline

Entrada:

- dataset de origen
- ruta de salida
- parámetros del experimento
- contexto de ejecución

Salida:

- archivo o dataset resultante
- métricas del pipeline
- estado de ejecución
- cantidad de filas procesadas y fallidas

## Consideraciones de diseño

- el pipeline debe ser ejecutable de forma aislada
- la medición debe ser consistente entre corridas
- la captura de errores debe ser explícita y persistible
- la escritura debe ocurrir en rutas controladas del workspace

## Riesgos específicos

- alta variabilidad por I/O local
- datasets inconsistentes o corruptos
- explosión de memoria por parámetros agresivos
- métricas engañosas si no se separan filas procesadas de filas correctas

## Mitigaciones

- usar datasets demo controlados
- registrar tamaño de entrada y salida
- limitar rangos de variables iniciales
- guardar métricas crudas además del fitness final

## Evolución futura

- múltiples pipelines ETL
- integración con Dagster
- métricas de calidad de datos más ricas
- perfiles por tipo de dataset
- ejecución paralela o distribuida
