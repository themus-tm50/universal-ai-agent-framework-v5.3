# Enterprise Infrastructure Layer
## Universal Enterprise AI Architect v9.0

---

## Table of Contents
1. [Overview](#overview)
2. [Scalability Architecture](#scalability-architecture)
3. [Security Infrastructure](#security-infrastructure)
4. [Observability Stack](#observability-stack)
5. [Operations & DR](#operations--dr)
6. [Deployment Guide](#deployment-guide)

---

## Overview

The Enterprise Infrastructure Layer provides production-ready capabilities for the Governance OS v9.0, ensuring:

- **Horizontal Scalability** - Handle enterprise-scale workloads
- **Zero-Trust Security** - Policy-as-Code, secrets management, audit trails
- **Comprehensive Observability** - Metrics, logs, traces, and alerting
- **Operational Resilience** - Backup, DR, multi-tenant isolation

---

## Scalability Architecture

### Message Broker (Apache Kafka)

**Purpose**: Event streaming and async processing for governance events

**Configuration**:
- 3-node Kafka cluster with Zookeeper
- Replication factor: 3
- Topics:
  - `governance.events` - State change events
  - `governance.audit` - Audit trail events
  - `governance.violations` - Violation alerts
  - `governance.metrics` - Telemetry data

**Scaling Strategy**:
```yaml
# Horizontal scaling via partition increase
kafka-topics.sh --bootstrap-server kafka:9092 \
  --alter --topic governance.events \
  --partitions 12
```

### Stateless Services

All governance services are stateless:
- **API Layer**: FastAPI with Uvicorn workers
- **Session State**: Redis cluster
- **Persistent State**: PostgreSQL with read replicas

### Load Balancing

```yaml
# Nginx/Traefik configuration
upstream governance_api {
    least_conn;
    server governance-api-1:8000;
    server governance-api-2:8000;
    server governance-api-3:8000;
    
    keepalive 32;
}
```

---

## Security Infrastructure

### Open Policy Agent (OPA)

**Policy-as-Code** for governance enforcement:

| Policy Category | Rules | Status |
|----------------|-------|--------|
| RBAC | 8 role definitions | ✅ Active |
| Control Lifecycle | 5 validation rules | ✅ Active |
| Risk Management | 3 approval gates | ✅ Active |
| AI Model Governance | 4 deployment gates | ✅ Active |
| Compliance | 3 data policies | ✅ Active |
| Security | 3 access controls | ✅ Active |

**Example Policy**:
```rego
# Critical AI model requires AI Governance Board approval
deny[msg] {
    input.entity_type == "Model"
    input.action == "approve"
    input.risk_tier == "Critical"
    not input.ai_governance_board_approval
    msg := "Critical AI models require AI Governance Board approval"
}
```

### HashiCorp Vault

**Secrets Management**:
- Dynamic database credentials
- API key rotation (90-day policy)
- Encryption key management
- PKI certificate issuance

**Integration**:
```python
# Governance API Vault integration
from hvac import Client

vault_client = Client(url='http://vault:8200')
vault_client.auth.kubernetes.login(
    role='governance-api',
    jwt=service_account_token
)

# Read database credentials
db_creds = vault_client.secrets.database.generate_credentials(
    name='governance-db-role'
)
```

### Multi-Tenant Isolation

```sql
-- Row-level security for tenant isolation
CREATE POLICY tenant_isolation ON governance_controls
    USING (tenant_id = current_setting('app.current_tenant')::UUID);
```

---

## Observability Stack

### Metrics (Prometheus + Grafana)

**Key Metrics**:
| Metric | Type | Threshold |
|--------|------|-----------|
| `governance_compliance_score` | Gauge | > 80% |
| `governance_violations_total` | Counter | = 0 |
| `governance_risks_total{risk_level="Critical"}` | Gauge | = 0 |
| `http_request_duration_seconds` | Histogram | p95 < 2s |
| `http_requests_total{status=~"5.."}` | Counter | < 5% |

**Alert Rules**: 15+ alerts covering API health, security, compliance

### Logs (Fluentd + Loki)

**Log Pipeline**:
1. **Collection**: Fluentd tail + Docker logging driver
2. **Processing**: JSON parsing, PII masking, metadata enrichment
3. **Storage**: Loki with 30-day retention
4. **Query**: LogQL for distributed tracing correlation

**Example Queries**:
```logql
# Find all control violations
{service_name="governance", component="api"} 
  |= "violation" 
  | json 
  | entity_type="Control"

# Trace correlation
{service_name="governance"} 
  |= "trace_id=${TRACE_ID}"
```

### Traces (OpenTelemetry + Tempo)

**Distributed Tracing**:
- **Instrumentation**: OpenTelemetry Python SDK
- **Collection**: OTLP gRPC/HTTP endpoints
- **Storage**: Tempo with trace retention
- **Correlation**: TraceID in logs and metrics

**Trace Structure**:
```
governance_request
├── auth_middleware
├── opa_policy_check
├── database_query
│   ├── connection_pool_get
│   ├── query_execution
│   └── result_processing
├── state_machine_transition
├── audit_log_write
└── kafka_event_publish
```

### Dashboards

**Grafana Dashboards**:
1. **Executive Summary** - Compliance score, risk heatmap, ARB queue
2. **Operational Health** - API metrics, database connections, cache hit rate
3. **Security Monitoring** - Failed logins, violations, control status
4. **Cost & Efficiency** - Resource utilization, query performance

---

## Operations & DR

### Backup Strategy

| Component | Frequency | Retention | RPO |
|-----------|-----------|-----------|-----|
| PostgreSQL | Daily full + continuous WAL | 30 days | 15 min |
| Redis | Daily RDB + AOF | 7 days | 1 min |
| Kafka | Daily topic backup | 7 days | 4 hours |
| Vault | Daily snapshot | 30 days | 24 hours |
| File System | 4-hour incremental | 30 days | 4 hours |

### Disaster Recovery

**Multi-Region Setup**:
- **Primary**: ap-southeast-1 (Singapore)
- **Secondary**: ap-northeast-1 (Tokyo) - Read replicas
- **DR**: ap-south-1 (Mumbai) - Standby

**RTO/RPO Targets**:
- **RPO**: 15 minutes (maximum data loss)
- **RTO**: 60 minutes (recovery time)

**Failover Process**:
1. Detect failure via health checks
2. Promote read replica to primary
3. Update DNS/service discovery
4. Verify data consistency
5. Resume operations

### Monitoring & Alerting

**PagerDuty Integration**:
```yaml
# Critical alerts route to on-call
- alert: GovernanceAPIDown
  severity: critical
  routing_key: governance-platform
  escalation_policy: platform-on-call
```

---

## Deployment Guide

### Prerequisites

```bash
# Required tools
docker --version  # 24.0+
docker-compose --version  # 2.20+
kubectl version  # 1.28+ (for K8s deployment)
```

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/enterprise/governance-os.git
cd governance-os

# 2. Configure environment
cp .env.example .env
# Edit .env with your settings

# 3. Start infrastructure
docker-compose -f infrastructure/docker-compose.yml up -d

# 4. Verify deployment
docker-compose ps
curl http://localhost:8000/health

# 5. Initialize Vault
./scripts/init-vault.sh

# 6. Run tests
pytest tests/governance_os_test_strategy.py -v
```

### Production Checklist

- [ ] TLS certificates configured
- [ ] Vault auto-unseal with cloud KMS
- [ ] S3 backup buckets created
- [ ] Monitoring alerts configured
- [ ] DR region tested
- [ ] OPA policies loaded
- [ ] Database migrations applied
- [ ] Load balancer health checks
- [ ] Log aggregation verified
- [ ] Security scan passed

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    LOAD BALANCER (Nginx)                     │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        ▼            ▼            ▼
┌──────────────┐ ┌──────────┐ ┌──────────────┐
│  Governance  │ │Governance│ │  Governance  │
│   API #1     │ │  API #2  │ │   API #3     │
└──────┬───────┘ └────┬─────┘ └──────┬───────┘
       │              │              │
       └──────────────┼──────────────┘
                      │
       ┌──────────────┼──────────────┐
       ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│  Kafka   │  │  Redis   │  │PostgreSQL│
│ (Events) │  │ (Cache)  │  │ (Primary)│
└──────────┘  └──────────┘  └────┬─────┘
                                   │
                          ┌────────┴────────┐
                          ▼                 ▼
                   ┌──────────┐      ┌──────────┐
                   │  Read    │      │   DR     │
                   │ Replica  │      │ Replica  │
                   └──────────┘      └──────────┘

┌─────────────────────────────────────────────────────────────┐
│                    OBSERVABILITY STACK                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │Prometheus│  │  Loki    │  │  Tempo   │  │  Grafana │     │
│  │(Metrics) │  │  (Logs)  │  │ (Traces) │  │(Dashboard)│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    SECURITY STACK                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                    │
│  │   OPA    │  │  Vault   │  │  Fluentd │                    │
│  │(Policy)  │  │(Secrets) │  │ (Audit)  │                    │
│  └──────────┘  └──────────┘  └──────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

---

## References

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Open Policy Agent](https://www.openpolicyagent.org/docs/)
- [HashiCorp Vault](https://developer.hashicorp.com/vault/docs)
- [Apache Kafka](https://kafka.apache.org/documentation/)
- [OpenTelemetry](https://opentelemetry.io/docs/)

---

**Document Owner:** สุรศักดิ์ ศรีสะอาด  
**Last Updated:** 2026-02-14  
**Version:** 9.0.0  
**Status:** Production Ready
