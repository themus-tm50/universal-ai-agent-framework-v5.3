# Integration Tests - Governance OS v9.0

## Overview

Comprehensive end-to-end and chaos engineering tests to validate the Self-Enforcing Governance OS under real-world conditions.

## Test Categories

### 1. Full Lifecycle Tests (`test_full_lifecycle.py`)

Tests the complete governance entity lifecycle:

| Test | Description | Duration |
|------|-------------|----------|
| `test_control_full_lifecycle` | Control → Approve → Activate → Violation → Remediation → Audit → Telemetry | ~30s |
| `test_risk_approval_workflow` | Risk creation with executive approval gates | ~15s |
| `test_ai_model_deployment_gates` | AI model with bias testing and approval workflow | ~20s |

**What it validates:**
- State machine transitions
- OPA policy enforcement
- Auto-remediation triggers
- Audit trail completeness
- Telemetry updates (Redis + WebSocket)
- Kafka event propagation

### 2. Chaos Engineering Tests (`test_chaos_scenarios.py`)

Tests system resilience under failure conditions:

| Test | Failure Scenario | Expected Behavior |
|------|------------------|-------------------|
| `test_kafka_broker_failure` | Kill 1 Kafka broker | Degraded but operational |
| `test_opa_restart` | Restart OPA | Fail-closed, then recover |
| `test_vault_secret_rotation` | Rotate DB credentials mid-request | Graceful handling |
| `test_database_replica_lag` | Read-after-write with lag | Eventual consistency |
| `test_tenant_isolation_attack` | Cross-tenant access attempts | Blocked at all layers |
| `test_policy_bypass_attempts` | Skip states, replay requests | Blocked by OPA |

## Prerequisites

```bash
# 1. Start infrastructure
docker-compose -f infrastructure/docker-compose.yml up -d

# 2. Install Python dependencies
pip install -r tests/integration/requirements.txt

# 3. Verify services are healthy
curl http://localhost:8000/health
```

## Running Tests

### Quick Start
```bash
# Run all tests
cd universal-ai-agent-framework-v5.3
bash tests/integration/run_tests.sh

# Or on Windows
python -m pytest tests/integration/ -v
```

### Test Categories

```bash
# Full lifecycle tests only
bash tests/integration/run_tests.sh lifecycle

# Chaos tests only (requires running infrastructure)
bash tests/integration/run_tests.sh chaos

# Quick tests (exclude slow/chaos)
bash tests/integration/run_tests.sh quick
```

### Manual Execution

```bash
# Full lifecycle tests
pytest tests/integration/test_full_lifecycle.py -v

# Chaos tests
pytest tests/integration/test_chaos_scenarios.py -v

# Specific test
pytest tests/integration/test_full_lifecycle.py::TestFullLifecycle::test_control_full_lifecycle -v
```

## Test Reports

Reports are generated in `tests/reports/`:
- `integration_report.html` - HTML report with details
- `integration_report.json` - JSON report for CI/CD

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `API_BASE_URL` | http://localhost:8000 | Governance API endpoint |
| `KAFKA_BOOTSTRAP` | localhost:9092 | Kafka bootstrap servers |
| `POSTGRES_DSN` | postgresql://... | PostgreSQL connection string |
| `REDIS_URL` | redis://localhost:6379 | Redis connection URL |
| `OPA_URL` | http://localhost:8181/... | OPA decision endpoint |
| `TEST_TIMEOUT` | 60 | Test timeout in seconds |
| `CHAOS_TESTS_ENABLED` | true | Enable chaos tests |

## Expected Results

### Success Criteria

**Full Lifecycle Tests:**
- ✅ Control created in Draft state
- ✅ Approved and Activated successfully
- ✅ Violation detected and state changed to Violated
- ✅ Auto-remediation triggered
- ✅ Audit trail contains all events
- ✅ Telemetry updated in real-time
- ✅ Kafka events emitted

**Chaos Tests:**
- ✅ Kafka broker failure: System degrades gracefully
- ✅ OPA restart: API fails closed, recovers when OPA returns
- ✅ Vault rotation: <20% request failure rate
- ✅ Replica lag: Read-after-write consistent within 5s
- ✅ Tenant isolation: Zero cross-tenant data leakage
- ✅ Policy bypass: All attempts blocked

## Troubleshooting

### Tests Failing to Connect

```bash
# Check if services are running
docker ps | grep governance-os

# Check API health
curl http://localhost:8000/health

# View logs
docker logs governance-os-governance-api-1
```

### Kafka Tests Failing

```bash
# Check Kafka
docker logs governance-os-kafka-1

# List topics
docker exec governance-os-kafka-1 kafka-topics.sh --list --bootstrap-server localhost:9092
```

### Database Connection Issues

```bash
# Test PostgreSQL connection
psql postgresql://governance_user:governance_pass@localhost:5432/governance_os -c "SELECT 1"
```

## CI/CD Integration

```yaml
# Example GitHub Actions workflow
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Start Infrastructure
        run: docker-compose -f infrastructure/docker-compose.yml up -d
      
      - name: Wait for Services
        run: sleep 30
      
      - name: Run Tests
        run: |
          pip install -r tests/integration/requirements.txt
          pytest tests/integration/ -v --timeout=60
      
      - name: Upload Reports
        uses: actions/upload-artifact@v3
        with:
          name: test-reports
          path: tests/reports/
```

## Test Coverage

| Component | Coverage |
|-----------|----------|
| Governance API | All endpoints |
| State Machine | All transitions |
| OPA Policies | All deny rules |
| Database | CRUD + RLS |
| Kafka | Event production/consumption |
| Redis | Cache operations |
| WebSocket | Real-time updates |

## Next Steps

After integration tests pass:

1. **Performance Baseline** - Record latency metrics
2. **Load Testing** - k6/Artillery for 1000+ concurrent users
3. **Security Audit** - Penetration testing
4. **v9.1 Development** - ML-based risk prediction

---

**Status:** Ready for Execution  
**Version:** 9.0.0  
**Last Updated:** 2026-02-14
