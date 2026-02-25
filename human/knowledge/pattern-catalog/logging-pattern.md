# Pattern: Structured Logging

## Overview
Structured logging uses a consistent, machine-readable format for logs, making them easier to search, analyze, and parse.

## Format
```
json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "message": "Order processed",
  "context": {
    "orderId": "12345",
    "userId": "user-001",
    "amount": 99.99
  },
  "traceId": "abc123"
}
```

## Best Practices

### Log Levels
- ERROR: Application errors
- WARN: Warning conditions
- INFO: Important events
- DEBUG: Detailed debugging

### Include Context
- Request ID
- User ID
- Correlation IDs
- Relevant metadata

### Avoid
- Sensitive data
- Large payloads
- Excessive logging

## Tools
- ELK Stack
- Datadog
- Splunk
- CloudWatch
