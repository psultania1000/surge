.PHONY: run test lint

run: ## Start the store API on http://localhost:8080
	cd services/store-api && uv run uvicorn store_api.main:app --port 8080 --reload

test:
	cd services/store-api && uv run pytest

lint:
	cd services/store-api && uv run ruff check . && uv run ruff format --check .
