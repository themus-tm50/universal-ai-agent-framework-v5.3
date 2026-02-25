# Pattern: Retry Pattern

## Overview
Retry pattern automatically retries failed operations to handle transient failures.

## Implementation

### Simple Retry
```
python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
def call_api():
    return api.request()
```

### Circuit Breaker Integration
```
python
from circuitbreaker import circuit_breaker

@circuit_breaker(failure_threshold=5, recovery_timeout=30)
@retry(stop=stop_after_attempt(3))
def call_service():
    return service.request()
```

## Best Practices
- Exponential backoff
- Jitter to prevent thundering herd
- Maximum retry attempts
- Circuit breaker for persistent failures
- Idempotent operations only

## Error Handling
- Distinguish retryable vs non-retryable errors
- Log each retry attempt
- Alert after max retries exhausted
