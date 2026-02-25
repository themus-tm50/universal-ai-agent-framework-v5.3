#!/bin/bash
# ============================================
# Integration Test Runner
# Governance OS v9.0
# ============================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Governance OS v9.0 Integration Tests${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if infrastructure is running
echo -e "${YELLOW}Checking infrastructure...${NC}"

services=("governance-api" "postgres" "redis" "kafka" "opa" "vault")
missing_services=()

for service in "${services[@]}"; do
    if ! docker ps | grep -q "governance-os-${service}"; then
        missing_services+=("$service")
    fi
done

if [ ${#missing_services[@]} -ne 0 ]; then
    echo -e "${RED}ERROR: Required services not running:${NC}"
    printf '  - %s\n' "${missing_services[@]}"
    echo ""
    echo -e "${YELLOW}Start infrastructure with:${NC}"
    echo "  docker-compose -f infrastructure/docker-compose.yml up -d"
    exit 1
fi

echo -e "${GREEN}✓ All required services are running${NC}"
echo ""

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

echo -e "${YELLOW}Installing dependencies...${NC}"
source venv/bin/activate
pip install -q -r tests/integration/requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Run tests based on arguments
TEST_ARGS=""

case "${1:-all}" in
    lifecycle)
        echo -e "${BLUE}Running Full Lifecycle Tests...${NC}"
        TEST_ARGS="-m lifecycle"
        ;;
    chaos)
        echo -e "${BLUE}Running Chaos Engineering Tests...${NC}"
        TEST_ARGS="-m chaos"
        ;;
    quick)
        echo -e "${BLUE}Running Quick Tests (excluding slow)...${NC}"
        TEST_ARGS="-m 'not slow'"
        ;;
    all|*)
        echo -e "${BLUE}Running All Integration Tests...${NC}"
        TEST_ARGS=""
        ;;
esac

echo ""
echo -e "${YELLOW}Test Configuration:${NC}"
echo "  API Base URL: http://localhost:8000"
echo "  Kafka: localhost:9092"
echo "  PostgreSQL: localhost:5432"
echo "  Timeout: 60s per test"
echo ""

# Run tests with reporting
echo -e "${BLUE}Starting test execution...${NC}"
echo "----------------------------------------"

pytest tests/integration/ \
    -v \
    --tb=short \
    --timeout=60 \
    --html=tests/reports/integration_report.html \
    --json-report \
    --json-report-file=tests/reports/integration_report.json \
    $TEST_ARGS

TEST_EXIT_CODE=$?

echo ""
echo "----------------------------------------"

# Summary
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  ALL TESTS PASSED ✓${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Reports generated:"
    echo "  - tests/reports/integration_report.html"
    echo "  - tests/reports/integration_report.json"
else
    echo -e "${RED}========================================${NC}"
    echo -e "${RED}  SOME TESTS FAILED ✗${NC}"
    echo -e "${RED}========================================${NC}"
    echo ""
    echo "Check reports for details:"
    echo "  - tests/reports/integration_report.html"
fi

exit $TEST_EXIT_CODE
