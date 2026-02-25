# Pattern: Observability

## Overview
Observability provides insights into system behavior through logs, metrics, and traces.

## Three Pillars

### 1. Metrics
- Quantitative measurements
- Counters, gauges, histograms
- Time-series data

### 2. Logs
- Discrete events
- Structured logging
- Log aggregation

### 3. Traces
- Request flow through system
- Distributed tracing
- Correlation IDs

## Implementation

### Metrics Collection
```
python
from prometheus_client import Counter, Histogram

request_duration = Histogram(
    'request_duration_seconds',
    'Request duration',
    ['method', 'endpoint']
)
```

### Distributed Tracing
```
python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("process_order") as span:
    span.set_attribute("order.id", order_id)
```

## Tools
- Prometheus
- Grafana
- Jaeger
- ELK Stack
- Datadog
