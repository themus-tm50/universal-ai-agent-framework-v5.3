# Upgrading from v8.1 to v9.0

This guide provides detailed instructions for upgrading the Universal Enterprise AI Architect framework from v8.1 to v9.0 (Self-Enforcing Governance OS).

---

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Database Migration](#database-migration)
4. [API Updates](#api-updates)
5. [Configuration Changes](#configuration-changes)
6. [New Features](#new-features)
7. [Rollback Procedure](#rollback-procedure)
8. [Troubleshooting](#troubleshooting)

---

## Overview

Version 9.0 introduces the **Self-Enforcing Governance OS**, which adds:

- Centralized governance data model for Controls, Risks, Models, and KPIs
- State machine lifecycle management with automated transitions
- Real-time telemetry dashboard with risk heatmaps and compliance scores
- Automated compliance checking and enforcement
- WebSocket support for real-time updates

### Estimated Downtime
- Database migration: ~5-10 minutes
- API deployment: ~2-3 minutes
- Total estimated downtime: ~15 minutes

---

## Prerequisites

### System Requirements
- Python 3.10+
- PostgreSQL 14+
- Redis 6+ (for WebSocket support)
- 2GB free disk space

### Required Dependencies
```
bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary websockets pydantic
```

### Backup Requirements
Before upgrading, ensure you have:
- [ ] Full database backup
- [ ] Configuration files backup
- [ ] API code backup

---

## Database Migration

### Step 1: Backup Your Database
```
bash
# Create a full backup
pg_dump -U postgres -Fc governance_db > backup_v8.1_$(date +%Y%m%d).dump
```

### Step 2: Run the Migration Script
```
bash
# Execute the migration script
psql -U postgres -d governance_db -f database/migrations/v8.1_to_v9.0.sql
```

### Step 3: Verify Migration
```
sql
-- Check if tables were created
SELECT tablename FROM pg_tables 
WHERE schemaname = 'public' 
AND tablename LIKE 'governance_%';

-- Expected tables:
-- governance_controls
-- governance_risks
-- governance_models
-- governance_kpis
-- governance_kpi_history
-- governance_entity_relationships
-- governance_state_machine_definitions
-- governance_state_transitions
-- governance_telemetry_dashboards
-- governance_telemetry_widgets
-- governance_violations
-- governance_remediation_actions
```

### Step 4: Seed Default Data
The migration script automatically creates:
- Default state machine definitions
- Default executive dashboard with widgets

---

## API Updates

### Step 1: Update API Router
Replace the old router import:
```
python
# Old (v8.1)
from governance_kernel.api import enterprise_governance_api

# New (v9.0)
from governance_kernel.api.governance_os_api import router
```

### Step 2: Update FastAPI Application
```python
from fastapi import FastAPI
from governance_kernel.api.governance_os_api import router as governance_router

app = FastAPI(title="Enterprise AI Governance")

# Add the new governance router
app.include_router(governance_router, prefix="/api/v9")
```

### Step 3: Add WebSocket Support
```
python
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws/telemetry")
async def telemetry_websocket(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming messages
    except WebSocketDisconnect:
        pass
```

---

## Configuration Changes

### New Configuration Options

Add to your `config.yaml`:

```
yaml
governance_os:
  version: "9.0.0"
  
  # Database
  database:
    pool_size: 20
    max_overflow: 10
    
  # WebSocket
  websocket:
    enabled: true
    ping_interval: 30
    ping_timeout: 10
    
  # Telemetry
  telemetry:
    refresh_interval_seconds: 300
    retention_days: 90
    
  # Auto-enforcement
  enforcement:
    enabled: true
    schedule: "0 */6 * * *"  # Every 6 hours
    notification_channels:
      - email
      - slack
      
  # State Machine
  state_machine:
    audit_all_transitions: true
    require_justification: true
    max_transition_hours: 168
```

### Environment Variables

```
bash
# Governance OS
GOVERNANCE_OS_VERSION=9.0.0
GOVERNANCE_OS_DB_POOL_SIZE=20
GOVERNANCE_OS_WS_ENABLED=true
GOVERNANCE_OS_AUTO_ENFORCE=true
```

---

## New Features

### 1. Governance Entity Management

#### Creating a Control
```
python
from governance_kernel.api.governance_os_api import controls_db, ControlCreate

control = ControlCreate(
    control_id="CTRL-SEC-0001",
    control_name="Access Control Review",
    control_type="Detective",
    control_category="Security",
    description="Quarterly review of user access rights",
    owner={
        "user_id": "user123",
        "name": "John Doe",
        "email": "john@example.com",
        "role": "Security Champion"
    },
    status="Draft",
    created_by="admin"
)
```

### 2. State Machine Transitions

#### Transitioning a Control
```
python
from governance_kernel.api.governance_os_api import transition_state, EntityType, EntityStatus

result = await transition_state(
    entity_type=EntityType.CONTROL,
    entity_id="CTRL-SEC-0001",
    to_state=EntityStatus.APPROVED,
    trigger="submit_for_approval",
    reason="Control documentation complete"
)
```

### 3. Telemetry Dashboard

#### Getting Compliance Score
```
python
from governance_kernel.api.governance_os_api import get_compliance_score

compliance = await get_compliance_score("ISO27001")
print(f"Compliance Score: {compliance.score}%")
```

### 4. Real-time WebSocket

#### Connecting to Telemetry Stream
```
javascript
const ws = new WebSocket('wss://api.example.com/api/v9/governance/ws/telemetry');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Telemetry Update:', data);
};
```

### 5. Auto-Enforcement

#### Triggering Enforcement Check
```
python
from governance_kernel.api.governance_os_api import check_all_entities

result = await check_all_entities()
print(f"Violations detected: {result['results']['violations_detected']}")
```

---

## Rollback Procedure

If you need to rollback to v8.1:

### Step 1: Stop Services
```
bash
# Stop all running services
sudo systemctl stop governance-api
sudo systemctl stop governance-worker
```

### Step 2: Restore Database
```
bash
# Drop v9.0 tables
psql -U postgres -d governance_db -c "
DROP TABLE IF EXISTS governance_entity_relationships CASCADE;
DROP TABLE IF EXISTS governance_kpi_history CASCADE;
DROP TABLE IF EXISTS governance_kpis CASCADE;
DROP TABLE IF EXISTS governance_models CASCADE;
DROP TABLE IF EXISTS governance_risks CASCADE;
DROP TABLE IF EXISTS governance_controls CASCADE;
DROP TABLE IF EXISTS governance_state_transitions CASCADE;
DROP TABLE IF EXISTS governance_state_machine_definitions CASCADE;
DROP TABLE IF EXISTS governance_telemetry_dashboards CASCADE;
DROP TABLE IF EXISTS governance_telemetry_widgets CASCADE;
DROP TABLE IF EXISTS governance_violations CASCADE;
DROP TABLE IF EXISTS governance_remediation_actions CASCADE;
"

# Restore from backup
pg_restore -U postgres -d governance_db -c backup_v8.1_YYYYMMDD.dump
```

### Step 3: Revert Code
```
bash
# Revert to previous version
git checkout v8.1.0
```

### Step 4: Restart Services
```
bash
sudo systemctl start governance-api
```

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Error
```
Error: could not connect to server: Connection refused
```
**Solution**: Ensure PostgreSQL is running and accessible:
```
bash
sudo systemctl start postgresql
```

#### 2. Migration Fails with Duplicate Table
```
Error: relation "governance_controls" already exists
```
**Solution**: Drop existing tables first:
```
sql
DROP TABLE IF EXISTS governance_controls CASCADE;
```

#### 3. WebSocket Connection Failed
```
Error: WebSocket connection failed
```
**Solution**: Check firewall rules and WebSocket endpoint configuration:
```
bash
# Verify WebSocket is enabled in config
grep -A 5 "websocket" config.yaml
```

#### 4. State Transition Validation Error
```
Error: Invalid transition from Draft to Archived
```
**Solution**: Check valid transitions in state machine definition:
```
python
from governance_kernel.api.governance_os_api import STATE_MACHINES
print(STATE_MACHINES["Control"]["states"]["Draft"]["allowed_transitions"])
```

---

## Support

For issues and questions:
- Email: kksc.surasak@gmail.com
- Documentation: https://docs.governance.example.com
- Slack: #governance-os-support

---

**Version:** 9.0.0  
**Last Updated:** 2026-02-14  
**Maintainer:** สุรศักดิ์ ศรีสะอาด
