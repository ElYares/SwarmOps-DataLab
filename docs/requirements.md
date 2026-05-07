# Requirements

## Objetivo del sistema

Construir una plataforma local de experimentación que optimice despliegues Docker y pipelines ETL usando PSO, persistiendo resultados y generando reportes reproducibles.

## Alcance del MVP

El MVP debe cubrir dos modos:

- `deploy`: optimización de una API dockerizada con benchmark y métricas operativas
- `etl`: optimización de un pipeline ETL con métricas de ejecución y calidad

## Requerimientos funcionales

## RF-01 Crear experimento

El sistema debe permitir registrar experimentos desde YAML o API con:

- nombre
- modo
- variables y rangos
- objetivos
- pesos de fitness
- parámetros PSO
- benchmark o pipeline asociado

## RF-02 Ejecutar experimento

Debe permitir:

- `swarmops run experiments/deploy-demo.yml`
- `swarmops run experiments/etl-orders.yml`
- `POST /api/v1/experiments/{id}/runs`

## RF-03 Modo deploy

Debe permitir:

- leer `docker-compose.yml`
- generar override temporal
- aplicar configuración de recursos y variables
- levantar target
- esperar healthcheck
- correr k6
- extraer métricas
- calcular fitness
- guardar evaluación y artefactos

## RF-04 Modo ETL

Debe permitir:

- ejecutar pipeline ETL parametrizado
- pasar variables por argumentos o `env`
- medir duración
- medir memoria
- contar filas procesadas
- contar filas fallidas
- calcular `rows_per_second`
- calcular fitness
- guardar evaluación y artefactos

## RF-05 Variables mixtas

El PSO debe soportar:

- `float`
- `int`
- `bool`
- `categorical`

## RF-06 Fitness configurable

Debe:

- usar pesos definidos en YAML
- convertir internamente objetivos a maximizar
- normalizar métricas para evitar dominancia injusta

## RF-07 Persistencia

Debe guardar al menos:

- experiments
- experiment_runs
- particles
- evaluations
- artifacts
- etl_datasets
- deployment_targets

## RF-08 Reportes

Debe generar reportes Markdown con:

- configuración usada
- mejor configuración
- top configuraciones
- métricas principales
- curva de fitness
- tabla de evaluaciones
- conclusiones automáticas

## RF-09 Reproducibilidad

Cada run debe guardar:

- seed
- YAML original
- timestamp
- ambiente
- dataset usado
- script k6 usado
- versión del algoritmo
- hash de commit opcional

## Requerimientos no funcionales

## RNF-01 Modularidad

Debe ser posible reemplazar sin rediseño total:

- motor PSO
- runner Docker
- runner ETL
- backend de almacenamiento analítico
- función de fitness

## RNF-02 Extensibilidad

El diseño debe permitir agregar en el futuro:

- MOPSO
- algoritmos genéticos
- Bayesian Optimization
- pagmo2
- Kubernetes
- Dagster
- MLflow

## RNF-03 Observabilidad

El sistema debe generar:

- logs estructurados
- estados claros de job
- errores entendibles
- métricas operativas

## RNF-04 Seguridad local

Debe evitar:

- ejecutar scripts arbitrarios fuera del workspace permitido
- usar rutas absolutas peligrosas
- borrar volúmenes sin control
- exponer servicios innecesarios

## RNF-05 Performance inicial

Debe soportar:

- 10 a 50 partículas
- 10 a 100 iteraciones
- benchmarks de 30 segundos a 5 minutos
- datasets medianos
- histórico de múltiples runs

## RNF-06 Reproducibilidad comparativa

Mismo experimento y misma seed deben producir resultados comparables bajo condiciones locales equivalentes.

## Endpoints iniciales

- `POST /api/v1/experiments`
- `GET /api/v1/experiments`
- `GET /api/v1/experiments/{id}`
- `POST /api/v1/experiments/{id}/runs`
- `GET /api/v1/runs/{id}`
- `GET /api/v1/runs/{id}/evaluations`
- `GET /api/v1/runs/{id}/best`
- `GET /api/v1/runs/{id}/report`
- `GET /health`

## Criterios de aceptación del MVP

1. El stack base levanta con `make up`
2. La API responde `GET /health`
3. Existe `experiments/deploy-demo.yml`
4. Existe `experiments/etl-orders.yml`
5. El flujo `deploy` es ejecutable
6. El flujo `etl` es ejecutable
7. Cada run persiste evaluaciones
8. Cada run genera reporte Markdown
9. El PSO registra iteración, partícula, posición, velocidad y mejores
10. El modo deploy produce métricas operativas
11. El modo ETL produce métricas de tiempo, memoria, filas y tamaño
12. La documentación permite operar y extender el sistema

## Fuera de alcance inmediato

No forman parte del primer incremento ejecutable:

- Kubernetes
- Dagster
- motor C++
- dashboard completo
- multiobjetivo real
