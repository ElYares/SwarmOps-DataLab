# Architecture

## Objetivo

SwarmOps DataLab está diseñado como una plataforma local de experimentación donde **PSO decide qué configuración probar**, y el sistema ejecuta una evaluación real para convertir esa decisión en métricas y fitness.

## Vista de alto nivel

```text
Usuario
  |
  +--> CLI / Dashboard
          |
          v
        API Go
          |
          v
      Job Manager
          |
          v
       Redis Queue
          |
    +-----+------+
    |            |
    v            v
Deploy Worker   ETL Worker
    |            |
    +-----+------+
          |
          v
      PSO Engine
          |
          v
       Evaluator
    deploy | etl
          |
          v
  métricas crudas y derivadas
          |
    +-----+-------------------+
    |                         |
    v                         v
PostgreSQL               DuckDB / Parquet
    |                         |
    +------------+------------+
                 |
                 v
      Reportes / Grafana / Dashboard
```

## Principios de diseño

- **Motor PSO desacoplado**: no debe depender de Docker, k6, PostgreSQL ni Fiber.
- **Workers especializados**: cada modo tiene runner, métricas y manejo de errores propios.
- **Persistencia incremental**: una evaluación debe guardarse aunque el run completo falle después.
- **Reproducibilidad**: seed, YAML, artefactos y contexto del run deben quedar registrados.
- **Sustitución futura**: debe ser posible cambiar el motor PSO Python por C++.

## Componentes principales

## 1. CLI / Dashboard

Interfaz de entrada para operadores y analistas.

Responsabilidades:

- ejecutar experimentos
- consultar runs
- descargar o mostrar reportes
- en el futuro, comparar resultados históricos

## 2. API Go

Es la capa de coordinación del sistema.

Responsabilidades:

- registrar experimentos
- validar YAML
- crear runs
- persistir metadata
- publicar jobs a Redis
- exponer consultas HTTP para runs, evaluaciones y mejores configuraciones

La API no debe correr benchmarks pesados ni pipelines ETL directamente.

## 3. Redis Queue

Canal desacoplado entre la API y los workers.

Responsabilidades:

- almacenar jobs pendientes
- desacoplar tiempo de respuesta HTTP del tiempo real de ejecución
- permitir reintentos y estados explícitos

## 4. Workers

### Deploy Optimizer Worker

Responsable de:

- consumir jobs `deploy`
- generar candidatos desde PSO
- aplicar configuración a Docker Compose
- ejecutar benchmark con k6
- recolectar métricas
- calcular fitness
- persistir evaluaciones y artefactos

### ETL Optimizer Worker

Responsable de:

- consumir jobs `etl`
- generar candidatos desde PSO
- ejecutar pipelines parametrizados
- medir tiempo, memoria, filas y tamaño de salida
- calcular fitness
- persistir evaluaciones y artefactos

## 5. PSO Engine

Librería independiente en Python.

Responsabilidades:

- modelar partículas y swarm
- actualizar posición y velocidad
- mantener local best y global best
- soportar variables mixtas
- aplicar bounds
- normalizar métricas y calcular fitness

Contrato esperado:

`config candidata -> evaluador -> métricas -> fitness -> estado del swarm`

## 6. Evaluadores

### Evaluador Deploy

Opera contra un target dockerizado real.

Pasos esperados:

1. construir override temporal
2. levantar o reiniciar target
3. esperar healthcheck
4. correr benchmark k6
5. leer métricas del benchmark y del contenedor
6. devolver métricas estandarizadas

### Evaluador ETL

Opera contra un pipeline Python parametrizable.

Pasos esperados:

1. inyectar variables del experimento
2. ejecutar pipeline
3. medir tiempo y memoria
4. contar filas procesadas y fallidas
5. medir tamaño de salida
6. devolver métricas estandarizadas

## 7. Capa de métricas

Responsable de convertir datos crudos en un formato comparable.

Entradas posibles:

- JSON de k6
- logs estructurados
- métricas de Docker
- resultados ETL
- archivos CSV o JSON auxiliares

Salidas esperadas:

- métricas estandarizadas por evaluación
- KPIs por run
- datasets para reportes y análisis

## 8. Persistencia

### PostgreSQL

Sistema de registro operativo.

Guardar:

- experiments
- experiment_runs
- particles
- evaluations
- artifacts
- etl_datasets
- deployment_targets

### DuckDB / Parquet

Capa analítica local para datasets derivados y análisis históricos.

## 9. Artefactos

Cada run debe generar una carpeta lógica con:

- YAML original
- logs
- resultados de benchmark
- outputs ETL
- datasets analíticos
- reporte Markdown

## Flujos principales

## Flujo deploy

```text
YAML -> API -> Redis -> Deploy Worker -> PSO
     -> override Compose -> benchmark k6 -> métricas
     -> fitness -> PostgreSQL + artifacts -> reporte
```

## Flujo ETL

```text
YAML -> API -> Redis -> ETL Worker -> PSO
     -> ETL Runner -> métricas -> fitness
     -> PostgreSQL + Parquet/DuckDB + artifacts -> reporte
```

## Estrategia de evolución

### MVP

- ejecución local
- PSO simple
- PostgreSQL + Redis
- reportes Markdown
- ETL y deploy demo

### Fases futuras

- Dashboard web
- observabilidad avanzada
- motor C++ con pagmo2
- algoritmos multiobjetivo
- integración con Dagster
- soporte de Kubernetes

## Decisiones relevantes del diseño base

- ETL se implementa antes que deploy para validar el flujo end-to-end con menor complejidad operativa.
- La CLI debe ser delgada y delegar la lógica a la API.
- Los experimentos se modelan como contratos YAML versionables.
- Los artefactos forman parte del resultado del run, no un efecto secundario opcional.
