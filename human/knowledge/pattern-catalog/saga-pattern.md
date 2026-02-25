# Pattern: Saga Pattern

**ID:** PATTERN-2026-001  
**Category:** Architecture  
**Type:** Distributed Transaction

## Overview
The Saga pattern manages distributed transactions across multiple services by breaking them into a sequence of local transactions. Each local transaction updates the database and publishes an event or message to trigger the next step.

## Problem
How to maintain data consistency across multiple services without using distributed transactions (2PC)?

## Solution
Implement choreography-based or orchestration-based sagas:

### Choreography
Each service publishes events and listens for events from other services.

### Orchestration
A central orchestrator tells participants what to do.

## When to Use
- Multiple microservices needing atomic operations
- Long-running business processes
- When 2PC is not available
- Event-driven architectures

## Example: Order Processing

```
┌─────────┐    ┌───────────┐    ┌───────────┐    ┌───────────┐
│  Order  │───▶│  Payment  │───▶│ ventory   │───▶│ Shipping  │
│ Service │    │  Service  │    │  Service  │    │  Service  │
└─────────┘    └───────────┘    └───────────┘    └───────────┘
     │              │                │                │
     ▼              ▼                ▼                ▼
  Create         Charge          Reserve          Ship
  Order          Payment         Stock            Order
```

## Compensation Actions
Each step must have a compensating action to undo:

| Action | Compensation |
|--------|--------------|
| Create Order | Cancel Order |
| Charge Payment | Refund Payment |
| Reserve Stock | Release Stock |
| Ship Order | Cancel Shipment |

## Implementation

### Choreography Example
```
python
# Order Service
def create_order(order_data):
    order = Order(status="PENDING")
    db.save(order)
    event_bus.publish("OrderCreated", {"order_id": order.id})
    
def handle_order_created(event):
    # Compensation for order
    order = db.get(event.order_id)
    order.status = "CANCELLED"
    db.save(order)
```

### Orchestration Example
```
python
class OrderOrchestrator:
    def create_order(self, order_data):
        try:
            order = self.order_service.create(order_data)
            self.payment_service.charge(order.id, order.amount)
            self.inventory_service.reserve(order.items)
            self.shipping_service.ship(order.id)
        except Exception as e:
            self.compensate(order.id)
    
    def compensate(self, order_id):
        self.shipping_service.cancel(order_id)
        self.inventory_service.release(order_id)
        self.payment_service.refund(order_id)
        self.order_service.cancel(order_id)
```

## Benefits
- No distributed locks
- Better performance
- Event-driven
- Loose coupling

## Drawbacks
- Complexity in compensation
- Eventual consistency
- Harder to debug
- Requires idempotency

## Best Practices
1. Keep transactions short
2. Implement idempotency
3. Log all steps
4. Have clear compensation logic
5. Use retry with limits
6. Consider timeout handling

## Related Patterns
- Event Sourcing
- CQRS
- Circuit Breaker
- Retry Pattern
