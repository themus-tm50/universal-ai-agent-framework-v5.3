# ADR 003: Adopt REST API Standards

## Status
Accepted

## Date
2026-02-14

## Context
We need to standardize our API design approach across all microservices to ensure consistency, developer experience, and maintainability.

## Decision
We have decided to adopt **RESTful API design** with the following standards:

### HTTP Methods
| Method | Usage |
|--------|-------|
| GET | Retrieve resources |
| POST | Create new resources |
| PUT | Full update (replace) |
| PATCH | Partial update |
| DELETE | Remove resources |

### Response Codes
| Code | Usage |
|------|-------|
| 200 | Success - GET, PUT, PATCH |
| 201 | Success - POST (created) |
| 204 | Success - DELETE (no content) |
| 400 | Bad Request - validation error |
| 401 | Unauthorized - missing/invalid auth |
| 403 | Forbidden - no permission |
| 404 | Not Found - resource doesn't exist |
| 500 | Server Error |

### URL Structure
```
/api/v1/{resource}
/api/v1/{resource}/{id}
/api/v1/{resource}/{id}/sub-resources
```

### Query Parameters
- `?page=1&limit=20` - Pagination
- `?sort=name` - Sorting
- `?filter=status:active` - Filtering
- `?fields=id,name` - Field selection

## Consequences

### Positive
- Industry standard
- Wide tool support
- Easy to understand
- Good caching support
- Stateless

### Negative
- Not ideal for complex queries
- Over-fetching/under-fetching
- Multiple round trips

## Alternatives Considered

### GraphQL
- Flexible queries
- Multiple resources in one request
- More complex to implement
- Learning curve

### gRPC
- High performance
- Schema-first
- Not browser-friendly
- Learning curve

## Notes
- Use OpenAPI/Swagger for documentation
- Version APIs in URL
- Use HATEOAS where appropriate
- Implement rate limiting
