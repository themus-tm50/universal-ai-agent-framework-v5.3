# Pattern: Database Sharding

## Overview
Database sharding splits data across multiple databases to improve scalability and performance.

## Types of Sharding

### 1. Horizontal Sharding
- Split rows across tables
- Same schema, different data
- Range-based or hash-based

### 2. Vertical Sharding
- Split columns across tables
- Different schemas
- Based on access patterns

## Sharding Keys

### Choosing a Shard Key
- High cardinality
- Even distribution
- Common query pattern aligned

### Examples
- User ID for user-centric apps
- Region for geo-distributed apps
- Time for time-series data

## Implementation

### Application-Level
```
# Route to correct shard
def get_shard(user_id):
    shard_id = hash(user_id) % num_shards
    return get_db_connection(shard_id)
```

### Database Support
- PostgreSQL: FDW, Citus
- MySQL: Vitess
- MongoDB: Native sharding

## Challenges
- Cross-shard queries
- Rebalancing
- Transaction complexity
- Reporting/analytics
