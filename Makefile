# ============================================
# Governance OS - Makefile
# Enterprise CI/CD Local Development
# Version: 5.3.1
# ============================================

.PHONY: help install test lint format clean docker-up docker-down migrate setup backup sync

# Default target
help:
	@echo "Governance OS - Available Commands"
	@echo "=================================="
	@echo "  make install          - Install Python dependencies"
	@echo "  make install-dev      - Install dev dependencies"
	@echo "  make test             - Run all tests"
	@echo "  make test-unit        - Run unit tests only"
	@echo "  make test-integration - Run integration tests"
	@echo "  make test-chaos       - Run chaos engineering tests"
	@echo "  make lint             - Run linters (ruff, black)"
	@echo "  make format           - Format code (black, ruff --fix)"
	@echo "  make security         - Run security scans"
	@echo "  make docker-up        - Start Docker infrastructure"
	@echo "  make docker-down      - Stop Docker infrastructure"
	@echo "  make migrate          - Run database migrations"
	@echo "  make migrate-check    - Check migration status"
	@echo "  make clean            - Clean up generated files"
	@echo "  make ci               - Run full CI pipeline locally"
	@echo "  make setup            - Setup enterprise environment"
	@echo "  make backup           - Create system backup"
	@echo "  make sync-design      - Sync design tokens with Golf system"
	@echo "  make sync-reviews     - Sync human reviews with Golf system"
	@echo "  make dashboard        - Open Grafana dashboard"
	@echo "  make metrics          - View real-time metrics"


# ============================================
# Installation
# ============================================

install:
	pip install -r tests/integration/requirements.txt

install-dev: install
	pip install black ruff bandit safety pytest pytest-cov pytest-asyncio

# ============================================
# Testing
# ============================================

test: test-unit test-integration

test-unit:
	@echo "🧪 Running unit tests..."
	pytest tests/governance_os_test_strategy.py -v --cov=governance-kernel --cov-report=term-missing

test-integration:
	@echo "🔗 Running integration tests..."
	bash tests/integration/run_tests.sh

test-lifecycle:
	@echo "🔄 Running lifecycle tests..."
	pytest tests/integration/test_full_lifecycle.py -v --timeout=600

test-chaos:
	@echo "💥 Running chaos engineering tests..."
	pytest tests/integration/test_chaos_scenarios.py -v --timeout=900

test-quick:
	@echo "⚡ Running quick tests..."
	pytest tests/integration/ -m "not chaos" --timeout=300 -v

# ============================================
# Code Quality
# ============================================

lint:
	@echo "🔍 Running linters..."
	ruff check governance-kernel/ tests/
	black --check governance-kernel/ tests/

format:
	@echo "✨ Formatting code..."
	black governance-kernel/ tests/
	ruff check --fix governance-kernel/ tests/

security:
	@echo "🔒 Running security scans..."
	bandit -r governance-kernel/ -f json -o bandit-report.json || true
	bandit -r governance-kernel/ -ll
	safety check

# ============================================
# Docker Operations
# ============================================

docker-up:
	@echo "🐳 Starting Docker infrastructure..."
	docker-compose -f infrastructure/docker-compose.yml up -d
	@echo "⏳ Waiting for services..."
	@sleep 30
	@echo "✅ Infrastructure started"
	@docker-compose -f infrastructure/docker-compose.yml ps

docker-down:
	@echo "🛑 Stopping Docker infrastructure..."
	docker-compose -f infrastructure/docker-compose.yml down -v
	@echo "✅ Infrastructure stopped"

docker-logs:
	docker-compose -f infrastructure/docker-compose.yml logs -f

docker-build:
	docker-compose -f infrastructure/docker-compose.yml build

docker-clean:
	docker-compose -f infrastructure/docker-compose.yml down -v --rmi all --remove-orphans

# ============================================
# Database Operations
# ============================================

migrate:
	@echo "🗄️ Running database migrations..."
	alembic upgrade head

migrate-check:
	@echo "🔍 Checking migration status..."
	alembic current
	alembic history --verbose

migrate-create:
	@read -p "Migration message: " msg; \
	alembic revision --autogenerate -m "$$msg"

# ============================================
# OPA Operations
# ============================================

opa-test:
	@echo "🛡️ Testing OPA policies..."
	docker run --rm -v $(PWD)/infrastructure/opa/policies:/policies \
		openpolicyagent/opa:0.58.0 test /policies -v

opa-check:
	@echo "🔍 Checking OPA policy syntax..."
	docker run --rm -v $(PWD)/infrastructure/opa/policies:/policies \
		openpolicyagent/opa:0.58.0 check /policies

opa-eval:
	@echo "📊 Evaluating OPA policies..."
	docker run --rm -v $(PWD)/infrastructure/opa/policies:/policies \
		openpolicyagent/opa:0.58.0 eval --data /policies data.governance.allow

# ============================================
# CI Pipeline (Local)
# ============================================

ci: lint security test
	@echo "✅ Local CI pipeline complete"

# ============================================
# Development Server
# ============================================

dev:
	@echo "🚀 Starting development server..."
	cd governance-kernel && uvicorn api.governance_os_api:app --reload --host 0.0.0.0 --port 8000

# ============================================
# Enterprise Setup & Configuration
# ============================================

setup:
	@echo "🏗️ Setting up enterprise environment..."
	@chmod +x scripts/setup.sh
	@./scripts/setup.sh

# ============================================
# Backup & Recovery
# ============================================

backup:
	@echo "💾 Creating system backup..."
	@chmod +x scripts/backup.sh
	@./scripts/backup.sh

# ============================================
# Golf System Synchronization
# ============================================

sync-design:
	@echo "🎨 Synchronizing design tokens..."
	@docker-compose -f infrastructure/docker-compose.yml exec governance-kernel python -c "from integrations.golf_management import GolfSyncService; import asyncio; asyncio.run(GolfSyncService().sync_design_tokens())"

sync-reviews:
	@echo "👥 Synchronizing human reviews..."
	@docker-compose -f infrastructure/docker-compose.yml exec governance-kernel python -c "from integrations.golf_management import GolfSyncService; import asyncio; asyncio.run(GolfSyncService().sync_human_reviews())"

# ============================================
# Monitoring & Observability
# ============================================

dashboard:
	@echo "📊 Opening Grafana dashboard..."
	@open http://localhost:3000 || xdg-open http://localhost:3000 || echo "Please open http://localhost:3000 manually"

metrics:
	@echo "📈 Fetching real-time metrics..."
	@curl -s http://localhost:8080/metrics | head -50

# ============================================
# Security & Compliance
# ============================================

audit:
	@echo "🔒 Running compliance audit..."
	@docker-compose -f infrastructure/docker-compose.yml exec governance-kernel python -c "from governance_kernel.core import AuditLogger; import asyncio; asyncio.run(AuditLogger().run_compliance_audit())"

rotate-secrets:
	@echo "🔐 Rotating security secrets..."
	@./scripts/rotate-secrets.sh

# ============================================
# Cleanup
# ============================================

clean:
	@echo "🧹 Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name "*.pyd" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -f bandit-report.json safety-report.json
	@echo "✅ Cleanup complete"


# ============================================
# Release
# ============================================

release:
	@read -p "Version (e.g., 9.0.1): " version; \
	read -p "Release notes: " notes; \
	git tag -a v$$version -m "$$notes"; \
	git push origin v$$version; \
	echo "🚀 Released v$$version"

# ============================================
# Help for specific commands
# ============================================

help-test:
	@echo "Test Commands:"
	@echo "  make test-unit        - Fast unit tests (no Docker)"
	@echo "  make test-integration - Full integration tests (requires Docker)"
	@echo "  make test-lifecycle   - E2E lifecycle tests only"
	@echo "  make test-chaos       - Chaos engineering tests"
	@echo "  make test-quick       - Quick tests (no chaos)"

help-docker:
	@echo "Docker Commands:"
	@echo "  make docker-up        - Start all services"
	@echo "  make docker-down      - Stop all services"
	@echo "  make docker-logs      - View logs"
	@echo "  make docker-build     - Rebuild images"
	@echo "  make docker-clean     - Clean everything"

help-enterprise:
	@echo "Enterprise Commands:"
	@echo "  make setup            - Setup enterprise environment"
	@echo "  make backup           - Create encrypted system backup"
	@echo "  make sync-design      - Sync design tokens with Golf system"
	@echo "  make sync-reviews     - Sync human reviews with Golf system"
	@echo "  make audit            - Run compliance audit"
	@echo "  make rotate-secrets   - Rotate security secrets"
	@echo "  make dashboard        - Open Grafana dashboard"
	@echo "  make metrics          - View real-time metrics"
