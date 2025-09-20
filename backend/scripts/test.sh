#!/bin/bash

# Test Script for Video Processing API
set -e

echo "🧪 Running Video Processing API Tests..."

# Install test dependencies
echo "📦 Installing test dependencies..."
pip install pytest pytest-cov pytest-asyncio httpx

# Set test environment variables
export DATABASE_URL="sqlite:///./test.db"
export REDIS_URL="redis://localhost:6379/1"

# Run tests
echo "🔬 Running unit tests..."
pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing

# Run integration tests
echo "🔗 Running integration tests..."
pytest tests/test_api.py -v -m integration

# Generate coverage report
echo "📊 Generating coverage report..."
coverage html

echo "✅ All tests completed!"
echo "📈 Coverage report available at: htmlcov/index.html"
