# Secrets Management

## Overview
Centralized management of sensitive credentials, API keys, passwords, and certificates.

## Best Practices

### 1. Never Store in Code
- No hardcoded secrets
- No secrets in config files
- No secrets in version control

### 2. Use Secrets Management
- HashiCorp Vault
- AWS Secrets Manager
- Azure Key Vault
- GCP Secret Manager

### 3. Rotation
- Automatic rotation
- Short-lived tokens
- Regular key changes

### 4. Access Control
- Least privilege
- Audit logs
- Multi-factor authentication

## Implementation

### Environment Variables
```
# .env file (add to .gitignore)
DATABASE_PASSWORD= Vault reference in code
API_KEY={{vault:secret/data#api-key}}
```

### Code Example
```
python
import hvac

client = hvac.Client(url='https://vault.example.com')
secret = client.secrets.kv.v2.read_secret_version(
    path='database/credentials'
)
```

## Monitoring
- Access alerts
- Usage analytics
- Anomaly detection
