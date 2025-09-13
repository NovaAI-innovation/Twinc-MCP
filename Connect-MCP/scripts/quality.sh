#!/bin/bash
set -e

echo "Code Quality Check for Connect-MCP"

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate || source venv/Scripts/activate
fi

echo "Running code formatting..."

# Format code with black
echo "• Formatting with black..."
black app/ middleware/ tests/ --line-length 88 --quiet

# Sort imports with isort
echo "• Sorting imports with isort..."
isort app/ middleware/ tests/ --quiet

echo "Running code analysis..."

# Type checking with mypy
echo "• Type checking with mypy..."
mypy app/ middleware/ --ignore-missing-imports --no-error-summary

# Linting with flake8
echo "• Linting with flake8..."
flake8 app/ middleware/ tests/ --max-line-length=88 --extend-ignore=E203,W503

# Security check with bandit (if available)
if command -v bandit >/dev/null 2>&1; then
    echo "• Security scan with bandit..."
    bandit -r app/ middleware/ -f json -o logs/bandit-report.json -q
else
    echo "⚠️  bandit not installed, skipping security scan"
fi

echo "✅ Code quality checks passed!"
