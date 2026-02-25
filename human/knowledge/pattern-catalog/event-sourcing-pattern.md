# Pattern: Event Sourcing

**ID:** PATTERN-2026-003  
**Category:** Architecture  
**Type:** Data Pattern

## Overview
Event Sourcing is a pattern where state changes are stored as a sequence of events, rather than storing just the current state.

## Problem
How to maintain a complete audit trail and enable temporal queries?

## Solution
Store all state changes as a sequence of events:

```
┌──────────┐    ┌────────────┐    ┌──────────────┐
│ Command  │───▶│   Event    │───▶│    Event     │
│          │    │  Handler   │    │    Store     │
└──────────┘    └────────────┘    └──────────────┘
                                           │
                                           ▼
                                    ┌──────────────┐
                                    │   Projector  │
                                    │  (Materialized│
                                    │    Views)    │
                                    └──────────────┘
```

## Example

```
python
# Events
class AccountCreated(Event):
    def __init__(self, account_id, owner):
        self.account_id = account_id
        self.owner = owner

class MoneyDeposited(Event):
    def __init__(self, account_id, amount):
        self.account_id = account_id
        self.amount = amount

class MoneyWithdrawn(Event):
    def __init__(self, account_id, amount):
        self.account_id = account_id
        self.amount = amount

# Event Store
class EventStore:
    def __init__(self):
        self.events = []
    
    def append(self, event):
        self.events.append(event)
    
    def get_events(self, aggregate_id):
        return [e for e in self.events if e.aggregate_id == aggregate_id]
```

## Benefits
- Complete audit trail
- Temporal queries
- Event replay
- Performance at scale
- Loose coupling

## Drawbacks
- Complexity
- Event schema evolution
- eventual consistency
- Storage requirements

## When to Use
- Audit requirements
- Complex business rules
- Temporal queries
- Event-driven systems
- Rebuilding state

## Related Patterns
- CQRS
- Saga Pattern
- Materialized View
- Event Store
