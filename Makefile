.PHONY: up down logs scan test lint build help

help:
	@echo ""
	@echo "  Cloud Posture Scanner — Commands"
	@echo "  ================================"
	@echo "  make up      Start all containers (LocalStack + backend + frontend)"
	@echo "  make down    Stop all containers"
	@echo "  make logs    Tail all container logs"
	@echo "  make scan    Trigger a manual posture scan"
	@echo "  make test    Run backend unit tests"
	@echo "  make lint    Run ruff linter on backend"
	@echo ""

up:
	docker compose up --build

down:
	docker compose down -v

logs:
	docker-compose logs -f

scan:
	curl -s -X POST http://localhost:8000/api/v1/scan | python -m json.tool

test:
	cd backend && python -m pytest tests/ -v

lint:
	cd backend && ruff check app/

build:
	docker-compose build
