COMPOSE := docker compose --env-file .env -f infra/compose.yaml

.PHONY: env up down logs ps test lint memory

env: ## Create .env with random passwords
	@./scripts/make-env.sh

up: env ## Build and start everything, then wait until it is healthy
	$(COMPOSE) up -d --build --wait --wait-timeout 300

down: ## Stop everything and keep the data
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f --tail 100

ps:
	$(COMPOSE) ps

test:
	cd services/store-api && uv run pytest

lint:
	cd services/store-api && uv run ruff check . && uv run ruff format --check .

memory: ## Memory used by each container against its limit
	@docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}\t{{.MemPerc}}' $$($(COMPOSE) ps -q)
