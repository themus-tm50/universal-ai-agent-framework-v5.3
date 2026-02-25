# Pattern: Database Replication

## Overview
Database replication involves copying data from one database to another for redundancy and performance.

## Types

### 1. Master-Slave Replication
- One master, multiple slaves
- Writes go to master
- Reads can go to slaves
- Simple to implement

### 2. Master-Master Replication
- Multiple masters
- Bidirectional replication
- Complex conflict resolution
- Higher availability

### 3. Multi-Active
- All nodes can accept writes
- Geographic distribution
- Strong consistency needed

## Implementation

### PostgreSQL Streaming Replication
```
conf
# Master configuration
wal_level = replica
max_wal_senders = 3
wal_keep_segments = 8

# Slave configuration
primary_conninfo = 'host=master port=5432'
```

## Best Practices
- Monitor replication lag
- Plan for failover
- Test recovery procedures
- Consider consistency vs. availability
