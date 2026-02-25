# Pattern: Circuit Breaker

**ID:** PATTERN-2026-002  
**Category:** Resilience  
**Type:** Architectural Pattern

## Overview
The Circuit Breaker pattern prevents cascading failures by wrapping calls to remote services in a "circuit breaker" that tracks failures and opens the circuit when a threshold is exceeded.

## Problem
How to prevent cascading failures when a remote service is unavailable?

## Solution
Implement a circuit breaker that:
1. **Closed** - Requests pass through normally
2. **Open** - Requests fail immediately
3. **Half-Open** - Limited requests allowed to test recovery

## States

```
         ┌─────────┐
         │ Closed  │ ──failures exceed threshold──▶ ┌───────┐
         │ Normal  │                                │ Open  │
         └─────────┘                                └───┬───┘
              ▲                                         │
              │                                         │ timeout
              │                                         ▼
              │                                    ┌───────────┐
              └──────────── success ──────────────│Half-Open │
                                              test requests  └───────────┘
```

## Implementation

```
python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"
    
    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise CircuitBreakerOpenException()
        
        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result
        except Exception as e:
            self.on_failure()
            raise
    
    def on_success(self):
        self.failure_count = 0
        self.state = "CLOSED"
    
    def on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
```

## Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| failure_threshold | 5 | Failures before opening |
| success_threshold | 3 | Successes to close |
| timeout | 60 | Seconds before half-open |
| timeout_duration | 30 | How long to stay open |

## Benefits
- Prevents cascade failures
- Allows services to recover
- Provides fast failure
- Enables graceful degradation

## Drawbacks
- Complexity
- Potential for false positives
- Requires tuning

## Related Patterns
- Retry Pattern
- Fallback Pattern
- Bulkhead Pattern
- Saga Pattern
