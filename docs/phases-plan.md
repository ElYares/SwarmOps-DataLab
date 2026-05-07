# Plan de Trabajo por Fases

## Estado actual

- **Fase actual recomendada para iniciar:** Fase 1
- **Motivo:** la Fase 0 ya quedó completada con estructura, documentación base, YAMLs demo, `Makefile`, `.env.example` y `docker-compose.yml` inicial.

## Resumen ejecutivo

El proyecto se va a construir en fases secuenciales para proteger calidad, reducir retrabajo y llegar a un MVP local funcional antes de abrir frentes más costosos como observabilidad avanzada, dashboard o C++.

El orden correcto es:

1. Foundation y documentación base
2. Contratos técnicos y PSO core
3. API Go + PostgreSQL + Redis
4. Modo ETL end-to-end
5. Reportes y capa analítica
6. Modo deploy end-to-end
7. Observabilidad
8. CLI de producto
9. Dashboard futuro
10. C++ y extensiones futuras

---

## Fase 0. Foundation

### Estado

Completada.

### Objetivo

Dejar lista la base del repositorio, la documentación inicial y la estructura operativa mínima.

### Entregables

- estructura del monorepo
- `README.md`
- documentos base en `docs/`
- experimentos demo YAML
- `.env.example`
- `Makefile`
- `infra/compose/docker-compose.yml`

### Resultado

El proyecto ya tiene layout, contratos documentales base y arranque inicial del stack local.

---

## Fase 1. Contratos técnicos + PSO core

### Estado

Siguiente fase a ejecutar.

### Objetivo

Construir el núcleo técnico del optimizador y cerrar los contratos formales del dominio antes de meter infraestructura de ejecución real.

### Qué vamos a hacer

- definir el contrato exacto de variables mixtas
- definir la estrategia de codificación y decodificación
- definir el contrato del evaluador
- definir el formato estándar de métricas
- definir el cálculo de fitness normalizado
- implementar el PSO core en Python
- agregar pruebas matemáticas y funcionales

### Enfoque técnico de la fase

En esta fase todavía no vamos a depender de Go, PostgreSQL, Redis ni Docker. La meta es construir un núcleo de optimización desacoplado y estable, para que después la API y los workers solo lo integren, no lo rediseñen.

El trabajo se divide en ocho bloques:

1. cerrar contratos técnicos del optimizador
2. diseñar el modelo interno del PSO
3. resolver correctamente variables mixtas
4. definir bounds y validación
5. definir fitness y normalización
6. implementar el ciclo completo del optimizador
7. definir serialización del estado
8. cerrar con pruebas matemáticas y funcionales

### Contratos técnicos a definir

Primero se fija cómo se representa un experimento dentro del optimizador. Esto incluye:

- definición formal de variables `float`, `int`, `bool` y `categorical`
- representación interna numérica para PSO
- forma de decodificar la posición a una configuración usable
- contrato de salida del evaluador

El evaluador debe devolver una estructura equivalente a:

- `metrics`
- `fitness`
- `status`
- `duration`
- `artifacts`

### Modelo interno del PSO

El motor se organizará así:

- `particle.py`: estado de una partícula
- `swarm.py`: colección de partículas y mejor global
- `velocity.py`: actualización de velocidad
- `optimizer.py`: ciclo completo de iteraciones

Restricción importante:

El PSO debe ser agnóstico del dominio. No debe conocer Docker, ETL, PostgreSQL, Fiber ni Redis. Solo debe saber generar candidatos, enviarlos a un evaluador y actualizar el swarm con base en métricas y fitness.

### Estrategia para variables mixtas

La estrategia base recomendada es:

- `float`: continuo con bounds
- `int`: continuo internamente y redondeado al decodificar
- `bool`: valor continuo en `[0, 1]` con conversión por umbral
- `categorical`: índice continuo acotado y discretizado contra una lista de opciones

Esto permite usar una sola mecánica PSO sin tener que crear un optimizador distinto por tipo de variable.

### Bounds y validación

En `bounds.py` y `validator.py` se debe cubrir:

- límites mínimos y máximos
- clipping de posición
- sanitización de configuraciones inválidas
- validación del schema de variables

Esto protege al motor de configuraciones fuera de rango o definiciones inconsistentes.

### Fitness y normalización

En `normalization.py` y `calculator.py` se define cómo convertir métricas heterogéneas en una sola señal comparable.

Reglas base:

- métricas a minimizar conservan signo positivo
- métricas a maximizar se invierten internamente
- todas las métricas se normalizan antes de ponderarse
- el fitness final es una suma ponderada

Este punto es crítico porque un mal diseño de fitness hace que el PSO optimice ruido o sesgos de escala.

### Ciclo de ejecución esperado

El flujo interno del optimizador debe ser:

1. inicializar swarm
2. generar posiciones iniciales con `seed` reproducible
3. decodificar configuración candidata
4. pasarla a un evaluador abstracto
5. recibir métricas y fitness
6. actualizar `local_best`
7. actualizar `global_best`
8. actualizar velocidad y posición
9. repetir por iteración

### Serialización del estado

Desde esta fase se debe dejar claro cómo exportar:

- posición
- velocidad
- mejor local
- mejor global
- fitness por iteración

Esto permitirá que en fases posteriores la API, los workers, la persistencia y los reportes consuman el estado del optimizador sin acoplamiento extraño.

### Orden recomendado de implementación interna

1. `encoding/variable.py`
2. `encoding/bounds.py`
3. `encoding/decoder.py`
4. `constraints/validator.py`
5. `fitness/normalization.py`
6. `fitness/calculator.py`
7. `pso/particle.py`
8. `pso/velocity.py`
9. `pso/swarm.py`
10. `pso/optimizer.py`
11. pruebas unitarias

### Estrategia de pruebas

Las pruebas de esta fase se dividen en dos grupos:

- matemáticas: `Sphere` y `Rastrigin`
- funcionales: variables mixtas, bounds, determinismo por `seed`, decoder y serialización

Si estas pruebas no quedan sólidas, no conviene pasar a la Fase 2.

### Resultado esperado al cerrar la fase

Al terminar esta fase debe existir una librería Python capaz de:

- recibir una definición de variables
- generar partículas válidas
- evaluar candidatos mediante una interfaz abstracta
- actualizar el swarm de forma reproducible
- soportar variables mixtas
- exportar trazabilidad lista para API, workers y persistencia

### Progreso actual dentro de la fase

Estado del bloque inicial:

- contrato de variables mixtas: completado
- encoding y decoding: completado
- bounds: completado
- validación básica de schema: completado
- pruebas del contrato de variables: completadas

Siguiente bloque a ejecutar:

- `fitness/normalization.py`
- `fitness/calculator.py`

La razón de este orden es que no conviene construir `particle`, `swarm` y `optimizer` sin haber cerrado antes cómo se transforman métricas heterogéneas en una señal de fitness consistente.

### Plan de acción inmediato para fitness

#### 1. Definir contrato de métricas normalizadas

Primero se debe fijar cómo entra una evaluación al motor de fitness.

Entrada esperada:

- métricas crudas del evaluador
- lista de objetivos a minimizar
- lista de objetivos a maximizar
- pesos definidos en el experimento

Salida esperada:

- métricas orientadas a minimización
- métricas normalizadas
- contribución ponderada por métrica
- fitness total

#### 2. Implementar `fitness/normalization.py`

Este módulo debe encargarse de:

- convertir métricas a una escala comparable
- evitar que una métrica domine a las demás por su magnitud
- preparar señales consistentes para el cálculo final

Alcance recomendado del primer incremento:

- normalización min-max
- inversión interna de métricas a maximizar
- clipping defensivo en rangos inválidos
- helpers puros y deterministas

#### 3. Implementar `fitness/calculator.py`

Este módulo debe encargarse de:

- recibir métricas crudas
- aplicar orientación de objetivos
- normalizar
- aplicar pesos
- sumar contribuciones
- devolver fitness final y breakdown explicable

El resultado no debe ser solo un número. También debe devolver trazabilidad para debugging y reportes.

#### 4. Definir estructuras de salida

Se recomienda que el cálculo de fitness exponga:

- `raw_metrics`
- `oriented_metrics`
- `normalized_metrics`
- `weighted_contributions`
- `fitness_score`

Esto permitirá auditar por qué una configuración ganó o perdió.

#### 5. Cubrir pruebas del bloque

Las pruebas de fitness deben validar:

- orientación correcta de métricas a maximizar
- normalización estable
- suma ponderada correcta
- comportamiento con métricas faltantes
- comportamiento con pesos faltantes o inconsistentes
- determinismo del cálculo

#### 6. Resultado esperado del siguiente bloque

Al terminar `normalization.py` y `calculator.py` el optimizador ya tendrá resuelta la parte semántica de evaluación, y entonces sí será correcto pasar a:

- `pso/particle.py`
- `pso/velocity.py`
- `pso/swarm.py`
- `pso/optimizer.py`

#### Qué haremos exactamente en este bloque

El bloque de fitness debe encargarse de:

- recibir métricas crudas del evaluador
- orientar métricas de `maximize` para tratarlas como minimización interna
- normalizar métricas para que no dominen por escala
- aplicar pesos
- calcular `fitness_score`
- devolver trazabilidad suficiente para explicar el resultado

La salida esperada del cálculo debe incluir:

- `raw_metrics`
- `oriented_metrics`
- `normalized_metrics`
- `weighted_contributions`
- `fitness_score`

Esto es importante porque el optimizador no solo debe decidir, también debe poder explicar por qué una configuración fue mejor que otra.

### Entregables

- `apps/optimizer/swarmops_optimizer/pso/particle.py`
- `apps/optimizer/swarmops_optimizer/pso/swarm.py`
- `apps/optimizer/swarmops_optimizer/pso/optimizer.py`
- `apps/optimizer/swarmops_optimizer/pso/velocity.py`
- `apps/optimizer/swarmops_optimizer/encoding/variable.py`
- `apps/optimizer/swarmops_optimizer/encoding/decoder.py`
- `apps/optimizer/swarmops_optimizer/encoding/bounds.py`
- `apps/optimizer/swarmops_optimizer/fitness/calculator.py`
- `apps/optimizer/swarmops_optimizer/fitness/normalization.py`
- `apps/optimizer/swarmops_optimizer/constraints/validator.py`
- pruebas unitarias

### Criterios de aceptación

- soporta `float`, `int`, `bool` y `categorical`
- soporta seed reproducible
- actualiza `local_best` y `global_best`
- respeta límites
- corre pruebas con `Sphere` y `Rastrigin`
- serializa estado del swarm de forma usable por API y workers

### Riesgos

- mal manejo de variables categóricas
- fitness mal balanceado
- pérdida de reproducibilidad

---

## Fase 2. API Go + PostgreSQL + Redis

### Objetivo

Levantar el núcleo operativo del sistema para registrar experimentos, runs, evaluaciones y jobs.

### Qué vamos a hacer

- crear la API con Fiber
- definir configuración por entorno
- integrar PostgreSQL
- integrar Redis
- crear migraciones iniciales
- modelar entidades base
- implementar endpoints iniciales
- publicar jobs a cola

### Entregables

- estructura real de `apps/api/`
- conexión de base de datos
- conexión Redis
- migraciones SQL
- endpoints:
  - `POST /api/v1/experiments`
  - `GET /api/v1/experiments`
  - `GET /api/v1/experiments/{id}`
  - `POST /api/v1/experiments/{id}/runs`
  - `GET /api/v1/runs/{id}`
  - `GET /api/v1/runs/{id}/evaluations`
  - `GET /api/v1/runs/{id}/best`
  - `GET /health`

### Criterios de aceptación

- la API arranca localmente
- responde `GET /health`
- persiste experimentos y runs
- puede crear jobs en Redis

---

## Fase 3. Modo ETL MVP

### Objetivo

Construir primero el flujo funcional completo de menor complejidad operativa.

### Por qué ETL primero

Es más barato validar arquitectura y persistencia con un pipeline ETL que con el flujo deploy, porque ETL tiene menos ruido operativo que Docker Compose + healthchecks + benchmark + métricas de contenedor.

### Qué vamos a hacer

- crear el worker ETL
- implementar `orders_etl.py`
- pasar variables dinámicas al pipeline
- medir tiempo y memoria
- contar filas procesadas y fallidas
- calcular `rows_per_second`
- persistir evaluaciones
- guardar outputs y artefactos

### Entregables

- pipeline demo funcional
- worker ETL
- ejecución parametrizada
- outputs Parquet
- evaluaciones guardadas

### Criterios de aceptación

- `swarmops run experiments/etl-orders.yml` corre end-to-end
- guarda evaluaciones
- guarda artefactos

---

## Fase 4. Reportes y capa analítica

### Objetivo

Transformar resultados crudos en reportes comparables y útiles.

### Qué vamos a hacer

- definir plantilla Markdown
- generar resumen por run
- listar mejor configuración
- calcular top 10 configuraciones
- mostrar curva de fitness por iteración
- consolidar tabla de evaluaciones
- generar conclusión automática

### Entregables

- generador de reportes Markdown
- datasets derivados para análisis
- ruta estándar de reportes en `artifacts/reports/`

### Criterios de aceptación

- cada run genera un reporte legible
- el reporte permite comparar configuraciones y entender el resultado

---

## Fase 5. Modo deploy MVP

### Objetivo

Completar el segundo modo del sistema: optimización real de despliegues Docker.

### Qué vamos a hacer

- crear demo API de benchmark
- crear runner de Docker Compose
- generar `docker-compose.override.yml` temporal
- esperar healthcheck
- ejecutar benchmark con k6
- parsear métricas
- leer consumo básico de contenedores
- calcular fitness deploy
- persistir evaluaciones y artefactos

### Entregables

- target deploy demo
- script k6 funcional
- worker deploy
- parser de métricas
- evaluaciones persistidas

### Criterios de aceptación

- `swarmops run experiments/deploy-demo.yml` corre end-to-end
- produce métricas de benchmark
- genera reporte

### Riesgos

- ruido alto del entorno local
- limpieza incompleta de contenedores
- tiempos largos por evaluación

---

## Fase 6. Observabilidad

### Objetivo

Hacer visible el comportamiento del sistema y facilitar diagnóstico.

### Qué vamos a hacer

- logs estructurados
- métricas de API
- métricas de workers
- Prometheus
- Grafana
- cAdvisor
- Node Exporter

### Criterios de aceptación

- se puede diagnosticar un run fallido
- hay visibilidad básica de tiempos y consumo

---

## Fase 7. CLI de producto

### Objetivo

Dejar la operación local del sistema lista para uso cómodo.

### Qué vamos a hacer

- `swarmops run <yaml>`
- `swarmops experiments list`
- `swarmops runs list`
- `swarmops runs show <run_id>`
- `swarmops report <run_id>`

### Criterios de aceptación

- la operación principal puede hacerse desde CLI sin pegarle manualmente a la API

---

## Fase 8. Dashboard futuro

### Objetivo

Agregar visualización y exploración de resultados.

### Qué vamos a hacer

- lista de experimentos
- detalle de run
- tabla de evaluaciones
- curva de fitness
- mejores configuraciones
- comparativas históricas

---

## Fase 9. Motor C++ y extensiones futuras

### Objetivo

Abrir la evolución del sistema sin comprometer el MVP.

### Qué vamos a hacer

- `cpp-optimizer`
- integración con pagmo2
- comparación Python vs C++
- MOPSO
- soporte para otros algoritmos
- integración futura con Dagster y Kubernetes

---

## Dependencias entre fases

- Fase 1 depende de Fase 0
- Fase 2 depende de Fase 1
- Fase 3 depende de Fase 1 y Fase 2
- Fase 4 depende de Fase 3
- Fase 5 depende de Fase 1, Fase 2 y Fase 4
- Fase 6 depende de Fase 2, Fase 3 y Fase 5
- Fase 7 depende de Fase 2 como mínimo
- Fase 8 depende de Fase 2, Fase 4 y Fase 6
- Fase 9 depende de que el MVP ya esté estable

---

## Prioridad real

La prioridad efectiva del proyecto será:

1. PSO core correcto
2. persistencia correcta
3. flujo ETL end-to-end
4. reportes
5. flujo deploy end-to-end
6. observabilidad
7. experiencia de uso

---

## Próximo paso recomendado

Empezar ahora mismo la **Fase 1** con este orden interno:

1. definir contrato de variables mixtas
2. definir decoder y bounds
3. definir contrato de fitness
4. implementar partículas y swarm
5. implementar optimizer
6. escribir pruebas con funciones benchmark

---

## Definición de éxito del MVP

El MVP estará listo cuando:

- el stack local levante
- la API responda health
- el modo ETL corra end-to-end
- el modo deploy corra end-to-end
- cada run persista evaluaciones
- cada run genere reporte Markdown
- el PSO sea reproducible
- la documentación permita operar y extender el sistema
