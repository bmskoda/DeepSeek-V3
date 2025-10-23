# Enterprise Forensic System - Makefile

.PHONY: help install test lint format clean docker-build docker-up docker-down

help:
	@echo "Enterprise Forensic System - Make Commands"
	@echo ""
	@echo "Available commands:"
	@echo "  make install       - Install dependencies"
	@echo "  make test          - Run tests"
	@echo "  make lint          - Run linters"
	@echo "  make format        - Format code"
	@echo "  make clean         - Clean build artifacts"
	@echo "  make docker-build  - Build Docker images"
	@echo "  make docker-up     - Start Docker containers"
	@echo "  make docker-down   - Stop Docker containers"
	@echo "  make run           - Run the system locally"
	@echo ""

install:
	pip install -r requirements.txt
	pip install -e .

test:
	pytest tests/ -v --cov=forensic_system --cov-report=html --cov-report=term

lint:
	flake8 src/ tests/
	mypy src/

format:
	black src/ tests/
	isort src/ tests/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f forensic-system

run:
	python -m forensic_system.main

# Development helpers
dev-setup:
	cp .env.example .env
	@echo "Please edit .env with your API keys"

init-db:
	docker-compose up -d postgres
	@echo "Waiting for PostgreSQL to be ready..."
	sleep 5
	docker-compose exec postgres psql -U forensic -d forensic_system -c "SELECT 1"
