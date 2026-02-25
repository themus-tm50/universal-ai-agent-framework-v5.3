# Enterprise Integration Guide
## Universal AI-Agent Governance Framework v5.3.1

This guide explains how to integrate the Universal AI-Agent Governance Framework with existing enterprise systems, with a focus on the Golf Management System integration.

## Table of Contents
- [Integration Architecture](#integration-architecture)
- [Golf Management System Integration](#golf-management-system-integration)
- [Authentication & Security](#authentication--security)
- [Synchronization Patterns](#synchronization-patterns)
- [Webhook Configuration](#webhook-configuration)
- [Compliance Considerations](#compliance-considerations)
- [Troubleshooting](#troubleshooting)

## Integration Architecture

The integration follows a secure, bi-directional pattern with the following components:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    Universal AI-Agent Governance Framework                    │
│  ┌─────────────┐  ┌─────────────────┐  ┌─────────────────────────────┐      │
│  │   Policy    │  │     Agent       │  │        Integration          │      │
│  │   Engine    │──▶│  Orchestration  │──▶│         Services            │      │
│  └─────────────┘  └─────────────────┘  └───────────┬─────────────────┘      │
│                                                    │                         │
│  ┌─────────────┐  ┌─────────────────┐  ┌──────────▼─────────────────┐       │
│  │    Audit    │  │  Human-in-the-  │  │    Golf Management         │       │
│  │   Logger    │◀──│   Loop Service  │◀──│    System Integration      │       │
│  └─────────────┘  └─────────────────┘  └───────────┬─────────────────┘       │
└──────────────────────────────────────────────────────│──────────────────────┘
                                                       │
                                                       ▼
                                          ┌───────────────────────┐
                                          │  Golf Management      │
                                          │       System          │
                                          │  ┌─────────┐ ┌──────┐ │
                                          │  │ Booking │ │Caddy │ │
                                          │  │Management│ │Schedule│ │
                                          │  └─────────┘ └──────┘ │
                                          └───────────────────────┘
```

Key integration points:
- **Policy Engine**: Evaluates integration requests against enterprise policies
- **Agent Orchestration**: Routes integration tasks to appropriate services
- **Integration Services**: Handle specific system integrations
- **Audit Logger**: Records all integration activities for compliance

## Golf Management System Integration

### Configuration

Create a `.env` file with the following configuration:

```env
# Golf Management System Integration
GOLF_BASE_URL=https://golf-management.enterprise.com
GOLF_API_KEY=your_api_key_here
GOLF_SECRET_KEY=your_secret_key_here
GOLF_SYNC_INTERVAL=300  # Seconds
```

### Client Initialization

```python
from integrations.golf_management import GolfAPIClient, GolfClientConfig
from governance_kernel.core import PolicyRegistry, AuditLogger

# Initialize services
policy_registry = PolicyRegistry()
audit_logger = AuditLogger(policy_registry)

# Configure Golf client
golf_config = GolfClientConfig(
    base_url=os.getenv("GOLF_BASE_URL"),
    api_key=os.getenv("GOLF_API_KEY"),
    secret_key=os.getenv("GOLF_SECRET_KEY"),
    timeout=10.0,
    max_retries=3,
    sync_interval=timedelta(seconds=int(os.getenv("GOLF_SYNC_INTERVAL", "300")))
)

# Create client
golf_client = GolfAPIClient(golf_config, policy_registry, audit_logger)
```

### Key Integration Points

#### 1. Design Token Synchronization
Synchronize design tokens between systems to maintain consistent UI:

```python
# Sync design tokens from AI system to Golf system
sync_result = await golf_client.sync_design_tokens()

# Force sync regardless of interval
sync_result = await golf_client.sync_design_tokens(force=True)
```

#### 2. Human Review Synchronization
Sync human review requests to Golf system for unified approval workflow:

```python
# Sync pending human reviews
sync_result = await golf_client.sync_human_reviews()
```

#### 3. Booking Event Handling
Handle booking events via webhook integration:

```python
@app.post("/webhooks/golf")
async def golf_webhook(request: Request):
    # Get signature from headers
    signature = request.headers.get("X-Golf-Signature")
    
    # Get JSON payload
    payload = await request.json()
    
    # Process webhook
    result = await golf_client.handle_webhook(payload, signature)
    
    return {"status": "success", "data": result}
```

## Authentication & Security

### HMAC Signature Verification

All requests between systems are secured with HMAC signatures:

**Request Signing:**
1. Payload is JSON-encoded and sorted by keys
2. Signature is generated using SHA-256 with secret key
3. Signature is included in X-Signature header

**Request Validation:**
1. Server recalculates signature using the same method
2. Compares signatures using `hmac.compare_digest` for timing attack protection

### Circuit Breaker Pattern

The integration uses circuit breakers to prevent cascading failures:
- **Threshold**: 5 consecutive failures opens the circuit
- **Timeout**: 30 seconds before transitioning to half-open state
- **Half-Open State**: Allows one request to test service availability

### Retry Mechanism

Automatic retries with exponential backoff:
- **Max Retries**: 3 attempts
- **Backoff**: Exponential with multiplier 1 (1s, 2s, 4s)
- **Retryable Errors**: Connection errors and 5xx responses

## Synchronization Patterns

### Bi-directional Sync

Two-way synchronization with conflict resolution:

```
AI Governance Framework       Golf Management System
        │                             │
        │────── Design Tokens ───────▶│
        │◀───── Design Tokens ────────│
        │                             │
        │──── Human Review Requests ▶│
        │◀─── Human Review Results ──│
        │                             │
        │◀─────── Booking Events ────│
        │                             │
```

### Conflict Resolution

When conflicts occur during synchronization:

**Design Token Conflicts:**
- AI system is source of truth for design tokens
- Golf system changes are logged but not applied
- Human review is triggered for significant changes

**Booking Data Conflicts:**
- Timestamp-based resolution (newest wins)
- Audit trail of all changes
- Manual resolution required for critical conflicts

## Webhook Configuration

### Setting Up Webhooks in Golf Management System

1. Log in to Golf Management System admin panel
2. Navigate to Settings > Webhooks
3. Add new webhook with these settings:
   - **URL**: `https://your-ai-governance-system.com/webhooks/golf`
   - **Secret**: Same as `GOLF_SECRET_KEY` in your .env
   - **Events**: Select relevant events:
     - `booking.created`
     - `booking.updated`
     - `booking.cancelled`
     - `caddy.schedule.updated`

### Security Best Practices

**IP Whitelisting:**
- Configure Golf system to only send webhooks from AI governance system IPs

**Signature Verification:**
- Always verify webhook signatures before processing

**Rate Limiting:**
- Implement rate limiting on webhook endpoints

## Compliance Considerations

### Thai PDPA Compliance

All integrations with the Golf Management System comply with Thai PDPA:

**Data Minimization:**
- Only necessary data is exchanged between systems
- Sensitive personal data is never shared

**Audit Trail:**
- All integration activities are logged with:
  - Timestamp
  - Actor information
  - Action performed
  - Data involved (without sensitive content)

**Data Retention:**
- Integration logs are retained for 365 days (compliant with Thai regulations)
- Sensitive data is never stored in logs

### ISO 27001 Controls

The integration implements the following ISO 27001 controls:

| Control | Implementation |
|---------|---------------|
| A.9.1.2 (Access to systems and applications) | Strict RBAC with policy enforcement |
| A.12.4.1 (Event logging) | Comprehensive audit logging |
| A.13.2.3 (Information transfer policies) | Secure data transfer with HMAC |
| A.14.2.8 (Web application security) | Input validation, rate limiting |
| A.18.1.4 (Privacy and protection of PII) | PDPA-compliant data handling |

## Troubleshooting

### Common Issues and Solutions

#### 1. HMAC Signature Verification Failed

**Symptoms:**
- Webhook requests rejected with 401 errors
- "Invalid webhook signature" in logs

**Causes:**
- Mismatched secret keys between systems
- Clock skew between servers
- Payload modification in transit

**Solutions:**
- Verify secret keys match exactly
- Ensure servers use NTP for time synchronization
- Check for middleware modifying request bodies

#### 2. Circuit Breaker Open

**Symptoms:**
- Integration requests fail immediately
- "Service unavailable - circuit breaker open" in logs

**Causes:**
- Golf Management System API is down
- Network connectivity issues
- Configuration errors

**Solutions:**
- Check Golf Management System status
- Verify network connectivity
- Review configuration settings
- Wait for circuit breaker timeout (30 seconds by default)

#### 3. Synchronization Stalls

**Symptoms:**
- Data not syncing between systems
- No errors in logs

**Causes:**
- Sync interval too long
- Policy restrictions blocking sync
- Empty data sets

**Solutions:**
- Reduce `GOLF_SYNC_INTERVAL` value
- Check policy engine decisions for sync operations
- Force sync with `force=True` parameter

### Support

For enterprise support, contact:
- **Email**: support@enterprise.com
- **Phone**: +66 2 123 4567 (Mon-Fri, 8:00-17:00 ICT)
- **Emergency**: +66 81 234 5678 (24/7 for critical issues)

Include the following information when reporting issues:
- Timestamp of issue (with timezone)
- Trace ID from logs (X-Trace-ID header)
- Error messages
- Steps to reproduce
