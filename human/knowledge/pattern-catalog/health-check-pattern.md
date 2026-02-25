# Pattern: Health Check Pattern

## Overview
The Health Check pattern is used to determine the health of a service and its dependencies.

## Implementation

### Basic Health Check
```
python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### Deep Health Check
```
python
@app.get("/health")
async def health_check():
    checks = {
        "database": await check_database(),
        "cache": await check_cache(),
        "external_api": await check_external_api()
    }
    
    all_healthy = all(checks.values())
    status_code = 200 if all_healthy else 503
    
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "healthy" if all_healthy else "unhealthy",
            "checks": checks
        }
    )
```

## Best Practices

1. Return appropriate HTTP status codes
2. Include dependency health in response
3. Set appropriate timeouts
4. Monitor health check metrics
5. Use for load balancer probes

## Kubernetes Integration
```
yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 10
