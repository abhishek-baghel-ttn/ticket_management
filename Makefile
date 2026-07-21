.PHONY: help install install-dev migrate run test lint format docker-up docker-down build-css watch-css

help:
	@echo "Available commands:"
	@echo "  make install      Install production dependencies"
	@echo "  make install-dev  Install development dependencies"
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

migrate:
	python manage.py migrate

run:
	python manage.py runserver

test:
	pytest

lint:
	ruff check src conftest.py manage.py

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
