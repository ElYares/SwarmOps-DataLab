SHELL := /bin/sh

COMPOSE_FILE := infra/compose/docker-compose.yml

.PHONY: setup up down logs ps api optimizer-test etl-demo deploy-demo migrate test lint

setup:
	mkdir -p artifacts/reports artifacts/logs artifacts/k6 artifacts/outputs datasets
	@echo "Workspace directories verified."

up:
	docker compose -f $(COMPOSE_FILE) up -d

down:
	docker compose -f $(COMPOSE_FILE) down

logs:
	docker compose -f $(COMPOSE_FILE) logs -f

ps:
	docker compose -f $(COMPOSE_FILE) ps

api:
	@echo "API Go aún no implementada. Esta fase solo deja el scaffold base."

optimizer-test:
	@echo "PSO core aún no implementado. Se construirá en la Fase 1."

etl-demo:
	@echo "ETL demo aún no implementado. Se construirá en la Fase 3."

deploy-demo:
	@echo "Deploy demo aún no implementado. Se construirá en la Fase 4."

migrate:
	@echo "Migraciones aún no implementadas. Llegan en la Fase 2."

test: lint
	@echo "Las pruebas del producto se agregarán a partir de la Fase 1."

lint:
	docker compose -f $(COMPOSE_FILE) config >/dev/null
	@echo "Compose base validado."
