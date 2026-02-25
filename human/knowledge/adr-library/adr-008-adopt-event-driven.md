# ADR 008: Adopt Event-Driven Architecture

## Status
Accepted

## Date
2026-02-14

## Context
We need to decouple services and enable real-time processing for better scalability and responsiveness.

## Decision
We will implement an event-driven architecture using Apache Kafka for event streaming.

## Consequences

### Positive
- Loose coupling between services
- Real-time event processing
- Better scalability
- Event replay capability

### Negative
- Complexity in event ordering
- Eventual consistency
- Debugging challenges

## Alternatives Considered
- Direct API calls
- Message queues (RabbitMQ)
- Batch processing
