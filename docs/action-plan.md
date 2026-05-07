# SwarmOps DataLab Action Plan

## 1. Objetivo del documento

Definir un plan de ejecución profesional para construir el MVP local de **SwarmOps DataLab** sin caer en un prototipo desordenado. Este documento ordena el trabajo por fases, aclara prioridades, fija entregables, identifica riesgos y establece criterios de salida antes de empezar a programar.

## 2. Resultado esperado del MVP

Al cerrar el MVP, el proyecto debe permitir:

- levantar la plataforma local con `make up`
- responder `GET /health` desde la API
- ejecutar experimentos `deploy` y `etl` desde YAML
- registrar runs, evaluaciones y artefactos
- calcular fitness con PSO reproducible
- generar reportes Markdown en `artifacts/reports/`
- dejar preparada una base limpia para observabilidad, dashboard y motores futuros

## 3. Principios de arquitectura

- **Separación estricta de responsabilidades**: API, workers, motor PSO, runners, métricas y reporting deben quedar desacoplados.
- **Diseño reemplazable**: el motor PSO Python debe poder sustituirse luego por C++ sin rehacer el backend.
- **Reproducibilidad**: cada run debe persistir seed, configuración, artefactos y contexto mínimo de ejecución.
- **Local-first**: el MVP debe correr por Docker Compose en workstation local, sin dependencias de nube.
- **Observabilidad desde el inicio**: aunque Grafana y Prometheus entren después, logs estructurados y estados claros son obligatorios desde la fase inicial.
- **Evolución incremental**: primero flujo funcional end-to-end, luego profundidad técnica.

## 4. Alcance del MVP

### Incluido

- documentación base
- estructura del monorepo
- PSO core en Python
- API inicial en Go con Fiber
- PostgreSQL y Redis
- persistencia básica de experimentos, runs y evaluaciones
- ejecución local de experimento ETL demo
- ejecución local de experimento deploy demo
- generación de reportes Markdown
- artefactos y outputs versionados por run

### Diferido

- dashboard web completo
- pagmo2 / C++
- Dagster
- Kubernetes
- multiobjetivo real con Pareto
- comparación avanzada de algoritmos
- operación distribuida o multi-host

## 5. Orden recomendado de implementación

El orden no debe seguir solo la lista de componentes, sino la ruta crítica para tener valor funcional rápido:

1. Base documental y estructura del repositorio
2. Contratos de configuración YAML y modelo de dominio
3. PSO core en Python con pruebas
4. API Go + PostgreSQL + Redis + migraciones
5. Worker ETL y experimento ETL demo
6. Reportes Markdown y artefactos
7. Worker deploy + demo API + k6
8. Observabilidad base
9. Dashboard y motores futuros

## 6. Plan por fases

## Fase 0. Foundation y diseño base

### Objetivo

Crear la base documental, la estructura del repositorio y los contratos iniciales del sistema.

### Entregables

- `README.md`
- `docs/architecture.md`
- `docs/requirements.md`
- `docs/roadmap.md`
- `docs/pso.md`
- `docs/etl.md`
- `experiments/deploy-demo.yml`
- `experiments/etl-orders.yml`
- `Makefile`
- `infra/compose/docker-compose.yml`
- `.env.example`
- estructura de carpetas completa

### Decisiones a cerrar en esta fase

- convención de nombres del monorepo
- esquema de configuración por entorno
- formato exacto del YAML
- layout de artefactos por run
- naming de tablas y entidades
- política de seguridad para rutas permitidas
- modelo de integración entre API y workers

### Criterio de salida

Existe una base documental coherente y la estructura del repo ya refleja el diseño objetivo del sistema.

## Fase 1. Dominio y contratos técnicos

### Objetivo

Definir con precisión los contratos antes de implementar flujo real.

### Entregables

- esquema lógico de entidades
- validaciones del YAML por modo
- contrato de ejecución de worker
- contrato de intercambio con el motor PSO
- contrato de métricas normalizadas
- contrato de reporte Markdown

### Tareas principales

- definir tipos de variables: `float`, `int`, `bool`, `categorical`
- definir codificación interna de variables mixtas para PSO
- definir formato estándar de métricas de evaluación
- definir estados de run y estados de evaluación
- definir estrategia de fitness normalizado
- definir estructura de carpetas por artefacto: logs, outputs, k6, reports

### Criterio de salida

Los contratos están cerrados y no dependen todavía de decisiones ad hoc durante implementación.

## Fase 2. PSO core en Python

### Objetivo

Construir el motor PSO desacoplado, reproducible y listo para integrarse con cualquier evaluador.

### Entregables

- módulo `apps/optimizer/`
- partículas, swarm, update de velocidad y posición
- encoder / decoder de variables mixtas
- manejo de bounds
- fitness calculator con pesos configurables
- seed reproducible
- pruebas unitarias
- pruebas con funciones `Sphere` y `Rastrigin`
- pruebas con variables mixtas

### Decisiones de diseño

- el PSO no debe conocer Docker, k6, PostgreSQL ni ETL
- el evaluador debe inyectarse como dependencia o interfaz
- la salida del optimizador debe ser serializable en JSON
- los objetivos de maximización deben invertirse de forma explícita
- la normalización debe ser configurable y estable

### Riesgos

- tratamiento incorrecto de variables categóricas
- fitness sesgado por escalas incompatibles
- pérdida de reproducibilidad por uso inconsistente del seed

### Criterio de salida

El motor PSO puede correr pruebas deterministas, soporta variables mixtas y produce trazabilidad completa por iteración y partícula.

## Fase 3. API Go + persistencia + cola

### Objetivo

Habilitar el núcleo operativo del sistema: registrar experimentos, crear runs, persistir resultados y disparar procesamiento asíncrono.

### Entregables

- app `apps/api/`
- configuración por variables de entorno
- conexión a PostgreSQL
- integración Redis
- migraciones
- endpoints base
- healthcheck
- repositorios y servicios del dominio
- job manager inicial

### Endpoints del MVP

- `POST /api/v1/experiments`
- `GET /api/v1/experiments`
- `GET /api/v1/experiments/{id}`
- `POST /api/v1/experiments/{id}/runs`
- `GET /api/v1/runs/{id}`
- `GET /api/v1/runs/{id}/evaluations`
- `GET /api/v1/runs/{id}/best`
- `GET /health`

### Decisiones de diseño

- la API solo coordina y persiste; no ejecuta benchmarks pesados
- los workers consumen jobs desde Redis
- el YAML original se guarda completo en PostgreSQL
- los errores operativos deben quedar persistidos en el run

### Criterio de salida

Se pueden crear experimentos y runs desde la API, y los jobs quedan listos para consumo por workers.

## Fase 4. Worker ETL y flujo end-to-end inicial

### Objetivo

Entregar primero un flujo funcional completo con menor complejidad operativa que el modo deploy.

### Justificación

El modo ETL tiene menos variabilidad externa que Docker + benchmark + healthcheck + métricas de contenedores. Conviene usarlo como primer flujo end-to-end para validar arquitectura, persistencia, artefactos y reportes.

### Entregables

- `apps/etl-runner/`
- dataset demo
- pipeline `orders_etl.py`
- ejecución parametrizada del pipeline
- medición de tiempo y memoria
- conteo de filas procesadas y fallidas
- cálculo de `rows_per_second`
- almacenamiento de outputs Parquet o DuckDB
- persistencia de evaluaciones
- reporte Markdown del run

### Criterio de salida

`swarmops run experiments/etl-orders.yml` ejecuta un run completo, registra evaluaciones y genera reporte.

## Fase 5. Reportes y capa analítica de métricas

### Objetivo

Convertir resultados crudos en información operable.

### Entregables

- normalización de métricas
- agregación por run
- ranking de configuraciones
- curva de fitness por iteración
- top 10 configuraciones
- conclusiones automáticas
- reporte Markdown estandarizado

### Contenido mínimo del reporte

- nombre del experimento
- modo
- fecha y seed
- YAML usado
- mejor configuración
- top configuraciones
- métricas principales
- resumen por iteración
- tabla de evaluaciones
- rutas de artefactos
- conclusión automática

### Criterio de salida

Cada run produce un reporte legible y útil para comparar decisiones del PSO.

## Fase 6. Worker deploy y benchmark real

### Objetivo

Completar el segundo modo del MVP: optimización de despliegues Docker con benchmark real.

### Entregables

- demo API dockerizada
- benchmark `k6`
- runner de Docker Compose
- generador de `docker-compose.override.yml`
- espera activa por healthcheck
- parser de métricas de `k6`
- lectura de métricas básicas de contenedor
- cálculo de fitness deploy
- persistencia de evaluaciones y artefactos

### Riesgos

- tiempos altos de evaluación por partícula
- inestabilidad del entorno local
- ruido de métricas por uso concurrente del host
- fallos de healthcheck o cleanup incompleto

### Mitigaciones

- límites conservadores de partículas e iteraciones en el demo
- timeouts estrictos
- limpieza de overrides temporales
- aislamiento por prefijos de proyecto Compose
- reintentos controlados y errores persistidos

### Criterio de salida

`swarmops run experiments/deploy-demo.yml` ejecuta un run real con métricas de benchmark y reporte final.

## Fase 7. Observabilidad base

### Objetivo

Hacer visible el comportamiento del sistema y reducir tiempo de diagnóstico.

### Entregables

- logs estructurados
- métricas de API
- métricas de workers
- configuración de Prometheus
- Grafana base
- cAdvisor
- Node Exporter

### Criterio de salida

Se puede diagnosticar un run fallido y observar tiempos, errores y consumo básico del sistema.

## Fase 8. CLI de producto

### Objetivo

Ofrecer una interfaz operativa consistente para usuario local.

### Entregables

- `swarmops run <yaml>`
- `swarmops experiments list`
- `swarmops runs list`
- `swarmops runs show <run_id>`
- `swarmops report <run_id>`

### Enfoque recomendado

La CLI debe ser delgada. Debe validar entrada, invocar API y mostrar estado, evitando duplicar lógica del backend.

### Criterio de salida

La operación principal del MVP se puede ejecutar desde CLI sin acceder directamente a la API.

## Fase 9. Hardening del MVP

### Objetivo

Cerrar huecos antes de expandir la plataforma.

### Entregables

- pruebas mínimas integradas
- linting y formateo
- manejo consistente de errores
- validación de seguridad sobre rutas y scripts
- documentación final de operación local

### Criterio de salida

El MVP es demostrable, mantenible y razonablemente seguro para uso local controlado.

## 7. Ruta crítica

La ruta crítica real del proyecto es:

1. contratos y estructura
2. PSO core estable
3. persistencia y jobs
4. flujo ETL end-to-end
5. reportes
6. flujo deploy end-to-end

Si cualquiera de estos puntos queda débil, el resto del sistema se vuelve costoso de corregir.

## 8. Estrategia de implementación recomendada

### Sprint 1

- estructura del repo
- documentación base
- YAML demos
- `Makefile`
- Compose base
- contrato de configuración

### Sprint 2

- PSO core Python
- pruebas unitarias
- contrato de evaluación
- serialización de resultados

### Sprint 3

- API Go
- PostgreSQL
- Redis
- migraciones
- endpoints base

### Sprint 4

- worker ETL
- pipeline demo
- persistencia de evaluaciones
- reporte Markdown

### Sprint 5

- worker deploy
- demo API
- k6
- parser de métricas
- reporte deploy

### Sprint 6

- observabilidad
- endurecimiento
- CLI final
- documentación operativa

## 9. Diseño técnico recomendado por componente

## API Go

- capas: `http -> service -> repository -> infrastructure`
- usar interfaces en repositorios y dispatch de jobs
- Fiber como capa HTTP, no como contenedor de negocio
- validación de payloads separada del dominio

## Worker

- un worker por tipo de optimización
- contrato común de job
- estado explícito: `pending`, `running`, `completed`, `failed`
- persistencia incremental por evaluación, no solo al final

## PSO Engine

- librería Python independiente
- interfaz de `evaluate(config) -> metrics + fitness`
- soporte de encoder/decoder sin dependencias del backend
- versionado explícito del algoritmo

## ETL Runner

- pipelines ejecutables de forma aislada
- parámetros por CLI o env vars
- salida de métricas en JSON estándar
- escritura a Parquet y opción DuckDB

## Deploy Runner

- runner aislado de Docker Compose
- override temporal por evaluación
- parseo estructurado de `k6`
- timeouts y cleanup controlado

## Reporting

- plantillas Markdown
- datasets derivados para futura visualización
- resumen ejecutivo + tabla detallada

## 10. Riesgos principales y mitigación

### Riesgo 1. Acoplamiento excesivo entre API, worker y PSO

Mitigación:

- definir contratos antes de codificar
- aislar el evaluador del motor PSO
- hacer que la API solo coordine y persista

### Riesgo 2. Complejidad temprana del modo deploy

Mitigación:

- implementar primero ETL
- usar un demo acotado con recursos pequeños
- limitar partículas e iteraciones iniciales

### Riesgo 3. Fitness inestable o engañoso

Mitigación:

- documentar fórmula y normalización
- registrar métricas crudas y métricas derivadas
- probar con funciones conocidas y con escenarios controlados

### Riesgo 4. Resultados no reproducibles

Mitigación:

- persistir seed
- versionar YAML, scripts y contexto
- evitar valores implícitos no guardados

### Riesgo 5. Mala experiencia operativa local

Mitigación:

- `Makefile` simple
- `.env.example`
- healthchecks
- documentación clara de arranque y troubleshooting

## 11. Decisiones que conviene tomar antes de programar

- si la CLI inicial será Go, Python o shell wrapper
- si el scheduler será simple con Redis lists o un job framework
- si las migraciones de PostgreSQL se harán con herramienta Go o SQL puro
- cómo se representará el hash de commit y el ambiente del run
- si los reportes se generan dentro del worker o como paso posterior del pipeline
- qué tan estricta será la whitelist de rutas ejecutables

## 12. Definición de Done del MVP

El MVP se considera terminado cuando:

- `make up` levanta el stack base
- la API responde `GET /health`
- existen los dos YAML demo
- el modo `etl` corre end-to-end con PSO
- el modo `deploy` corre end-to-end con PSO
- cada run persiste metadata y evaluaciones
- cada run genera un reporte Markdown
- hay pruebas mínimas del PSO
- la documentación permite a otra persona ejecutar el proyecto localmente

## 13. Lo que no vamos a hacer al inicio

- Kubernetes
- Dagster
- C++
- MOPSO
- dashboard completo
- paralelismo distribuido
- orquestación multi-host

Esto no se elimina del roadmap; solo se pospone para proteger la calidad del MVP.

## 14. Siguiente paso recomendado

Después de aprobar este plan, el siguiente bloque de trabajo debe ser **Fase 0 completa**:

- crear estructura de carpetas
- escribir documentación base
- definir `Makefile`
- crear `docker-compose.yml` base
- crear YAMLs demo
- dejar listo el cascarón del monorepo para empezar con el PSO core
