# API Documentation Template

## Overview
This template provides a standard format for documenting APIs in the Universal Enterprise AI Architect v8.1 framework.

---

## API Information

| Field | Value |
|-------|-------|
| API Name | [API Name] |
| Version | 1.0.0 |
| Base URL | https://api.example.com/v1 |
| Owner | [Team/Person] |
| Support | support@example.com |

---

## Authentication

### Bearer Token
```
Authorization: Bearer <token>
```

### Scopes
- `read:data` - Read data
- `write:data` - Write data
- `admin:data` - Admin access

---

## Endpoints

### Get Resource

**GET** `/resources/{id}`

#### Parameters
| Name | In | Type | Required | Description |
|------|-----|------|----------|-------------|
| id | path | string | Yes | Resource ID |
| include | query | string | No | Related resources to include |

#### Response 200
```
json
{
  "id": "123",
  "name": "Resource Name",
  "created_at": "2026-02-14T00:00:00Z"
}
```

#### Response 404
```
json
{
  "error": "Not Found",
  "message": "Resource not found"
}
```

---

### Create Resource

**POST** `/resources`

#### Request Body
```
json
{
  "name": "New Resource",
  "description": "Resource description"
}
```

#### Response 201
```
json
{
  "id": "124",
  "name": "New Resource",
  "created_at": "2026-02-14T00:00:00Z"
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Internal Server Error |

---

## Rate Limiting

- **Limit**: 1000 requests per minute
- **Headers**: X-RateLimit-Limit, X-RateLimit-Remaining

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-02-14 | Initial release |
