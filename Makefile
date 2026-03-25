.PHONY: install up down health test lint fmt

install:
	cd backend && poetry install
	cd frontend && npm install

up:
	docker-compose up -d
	@echo "Waiting for services..."
	@timeout /t 5
	@make health

down:
	docker-compose down

health:
	@curl -sf http://localhost:6333/healthz && echo "Qdrant: OK" || echo "Qdrant: NOT READY"
	@curl -sf http://localhost:5000 && echo "MLflow: OK" || echo "MLflow: NOT READY"

test:
	cd backend && poetry run pytest tests/ -v --cov=app --cov-report=term-missing

lint:
	cd backend && poetry run ruff check app/ tests/
	cd backend && poetry run mypy app/

fmt:
	cd backend && poetry run black app/ tests/
	cd backend && poetry run ruff check --fix app/
