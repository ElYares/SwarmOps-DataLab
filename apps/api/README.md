# API App

Aplicación Go responsable de exponer la API HTTP, validar configuración, persistir metadata y publicar jobs a Redis.

Estructura prevista:

- `cmd/server/`: punto de entrada
- `internal/config/`: carga de configuración
- `internal/database/`: conexión y repositorios base
- `internal/experiments/`: casos de uso y dominio de experimentos
- `internal/runs/`: casos de uso y dominio de runs
- `internal/jobs/`: contratos de job y dispatch a Redis
- `internal/docker/`: helpers del modo deploy
- `internal/etl/`: helpers del modo ETL
- `internal/metrics/`: normalización y consulta de métricas
- `internal/reports/`: ensamblado de reportes
- `internal/http/`: handlers, rutas y middleware
- `migrations/`: SQL de esquema inicial
