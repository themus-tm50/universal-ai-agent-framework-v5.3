# Governance OS API Documentation v9.0

## Overview

The **Governance OS API v9.0** provides a comprehensive set of RESTful endpoints for managing the Self-Enforcing Governance Operating System. This API enables organizations to implement automated governance controls, state machine lifecycle management, real-time telemetry, and automated enforcement.

## Base URL

```
https://api.governance.example.com/api/v9/governance
```

## Authentication

All endpoints require Bearer token authentication:

```
http
Authorization: Bearer <your_jwt_token>
```

## Endpoints Summary

### 1. Health Check

#### GET /health

Check the health status of the Governance OS service.

**Response:**
```
json
{
  "status": "healthy",
  "version": "9.0.0",
  "service": "Governance OS",
  "timestamp": "2026-02-14T12:00:00Z"
}
```

---

### 2. Controls Management

#### POST /controls

Create a new governance control.

**Request Body:**
```
json
{
  "control_id": "CTRL-SEC-0001",
  "control_name": "Access Control Review",
  "control_type": "Detective",
  "control_category": "Security",
  "description": "Quarterly review of user access rights",
  "owner": {
    "user_id": "user123",
    "name": "John Doe",
    "email": "john.doe@example.com",
    "role": "Security Champion"
  },
  "status": "Draft",
  "test_frequency": "Quarterly",
  "created_by": "admin"
}
```

#### GET /controls

List all controls with optional filters.

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| status | string | Filter by status |
| category | string | Filter by category |
| owner_id | string | Filter by owner |
| limit | int | Max results (default: 100) |
| offset | int | Pagination offset |

#### GET /controls/{control_id}

Get a specific control by ID.

#### PUT /controls/{control_id}

Update an existing control.

#### DELETE /controls/{control_id}

Delete a control.

---

### 3. Risks Management

#### POST /risks

Create a new risk.

**Request Body:**
```json
{
  "risk_id": "RISK-SEC-0001",
  "risk_name": "Data Breach Risk",
  "risk_category": "Security",
  "description": "Risk of unauthorized data access",
  "risk_owner": {
    "user_id": "user456",
    "name": "Jane Smith",
    "email": "jane.smith@example.com",
    "role": "CISO"
  },
  "probability": 3,
  "impact": 4,
  "status": "Draft",
  "mitigation_strategy": "Mitigate",
  "created_by": "admin"
}
```

**Response includes auto-calculated:**
- `risk_score`: probability × impact
- `risk_level`: Low/Medium/High/Critical

#### GET /risks

List all risks with optional filters.

#### GET /risks/{risk_id}

Get a specific risk by ID.

---

### 4. AI Models Management

#### POST /models

Register a new AI model.

**Request Body:**
```
json
{
  "model_id": "MODEL-AI-0001",
  "model_name": "Customer Churn Predictor",
  "model_version": "1.0.0",
  "model_type": "Classification",
  "description": "Predicts customer churn probability",
  "owner": {
    "user_id": "user789",
    "name": "Data Scientist",
    "email": "ds@example.com",
    "role": "ML Engineer",
    "team": "AI Team"
  },
  "risk_tier": "Medium",
  "approval_status": "Draft",
  "created_by": "admin"
}
```

#### GET /models

List all AI models.

#### GET /models/{model_id}

Get a specific model by ID.

---

### 5. KPIs Management

#### POST /kpis

Create a new KPI.

**Request Body:**
```
json
{
  "kpi_id": "KPI-GOV-0001",
  "kpi_name": "Control Effectiveness Rate",
  "kpi_category": "Governance",
  "description": "Percentage of controls rated as effective",
  "metric_definition": {
    "numerator": "effective_controls",
    "denominator": "total_active_controls",
    "unit": "percentage",
    "calculation_method": "Percentage"
  },
  "target_value": 95.0,
  "threshold_config": {
    "warning_threshold": 85.0,
    "critical_threshold": 70.0,
    "target_threshold": 95.0,
    "comparison_operator": "greater_than"
  },
  "status": "Draft",
  "data_source": {
    "source_type": "Database",
    "source_location": "governance.controls",
    "query_or_path": "SELECT COUNT(*) WHERE effectiveness_rating >= 4",
    "refresh_frequency": "Daily"
  },
  "owner": {
    "user_id": "user123",
    "name": "Governance Officer",
    "email": "gov@example.com"
  },
  "created_by": "admin"
}
```

#### GET /kpis

List all KPIs.

#### PUT /kpis/{kpi_id}/value

Update KPI value and auto-check thresholds.

**Request Body:**
```
json
{
  "value": 92.5
}
```

**Response:**
```
json
{
  "kpi_id": "KPI-GOV-0001",
  "old_value": 88.0,
  "new_value": 92.5,
  "status": "Active",
  "status_changed": false
}
```

---

### 6. State Machine Operations

#### POST /state/transition

Execute a state transition on a governance entity.

**Request Body:**
```
json
{
  "entity_type": "Control",
  "entity_id": "CTRL-SEC-0001",
  "to_state": "Approved",
  "trigger": "submit_for_approval",
  "reason": "Control documentation complete",
  "approved_by": [
    {"user_id": "user123", "name": "John Doe"}
  ]
}
```

**Response:**
```json
{
  "transition_id": "uuid-string",
  "entity_type": "Control",
  "entity_id": "CTRL-SEC-0001",
  "from_state": "Draft",
  "to_state": "Approved",
  "trigger": "submit_for_approval",
  "success": true,
  "message": "Successfully transitioned from Draft to Approved",
  "executed_at": "2026-02-14T12:00:00Z",
  "auto_executed": false
}
```

#### GET /state/history/{entity_type}/{entity_id}

Get state transition history for an entity.

#### GET /state/valid-transitions/{entity_type}/{entity_id}

Get valid next states for an entity.

---

### 7. Telemetry & Dashboards

#### GET /telemetry/summary

Get overall governance telemetry summary.

**Response:**
```
json
{
  "total_controls": 50,
  "active_controls": 42,
  "violated_controls": 3,
  "total_risks": 30,
  "active_risks": 25,
  "critical_risks": 5,
  "total_models": 15,
  "deployed_models": 10,
  "total_kpis": 20,
  "active_kpis": 18,
  "met_kpis": 15,
  "compliance_score": 84.0,
  "risk_heatmap_data": {
    "3,4": 5,
    "2,3": 8,
    "1,2": 12
  }
}
```

#### GET /telemetry/compliance/{framework}

Get compliance score for a specific framework.

**Parameters:**
- `framework`: ISO27001, PDPA, GDPR, PCI_DSS, HIPAA, SOC2

#### POST /dashboards

Create a new dashboard.

#### GET /dashboards

List all dashboards.

#### GET /dashboards/{dashboard_id}

Get a specific dashboard.

---

### 8. Violations Management

#### POST /violations

Report a new violation.

**Request Body:**
```
json
{
  "entity_type": "Control",
  "entity_id": "CTRL-SEC-0001",
  "violation_type": "test_failure",
  "severity": "High",
  "description": "Control test failed - access review overdue",
  "detected_by": "system",
  "detection_method": "automated_check"
}
```

#### GET /violations

List all violations with optional filters.

#### PUT /violations/{violation_id}/remediate

Update violation with remediation plan.

**Request Body:**
```
json
{
  "remediation_plan": "Complete access review by EOD",
  "remediation_owner": "user123",
  "remediation_deadline": "2026-02-15T18:00:00Z"
}
```

#### PUT /violations/{violation_id}/close

Close a violation.

---

### 9. Auto-Enforcement

#### POST /enforce/check-all

Trigger enforcement check on all entities.

This endpoint runs background checks for:
- Overdue control tests
- KPI threshold breaches
- Open violations requiring action

**Response:**
```
json
{
  "status": "completed",
  "results": {
    "controls_checked": 50,
    "risks_checked": 30,
    "models_checked": 15,
    "kpis_checked": 20,
    "violations_detected": 2,
    "auto_transitions": 2,
    "alerts_generated": 1
  },
  "timestamp": "2026-02-14T12:00:00Z"
}
```

#### GET /enforce/pending-actions

Get list of pending enforcement actions.

---

### 10. WebSocket Endpoints

#### WS /ws/telemetry

Real-time telemetry updates every 5 seconds.

```
javascript
const ws = new WebSocket('wss://api.governance.example.com/api/v9/governance/ws/telemetry');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Telemetry update:', data);
};
```

#### WS /ws/violations

Real-time violation alerts.

---

### 11. Export

#### GET /export/{entity_type}

Export governance entities.

**Parameters:**
- `entity_type`: controls, risks, models, kpis, dashboards, violations
- `format`: json (only supported for now)

---

## State Machine Reference

### Control Lifecycle
```
Draft → Approved → Active → Violated → Remediated → Active
                    ↓                    ↓
                  Archived ←────────────┘
```

### Risk Lifecycle
```
Draft → Approved → Active → Mitigated/Accepted/Transferred → Closed → Archived
```

### Model Lifecycle
```
Draft → In Review → Approved → Deployed → Under Review → Retired → Archived
```

### KPI Lifecycle
```
Draft → Active → Under Review → Active/Not Met → Archived
              ↓
            Met/Exceeded
```

---

## Error Responses

All errors follow this format:

```
json
{
  "detail": "Error message description",
  "code": "ERROR_CODE",
  "timestamp": "2026-02-14T12:00:00Z"
}
```

### Common Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Internal Server Error |

---

## Rate Limiting

- **Standard endpoints**: 100 requests/minute
- **WebSocket**: Unlimited
- **Export endpoints**: 10 requests/minute

---

## Versioning

The API uses URL-based versioning. Current version: **v9.0**

Future versions will be available at:
- `/api/v9/governance/...`
- `/api/v10/governance/...` (planned)

---

## Support

For API support and documentation:
- Email: kksc.surasak@gmail.com
- Documentation: https://docs.governance.example.com
- Slack: #governance-os-support

---

**Version:** 9.0.0  
**Last Updated:** 2026-02-14  
**Status:** Production Ready
