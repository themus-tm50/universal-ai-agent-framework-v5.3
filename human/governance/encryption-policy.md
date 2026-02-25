# Encryption Policy

## Purpose
Ensure all sensitive data is properly encrypted both at rest and in transit.

## Scope
All data storage, transmission, and processing within the organization.

## Data Classification

| Level | Description | Encryption |
|-------|-------------|------------|
| Public | No sensitive data | Optional |
| Internal | Business data | At rest |
| Confidential | Sensitive business | At rest + Transit |
| Restricted | Personal/Sensitive | At rest + Transit + Key mgmt |

## Encryption Standards

### Data at Rest
- AES-256 for database encryption
- TLS 1.3 for file storage
- Customer-managed keys for sensitive data

### Data in Transit
- TLS 1.2 minimum
- TLS 1.3 preferred
- Certificate pinning for mobile apps

### Key Management
- HSM for key storage
- Annual key rotation
- Multi-signature for critical keys

## Implementation
- Database Transparent Data Encryption (TDE)
- Application-level encryption for sensitive fields
- Disk encryption for all servers

## Compliance
- PCI-DSS: Required for cardholder data
- PDPA: Required for personal data
- GDPR: Required for personal data

## Review
This policy is reviewed annually.
