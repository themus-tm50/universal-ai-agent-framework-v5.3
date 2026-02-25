# ADR 001: Use AWS as Primary Cloud Provider

## Status
Accepted

## Date
2026-02-14

## Context
We need to select a cloud provider for our new cloud-native platform. The options considered were AWS, Azure, and Google Cloud Platform.

## Decision
We have decided to use **AWS** as our primary cloud provider.

## Consequences

### Positive
- Largest market share and ecosystem
- Widest range of services
- Mature tooling and documentation
- Strong enterprise support
- Extensive partner network
- Good compliance certifications (SOC2, ISO 27001, etc.)

### Negative
- Learning curve for team
- Vendor lock-in considerations
- Cost management complexity
- Region limitations in some areas

## Alternatives Considered

### Azure
- Good Microsoft integration
- Strong in enterprise Windows workloads
- Good hybrid cloud capabilities
- Less extensive service catalog

### Google Cloud
- Strong in data/ML
- Good Kubernetes support
- Smaller enterprise market share
- Less mature support

## Notes
- Multi-cloud strategy for non-critical services allowed
- Document migration path for vendor lock-in mitigation
- Review decision annually
