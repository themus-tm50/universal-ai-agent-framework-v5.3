# ADR 005: Adopt AWS as Primary Cloud Provider

## Status
Accepted

## Date
2026-02-14

## Context
We need to select a primary cloud provider for our infrastructure.

## Decision
We have decided to adopt **AWS** as our primary cloud provider.

## Consequences

### Positive
- Largest market share
- Widest range of services
- Strong enterprise support
- Mature ecosystem
- Global presence

### Negative
- Complexity
- Vendor lock-in
- Cost management challenges
- Learning curve

## Alternatives Considered

### Microsoft Azure
- Good Windows integration
- Enterprise features
- Less mature than AWS

### Google Cloud Platform
- Strong in AI/ML
- Less enterprise services
- Smaller region coverage

## Implementation Plan

1. Set up AWS Organization
2. Configure IAM roles and policies
3. Set up landing zone
4. Deploy foundational services
5. Implement cost controls
6. Set up monitoring and logging

## Notes
- Use AWS Control Tower for governance
- Implement AWS Organizations SCPs
- Use AWS Config for compliance
- Enable CloudTrail for auditing
