# Architecture Decision Records (ADR)

## What is an ADR?
An ADR is a document that captures an important architectural decision made along with its context and consequences.

## When to Create an ADR?
- Any significant technical decision
- Changes to system architecture
- New technology adoption
- Changes to data models
- Security decisions
- API design decisions

## ADR Format

```
# ADR 001: [Title]

## Status
[Proposed | Accepted | Deprecated | Superseded]

## Date
YYYY-MM-DD

## Context
[Describe the issue motivating this decision]

## Decision
[Describe the change being proposed/decided]

## Consequences
[Describe the resulting context]

## Alternatives Considered
[Describe alternative approaches]
```

## ADR Library

See `/human/knowledge/adr-library/` for examples:
- ADR 001: Use AWS for Cloud
- ADR 002: Adopt Microservices
- ADR 003: Adopt REST API Standards

## Best Practices

1. **One decision per ADR** - Keep it focused
2. **Use concise language** - Be clear and direct
3. **Include consequences** - Both positive and negative
4. **Link related ADRs** - Show dependencies
5. **Review regularly** - Update status as needed

## Tools

- ADR Tools
- Log4brains
- Markdown Any Decision Records ( GitHubMADR)
-/GitLab with templates
