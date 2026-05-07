# Roadmap

## Estado general

Roadmap orientado a construir primero un **MVP funcional local** y luego abrir capacidad de evolución.

## Fase 0 - Foundation

**Estado:** en progreso

Entregables:

- estructura del monorepo
- README
- documentos base
- YAMLs demo
- `.env.example`
- `Makefile`
- `docker-compose.yml` base

## Fase 1 - PSO Core en Python

**Estado:** pendiente

Entregables:

- partículas y swarm
- encoder / decoder de variables mixtas
- bounds
- cálculo de fitness
- seed reproducible
- pruebas unitarias y funciones benchmark

## Fase 2 - API Go + PostgreSQL + Redis

**Estado:** pendiente

Entregables:

- Fiber API
- configuración por entorno
- conexión a PostgreSQL
- migraciones
- integración Redis
- endpoints base
- persistencia de experimentos y runs

## Fase 3 - ETL Optimizer MVP

**Estado:** pendiente

Entregables:

- dataset demo
- pipeline `orders_etl.py`
- worker ETL
- métricas de tiempo, memoria y filas
- persistencia de evaluaciones
- primer reporte Markdown end-to-end

## Fase 4 - Deploy Optimizer MVP

**Estado:** pendiente

Entregables:

- demo API dockerizada
- benchmark k6
- worker deploy
- override de Compose
- parser de métricas
- fitness deploy
- reportes

## Fase 5 - Observabilidad

**Estado:** pendiente

Entregables:

- métricas de API
- métricas de workers
- Prometheus
- Grafana
- cAdvisor
- Node Exporter

## Fase 6 - CLI operativa

**Estado:** pendiente

Entregables:

- `swarmops run`
- `swarmops experiments list`
- `swarmops runs list`
- `swarmops runs show`
- `swarmops report`

## Fase 7 - Dashboard Web

**Estado:** futuro

Entregables:

- lista de experimentos
- detalle de run
- curva de fitness
- tabla de evaluaciones
- mejores configuraciones

## Fase 8 - Motor C++ y extensiones avanzadas

**Estado:** futuro

Entregables:

- `cpp-optimizer`
- integración pagmo2
- comparativas Python vs C++
- base para algoritmos multiobjetivo

## Orden de construcción recomendado

1. Foundation y contratos
2. PSO core
3. API y persistencia
4. ETL end-to-end
5. Reportes
6. Deploy end-to-end
7. Observabilidad
8. Dashboard
9. Extensiones futuras

## Hitos del MVP

- Hito 1: repo y documentación listos
- Hito 2: PSO probado con variables mixtas
- Hito 3: API registra experimentos y runs
- Hito 4: ETL demo corre end-to-end
- Hito 5: deploy demo corre end-to-end
- Hito 6: reportes y observabilidad base
