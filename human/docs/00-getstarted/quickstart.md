# Quick Start Guide

## 5-Minute Setup

### 1. Create Project
```
bash
curl -X POST http://localhost:8081/v1/projects \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "projectName": "My First Project",
    "projectType": "software",
    "size": "medium",
    "impact": "high"
  }'
```

### 2. Get Mode Recommendation
```
bash
curl http://localhost:8081/v1/projects/PRJ-XXXX/mode-recommendation \
  -H "Authorization: Bearer <token>"
```

### 3. Run Discovery
```
bash
curl -X POST http://localhost:8081/v1/projects/PRJ-XXXX/discovery \
  -H "Authorization: Bearer <token>" \
  -d '["technical", "security", "business"]'
```

### 4. Check Phases
```
bash
curl http://localhost:8081/v1/projects/PRJ-XXXX/phases \
  -H "Authorization: Bearer <token>"
```

### 5. View Dashboard
```
bash
curl http://localhost:8081/v1/dashboard/stats \
  -H "Authorization: Bearer <token>"
```

---

## Next Steps

1. Read the Phase Overview
2. Understand the Modes
3. Explore Discovery Dimensions
4. Set up Governance

---

## Support

- Email: support@example.com
- Documentation: /docs
- Slack: #governance
