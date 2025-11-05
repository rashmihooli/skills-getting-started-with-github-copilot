#!/bin/bash

# Test runner script for High School Management System API

echo "🧪 Running High School Management System API Tests"
echo "=================================================="

# Change to project directory
cd "$(dirname "$0")"

# Run tests with coverage
echo "Running tests with coverage..."
python -m pytest tests/ --cov=src --cov-report=term-missing --cov-report=html -v

# Check if tests passed
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ All tests passed!"
    echo "📊 Coverage report generated in htmlcov/index.html"
else
    echo ""
    echo "❌ Some tests failed!"
    exit 1
fi