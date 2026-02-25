# Pattern Catalog

## Overview
This catalog contains reusable solution patterns that have been validated through project implementation. Patterns are organized by category and can be referenced in Architecture Decision Records (ADRs).

## Architecture Patterns

### PATTERN-001: Microservices Communication
- **Category**: Architecture
- **Maturity**: Proven
- **Description**: Pattern for inter-service communication
- **Problem Solved**: Services need to communicate reliably
- **Solution**: Use message queues or API gateways
- **Technologies**: Kafka, RabbitMQ, AWS API Gateway, Kong

### PATTERN-002: Human-in-the-Loop
- **Category**: Governance
- **Maturity**: Proven
- **Description**: Pattern for human oversight of AI
- **Problem Solved**: AI decisions require human approval
- **Solution**: Queue decisions for human review before execution
- **Technologies**: FastAPI, PostgreSQL, Slack/Email

### PATTERN-003: Event-Driven Architecture
- **Category**: Architecture
- **Maturity**: Proven
- **Description**: Decouple services using events
- **Problem Solved**: Tight coupling between services
- **Solution**: Use event bus/message queue for async communication
- **Technologies**: Kafka, EventBridge, Pub/Sub

### PATTERN-004: API Gateway Pattern
- **Category**: Architecture
- **Maturity**: Proven
- **Description**: Central entry point for all clients
- **Problem Solved**: Multiple endpoints, auth, rate limiting
- **Solution**: Implement API Gateway for routing, auth, monitoring
- **Technologies**: Kong, AWS API Gateway, NGINX

## Security Patterns

### PATTERN-101: Zero Trust Network
- **Category**: Security
- **Maturity**: Emerging
- **Description**: Never trust, always verify
- **Problem Solved**: Traditional perimeter security is insufficient
- **Solution**: Implement identity-based access, micro-segmentation
- **Technologies**: Service Mesh, mTLS, Identity Providers

### PATTERN-102: Secrets Management
- **Category**: Security
- **Maturity**: Proven
- **Description**: Centralized secrets management
- **Problem Solved**: Hardcoded credentials, secrets sprawl
- **Solution**: Use dedicated secrets management system
- **Technologies**: HashiCorp Vault, AWS Secrets Manager, Azure Key Vault

## Integration Patterns

### PATTERN-201: Anti-Corruption Layer
- **Category**: Integration
- **Maturity**: Proven
- **Description**: Isolate legacy systems from new ones
- **Problem Solved**: Legacy systems pollute new architecture
- **Solution**: Implement ACL to translate between systems
- **Technologies**: API Gateway, Adapter Pattern

### PATTERN-202: Strangler Fig
- **Category**: Integration
- **Maturity**: Emerging
- **Description**: Incrementally migrate from legacy
- **Problem Solved**: Big bang migrations are risky
- **Solution**: Gradually replace pieces of the system
- **Technologies**: API Gateway, Feature Flags

## Governance Patterns

### PATTERN-301: Architecture Decision Record
- **Category**: Governance
- **Maturity**: Proven
- **Description**: Document architectural decisions
- **Problem Solved**: Lost context on why decisions were made
- **Solution**: Use ADR format to record decisions
- **Tools**: ADR Tools, Log4brains, Markdown

### PATTERN-302: Review Gate
- **Category**: Governance
- **Maturity**: Proven
- **Description**: Quality gates in deployment pipeline
- **Problem Solved**: Quality issues reaching production
- **Solution**: Implement automated gates in CI/CD
- **Tools**: SonarQube, Snyk,OWASP ZAP

## FinOps Patterns

### PATTERN-401: Cloud Cost Allocation
- **Category**: FinOps
- **Maturity**: Proven
- **Description**: Allocate cloud costs to teams/projects
- **Problem Solved**: No visibility into cloud spending
- **Solution**: Implement tagging, showback/chargeback
- **Tools**: CloudHealth, AWS Cost Explorer

### PATTERN-402: Reserved Instance Planning
- **Category**: FinOps
- **Maturity**: Proven
- **Description**: Optimize compute costs
- **Problem Solved**: On-demand pricing is expensive
- **Solution**: Use reserved instances/savings plans for steady workloads
- **Tools**: AWS Cost Explorer, Azure Cost Management

## Using Patterns

### In Architecture Decision Records
```
markdown
Decision: Use [Pattern Name] for [Use Case]
Status: Accepted
Context: [Problem description]
Consequences: [Benefits and tradeoffs]
References: PATTERN-XXX
```

### In Code Comments
```
python
# Ref: PATTERN-001 - Using message queue for async communication
```

## Contributing Patterns

To add a new pattern:
1. Document the pattern using the template
2. Submit for review via PR
3. Include validation evidence from project usage
4. Assign pattern ID (PATTERN-XXX)

## Pattern Metrics

- **Utilization Rate**: 40%+ of projects should reference patterns
- **Citation Tracking**: GitHub webhook tracks pattern references
- **Reuse Score**: Times pattern is reused across projects
