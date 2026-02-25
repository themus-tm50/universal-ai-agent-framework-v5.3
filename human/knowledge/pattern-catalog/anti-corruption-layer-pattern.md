# Pattern: Anti-Corruption Layer

## Overview
The Anti-Corruption Layer pattern creates a protective barrier between different subsystems, preventing external systems from polluting the internal domain model.

## Problem
- Integrating with legacy systems
- Working with third-party APIs
- Migrating between systems

## Solution
- Create a translation layer
- Isolate external models
- Protect internal domain

## Implementation

### API Gateway Pattern
```
typescript
class LegacyCustomerAdapter implements CustomerPort {
  async getCustomer(id: string): Promise<Customer> {
    const legacyCustomer = await legacyAPI.getCustomer(id);
    return this.mapToDomain(legacyCustomer);
  }
  
  private mapToDomain(legacy: LegacyCustomer): Customer {
    return {
      id: legacy.customer_id,
      name: legacy.full_name,
      email: legacy.contact_email
    };
  }
}
```

## Benefits
- Domain isolation
- Flexibility to change
- Cleaner internal models
- Easier testing

## Best Practices
- Keep the layer thin
- Use adapters/ports
- Map to internal models
- Don't expose external models
