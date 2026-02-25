# Pattern: Strangler Fig

## Overview
The Strangler Fig pattern enables gradual migration from a monolithic architecture to microservices by incrementally replacing specific functionalities.

## Problem
- Modernize legacy systems
- Reduce migration risk
- Maintain business continuity

## Solution
1. Identify bounded contexts in monolith
2. Create new microservice for one feature
3. Redirect traffic to new service
4. Remove old code from monolith
5. Repeat for other features

## Implementation

### Traffic Routing
```
yaml
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
metadata:
  name: orders-service
spec:
  hosts:
  - orders
  http:
  - match:
    - uri:
        prefix: /api/v2/orders
    route:
    - destination:
        host: orders-v2
  - route:
    - destination:
        host: orders-legacy
```

## Benefits
- Incremental migration
- Reduced risk
- Continuous delivery
- Easy rollback

## Best Practices
- Start with low-risk features
- Use feature flags
- Monitor closely
- Document decisions
