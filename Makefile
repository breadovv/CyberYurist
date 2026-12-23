.PHONY: install run test lint fmt up down
install:
	cd backend && pip install -e ".[dev]"
run:
	cd backend && uvicorn app.main:app --reload --port 8000
test:
	cd backend && pytest
lint:
	cd backend && ruff check . && mypy app
fmt:
	cd backend && ruff format . && ruff check --fix .
up:
	docker compose -f deploy/docker-compose.yml --env-file .env up -d
down:
	docker compose -f deploy/docker-compose.yml down
