# Pattern: API Gateway Pattern

## Overview
The API Gateway pattern provides a unified interface to a set of microservices.

## Problem
- Multiple clients need different APIs
- Microservices have different protocols
- Cross-cutting concerns need handling

## Solution
- Single entry point for all clients
- Request routing
- Composition
- Cross-cutting logic

## Implementation

### Basic API Gateway
```
python
from fastapi import FastAPI, Request
import httpx

app = FastAPI()

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def gateway(path: str, request: Request):
    target_service = get_service_for_path(path)
    response = await httpx.request(
        method=request.method,
        url=f"{target_service}/{path}",
        headers=request.headers,
        content=await request.body()
    )
    return response.json()
```

## Benefits
- Simplified client code
- Service decoupling
- Centralized logic
- Protocol translation

## Challenges
- Additional network hop
- Single point of failure
- Configuration complexity

## Tools
- Kong, AWS API Gateway
- NGINX, Traefik
- Apigee
