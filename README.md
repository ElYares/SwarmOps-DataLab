# SwarmOps DataLab

SwarmOps DataLab es una plataforma local para experimentar y optimizar configuraciones de infraestructura y pipelines de datos usando **Particle Swarm Optimization (PSO)** como motor de decisión.

El objetivo del proyecto no es entregar un script académico aislado, sino una base profesional para:

- optimizar despliegues Docker con benchmark real
- optimizar pipelines ETL con métricas comparables
- persistir runs, evaluaciones y artefactos
- generar reportes reproducibles
- preparar el camino para observabilidad, dashboard y motores avanzados

## Estado actual

El repositorio está en **Fase 0 - Foundation**.

En esta fase se entrega:

- estructura base del monorepo
- documentación principal
- experimentos YAML demo
- `docker-compose.yml` base
- `Makefile` inicial
- contratos conceptuales para PSO, ETL y arquitectura

Todavía no están implementados el motor PSO, la API Go ni los workers de ejecución. Esos componentes llegan en las siguientes fases.

## Modos del sistema

### 1. Deploy Optimization

Optimiza la configuración de una aplicación dockerizada evaluando combinaciones candidatas con benchmark y métricas operativas.

Flujo esperado:

`YAML -> API/CLI -> Worker Deploy -> PSO -> Docker Compose -> k6 -> métricas -> fitness -> reporte`

### 2. ETL Optimization

Optimiza pipelines de datos parametrizables midiendo tiempo, memoria, volumen procesado y calidad de salida.

Flujo esperado:

`YAML -> API/CLI -> Worker ETL -> PSO -> ETL Runner -> métricas -> fitness -> reporte`

## Stack objetivo

- Backend/API: Go + Fiber
- Persistencia: PostgreSQL
- Cola y coordinación: Redis
- Optimización inicial: Python + NumPy
- Optimización futura: C++ + pagmo2
- ETL: Python + Polars + DuckDB + Parquet
- Benchmark HTTP: k6
- Observabilidad: Prometheus + Grafana + cAdvisor + Node Exporter
- Artefactos: MinIO
- Orquestación local: Docker Compose

## Inicio rápido

```bash
cp .env.example .env
make setup
make up
```

Comandos útiles:

```bash
make down
make logs
make lint
make test
```

## Estructura del repositorio

```text
apps/
  api/              # API Go, dominio, persistencia y dispatch de jobs
  optimizer/        # Motor PSO Python desacoplado
  etl-runner/       # Pipelines y ejecución ETL parametrizable
  dashboard/        # UI futura
  cpp-optimizer/    # Motor avanzado futuro
benchmarks/
  k6/               # Scripts de carga
examples/           # Targets demo de deploy y ETL
experiments/        # Definiciones YAML de experimentos
infra/
  compose/          # Docker Compose local y observabilidad
  scripts/          # Utilidades operativas
datasets/           # Datasets de entrada locales
artifacts/          # Reportes, logs, k6 y outputs por run
docs/               # Diseño, requerimientos y roadmap
```

## Documentación

- [Plan de acción](docs/action-plan.md)
- [Plan por fases](docs/phases-plan.md)
- [Arquitectura](docs/architecture.md)
- [Requerimientos](docs/requirements.md)
- [Roadmap](docs/roadmap.md)
- [Guía de pruebas](docs/testing-guide.md)
- [PSO](docs/pso.md)
- [ETL](docs/etl.md)

## Roadmap corto

1. Foundation y contratos del dominio
2. PSO core en Python
3. API Go + PostgreSQL + Redis
4. Worker ETL end-to-end
5. Reportes Markdown
6. Worker deploy + k6
7. Observabilidad
8. Dashboard
9. Motor C++ y extensiones futuras

## Criterio del MVP

El MVP se considerará listo cuando permita:

- levantar el stack local
- ejecutar `swarmops run experiments/etl-orders.yml`
- ejecutar `swarmops run experiments/deploy-demo.yml`
- persistir runs y evaluaciones
- generar reportes Markdown por run

## Convenciones iniciales

- configuración por `.env`
- experimentos definidos en YAML
- artefactos por run en `artifacts/`
- diseño modular con separación entre API, workers y motor PSO
- enfoque local-first, sin dependencias de nube obligatorias
