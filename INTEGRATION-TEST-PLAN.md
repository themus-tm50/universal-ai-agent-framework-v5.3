# Integration Test Execution Plan
## Governance OS v9.0 - E2E Validation

---

## Executive Summary

**Status:** Test Suite Ready for Execution 🧪  
**Test Coverage:** 15 Integration Tests (9 Lifecycle + 6 Chaos)  
**Estimated Duration:** 15-20 minutes  
**Prerequisites:** Docker infrastructure running

---

## Test Inventory

### Phase 1: Full Lifecycle Tests (9 tests)

| # | Test Name | What It Proves | Success Criteria |
|---|-----------|----------------|------------------|
| 1 | `test_control_full_lifecycle` | End-to-end control flow | All 7 lifecycle stages complete |
| 2 | `test_risk_approval_workflow` | Executive approval gates | CRO approval required for Critical |
| 3 | `test_ai_model_deployment_gates` | AI governance enforcement | Bias test + 2 approvals required |
| 4 | `test_audit_trail_completeness` | Immutable audit logging | All events captured with signatures |
| 5 | `test_telemetry_realtime_updates` | WebSocket + Redis cache | <2s latency from event to dashboard |
| 6 | `test_kafka_event_propagation` | Event-driven architecture | Events published to all topics |
| 7 | `test_state_machine_enforcement` | Invalid transitions blocked | OPA denies invalid state changes |
| 8 | `test_auto_remediation_triggers` | Self-healing capabilities | Violation → Remediation workflow |
| 9 | `test_cross_entity_relationships` | Control-Risk-Model-KPI links | Relationships maintained correctly |

### Phase 2: Chaos Engineering Tests (6 tests)

| # | Test Name | Failure Injected | Expected Resilience |
|---|-----------|------------------|---------------------|
| 1 | `test_kafka_broker_failure` | Kill 1 of 3 Kafka brokers | Degraded but operational (2/3 brokers) |
| 2 | `test_opa_restart` | Restart OPA container | API fails closed (503), recovers in <10s |
| 3 | `test_vault_secret_rotation` | Rotate DB credentials mid-test | <20% request failure, auto-reconnect |
| 4 | `test_database_replica_lag` | Force read replica lag | Read-after-write consistent in <5s |
| 5 | `test_tenant_isolation_attack` | Cross-tenant query attempts | 100% blocked at API + DB layers |
| 6 | `test_policy_bypass_attempts` | Skip states, replay requests | All attempts blocked by OPA |

---

## Execution Steps

### Step 1: Pre-Flight Checklist

```bash
# Verify infrastructure is running
docker ps | grep governance-os

# Expected output:
# governance-os-governance-api-1
# governance-os-postgres-1
# governance-os-redis-1
# governance-os-kafka-1 (x3)
# governance-os-opa-1
# governance-os-vault-1
# governance-os-prometheus-1
# governance-os-grafana-1
# governance-os-loki-1
# governance-os-tempo-1
# governance-os-fluentd-1

# Check API health
curl http://localhost:8000/health
# Expected: {"status": "healthy", "version": "9.0.0"}
```

### Step 2: Install Dependencies

```bash
cd universal-ai-agent-framework-v5.3
pip install -r tests/integration/requirements.txt
```

### Step 3: Run Tests

```bash
# Option A: Run all tests
bash tests/integration/run_tests.sh

# Option B: Run only lifecycle tests
bash tests/integration/run_tests.sh lifecycle

# Option C: Run only chaos tests
bash tests/integration/run_tests.sh chaos

# Option D: Manual pytest
pytest tests/integration/ -v --tb=short --timeout=60
```

---

## Success Criteria

### Minimum Viable Product (MVP)

✅ **All 9 lifecycle tests pass**  
✅ **At least 4/6 chaos tests pass**  
✅ **No critical security failures**  
✅ **System recovers from all failure scenarios**

### Production Ready

✅ **All 15 tests pass**  
✅ **Test execution time < 20 minutes**  
✅ **Zero data loss in chaos scenarios**  
✅ **100% tenant isolation enforcement**  
✅ **Audit trail 100% complete**

---

## Failure Response Guide

### If Tests Fail

| Failure Type | Response | Owner |
|--------------|----------|-------|
| Infrastructure not starting | Check Docker logs, port conflicts | DevOps |
| API connection refused | Verify service health, network | Backend |
| OPA policy rejection | Review policy logs, fix rules | Security |
| Database connection timeout | Check pool size, query performance | DBA |
| Kafka message loss | Verify replication, retention | Platform |
| Tenant isolation breach | **STOP - Critical security issue** | Security + CTO |

### Debug Commands

```bash
# View service logs
docker logs governance-os-governance-api-1 -f
docker logs governance-os-opa-1 -f
docker logs governance-os-kafka-1 -f

# Check OPA policies
curl http://localhost:8181/v1/policies

# Test database directly
psql postgresql://governance_user:governance_pass@localhost:5432/governance_os

# Check Kafka topics
docker exec governance-os-kafka-1 kafka-topics.sh --list --bootstrap-server localhost:9092
```

---

## Test Reports

After execution, reports available in:

```
tests/reports/
├── integration_report.html      # Human-readable HTML report
├── integration_report.json        # Machine-readable JSON
└── assets/
    ├── style.css
    └── screenshots/               # If UI tests added
```

### CI/CD Integration

```yaml
# GitHub Actions example
- name: Run Integration Tests
  run: |
    docker-compose up -d
    sleep 30
    pip install -r tests/integration/requirements.txt
    pytest tests/integration/ --json-report --json-report-file=report.json
  
- name: Check Test Results
  run: |
    PASSED=$(jq '.summary.passed' tests/reports/integration_report.json)
    FAILED=$(jq '.summary.failed' tests/reports/integration_report.json)
    if [ "$FAILED" -gt 0 ]; then
      echo "❌ $FAILED tests failed"
      exit 1
    fi
    echo "✅ All $PASSED tests passed"
```

---

## Sign-Off

| Role | Name | Sign-Off Criteria | Status |
|------|------|-------------------|--------|
| **CTO** | สุรศักดิ์ ศรีสะอาด | All chaos tests pass, zero security issues | ⬜ |
| **Security Lead** | TBD | Tenant isolation 100%, OPA enforcement verified | ⬜ |
| **Platform Lead** | TBD | Infrastructure resilient, recovery < 60s | ⬜ |
| **QA Lead** | TBD | All lifecycle tests pass, coverage > 90% | ⬜ |

---

## Next Steps After Test Pass

1. **Performance Baseline** - Record p50/p95/p99 latencies
2. **Load Testing** - 1000+ concurrent users with k6
3. **Security Audit** - Penetration testing by external firm
4. **Documentation Review** - Update runbooks with failure scenarios
5. **v9.1 Planning** - ML-based risk prediction features

---

## Appendix: Test Implementation Details

### Full Lifecycle Test Flow

```
1. Create Control (Draft)
   ├── POST /api/v1/controls
   ├── Verify: 201 Created
   └── Verify: status = "Draft"

2. Approve Control
   ├── POST /api/v1/controls/{id}/transition
   ├── OPA Check: Valid transition?
   └── Verify: status = "Approved"

3. Activate Control
   ├── POST /api/v1/controls/{id}/transition
   ├── OPA Check: Owner assigned?
   └── Verify: status = "Active"

4. Trigger Violation
   ├── POST /api/v1/controls/{id}/violation
   ├── Auto-remediation triggered
   └── Verify: status = "Violated"

5. Verify Audit Trail
   ├── Query: SELECT * FROM audit_trail
   └── Verify: 4+ events logged

6. Verify Telemetry
   ├── Check Redis: telemetry:control:{id}
   ├── Check WebSocket broadcast
   └── Verify: Real-time update < 2s

7. Verify Kafka Events
   ├── Consume: governance.events
   ├── Consume: governance.audit
   └── Verify: Events published
```

### Chaos Test: Kafka Broker Failure

```python
# 1. Create control (generates events)
# 2. Kill kafka-1 container
# 3. Verify: API still accepts requests
# 4. Verify: Events queued locally
# 5. Restart kafka-1
# 6. Verify: Events flushed to Kafka
# 7. Verify: Consumers receive events
```

---

**Document Version:** 1.0  
**Last Updated:** 2026-02-14  
**Status:** Ready for Execution
