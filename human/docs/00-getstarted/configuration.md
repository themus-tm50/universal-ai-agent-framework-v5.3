# Configuration Guide

## Environment Variables

### Required Variables
```
bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/governance

# Security
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256

# API
API_HOST=0.0.0.0
API_PORT=8081

# Logging
LOG_LEVEL=INFO
```

### Optional Variables
```
bash
# Redis (for caching)
REDIS_URL=redis://localhost:6379

# External Services
JIRA_URL=https://your-domain.atlassian.net
SLACK_WEBHOOK_URL=https://hooks.slack.com/...

# Feature Flags
ENABLE_AI_ASSISTANT=true
ENABLE_AUTO_DOCS=true
```

---

## Configuration Files

### settings.json
```
json
{
  "api": {
    "host": "0.0.0.0",
    "port": 8081,
    "cors_origins": ["https://example.com"]
  },
  "database": {
    "pool_min": 5,
    "pool_max": 20
  },
  "security": {
    "token_expiry_minutes": 60,
    "refresh_token_expiry_days": 7
  },
  "features": {
    "ai_assistant": true,
    "auto_docs": true,
    "pattern_registry": true
  }
}
```

---

## Database Setup

### PostgreSQL
```bash
# Create database
createdb governance

# Run migrations
psql -d governance -f database/schema-v8.1.sql

# Run seed data
psql -d governance -f database/seed.sql
```

### Environment-Specific Config

| Environment | Database | Features |
|-------------|----------|----------|
| Development | localhost | All enabled |
| Staging | staging-db | All enabled |
| Production | prod-db | Secure settings |
