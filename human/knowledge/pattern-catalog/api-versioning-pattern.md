# Pattern: API Versioning

## Overview
API versioning manages changes to APIs while maintaining backward compatibility.

## Versioning Strategies

### 1. URL Path
```
GET /api/v1/users
GET /api/v2/users
```

### 2. Header
```
Accept: application/vnd.api+json;version=1
```

### 3. Query Parameter
```
GET /api/users?version=1
```

## Best Practices

### Versioning Rules
- Always version APIs
- Support multiple versions
- Deprecation timeline
- Document changes clearly

### Version Lifecycle
- New: Active development
- Supported: Bug fixes only
- Deprecated: No new features
- Retired: No longer available

## Implementation

### Flask
```
python
@app.route('/api/v1/resource')
def get_resource_v1():
    return {'version': '1.0'}

@app.route('/api/v2/resource')
def get_resource_v2():
    return {'version': '2.0', 'data': []}
```

## Deprecation Policy
- Announce deprecation 6 months ahead
- Provide migration guide
- Monitor usage
- Remove when usage < 5%
