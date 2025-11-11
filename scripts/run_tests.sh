#!/bin/bash

set -e

echo "Running tests..."

# Backend tests
echo "Running backend tests..."
cd backend
poetry run pytest -v --cov=app --cov-report=html

# Frontend tests
echo "Running frontend tests..."
cd ../frontend
npm test -- --coverage --watchAll=false

# ML tests
echo "Running ML tests..."
cd ../ml
python -m pytest tests/ -v

echo "All tests completed!"