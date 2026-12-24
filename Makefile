.PHONY: help install install-dev install-ai migrate run test test-assistant lint format docker-up docker-down build-css watch-css ingest-kb mcp-ticket-server

help:
	@echo "Available commands:"
	@echo "  make install      Install production dependencies"
	@echo "  make install-dev  Install development dependencies"
	@echo "  make install-ai   Install C2 AI/RAG dependencies"
	@echo "  make migrate      Run database migrations"
	@echo "  make run          Start development server"
	@echo "  make test         Run pytest"
	@echo "  make lint         Run ruff linter"
	@echo "  make format       Run black, isort, and ruff format"
	@echo "  make build-css    Build Tailwind CSS"
	@echo "  make watch-css    Watch and rebuild Tailwind CSS"
	@echo "  make docker-up    Start Docker services"
	@echo "  make docker-down  Stop Docker services"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

install-ai:
	pip install -r requirements-ai.txt

ingest-kb:
	python manage.py ingest_knowledge_base --reset

assistant-install:
	cd frontend && npm install

assistant-dev:
	cd frontend && npm run dev

mcp-ticket-server:
	@test -n "$$ASSISTANT_USER_JWT" || (echo "Set ASSISTANT_USER_JWT to a valid access token" && exit 1)
	python -m mcp_ticket_server

mcp-smoke-test:
	@test -n "$$ASSISTANT_USER_JWT" || (echo "Set ASSISTANT_USER_JWT to a valid access token" && exit 1)
	python scripts/mcp_smoke_test.py

migrate:
	python manage.py migrate

run:
	python manage.py runserver

test:
	pytest

test-assistant:
	pytest -m "assistant and not slow"

lint:
	ruff check src mcp_ticket_server conftest.py manage.py

format:
	black src conftest.py manage.py
	isort src conftest.py manage.py
	ruff format src conftest.py manage.py

build-css:
	npm run build:css

watch-css:
	npm run watch:css

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

seed:
	python manage.py seed_users
