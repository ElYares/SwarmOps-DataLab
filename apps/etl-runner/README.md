# ETL Runner App

Responsable de ejecutar pipelines ETL parametrizados y devolver métricas estructuradas al worker.

Áreas previstas:

- `pipelines/`: entrypoints de pipelines
- `readers/`: carga de datasets
- `transforms/`: transformaciones reutilizables
- `writers/`: escritura a Parquet o DuckDB
- `metrics/`: medición y serialización de resultados
