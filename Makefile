.PHONY: help install test lint format build deploy

help:
	@echo "Available commands:"
	@echo "  install     Install dependencies"
	@echo "  test        Run tests"
	@echo "  lint        Run linting"
	@echo "  format      Format code"
	@echo "  build       Build the project"
	@echo "  deploy      Deploy to production"

install:
	@echo "Installing backend dependencies..."
	cd backend && poetry install
	@echo "Installing frontend dependencies..."
	cd frontend && npm install
	@echo "Installing ML dependencies..."
	cd ml && pip install -r requirements-ml.txt

test:
	@echo "Running backend tests..."
	cd backend && poetry run pytest
	@echo "Running frontend tests..."
	cd frontend && npm test
	@echo "Running ML tests..."
	cd ml && python -m pytest

lint:
	@echo "Linting backend..."
	cd backend && poetry run flake8 .
	cd backend && poetry run black --check .
	@echo "Linting frontend..."
	cd frontend && npm run lint

format:
	@echo "Formatting backend..."
	cd backend && poetry run black .
	cd backend && poetry run isort .
	@echo "Formatting frontend..."
	cd frontend && npm run format

build:
	@echo "Building frontend..."
	cd frontend && npm run build
	@echo "Building Docker images..."
	docker-compose build

deploy:
	@echo "Deploying to production..."
	./scripts/deploy_k8s.sh

init-db:
	@echo "Initializing database..."
	./scripts/init_db.sh

seed-data:
	@echo "Seeding database with sample data..."
	./scripts/seed_data.py

dev:
	@echo "Starting development environment..."
	docker-compose up -d

dev-stop:
	@echo "Stopping development environment..."
	docker-compose down

clean:
	@echo "Cleaning up..."
	docker-compose down -v
	rm -rf node_modules
	rm -rf backend/.venv
	rm -rf frontend/node_modules
	rm -rf frontend/dist