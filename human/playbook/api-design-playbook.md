# API Design Playbook

## Overview
Guidelines for designing RESTful APIs that are consistent, maintainable, and user-friendly.

## Design Principles

### 1. Resource-Oriented
- Use nouns, not verbs
- Plural for collections
- Hierarchical URLs

### 2. Consistent Naming
- kebab-case for URLs
- camelCase for JSON
- Snake_case for databases

### 3. Proper HTTP Methods
| Method | Usage |
|--------|-------|
| GET | Retrieve resources |
| POST | Create resources |
| PUT | Replace resources |
| PATCH | Partial update |
| DELETE | Remove resources |

## Response Formats

### Success Response
```
json
{
  "data": { },
  "meta": {
    "page": 1,
    "total": 100
  }
}
```

### Error Response
```
json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": []
  }
}
```

## Status Codes
- 200: OK
- 201: Created
- 204: No Content
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Internal Error

## Best Practices
- Version your APIs
- Pagination for lists
- Filtering and sorting
- Field selection
- Rate limiting headers
- Consistent error messages
