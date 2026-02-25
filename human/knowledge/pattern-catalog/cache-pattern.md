# Pattern: Cache Pattern

## Overview
Caching improves performance by storing frequently accessed data in fast storage.

## Cache Strategies

### 1. Cache-Aside
- Application checks cache first
- Load from database if miss
- Store in cache for next request

### 2. Write-Through
- Write to cache and database
- Always in sync

### 3. Write-Behind
- Write to cache
- Async write to database
- High performance, risk of data loss

## Implementation

### Redis Cache
```
python
async def get_user(user_id):
    cache_key = f"user:{user_id}"
    user = await redis.get(cache_key)
    
    if user:
        return json.loads(user)
    
    user = await db.get_user(user_id)
    await redis.setex(cache_key, 3600, json.dumps(user))
    return user
```

## Cache Invalidation
- TTL-based
- Event-based
- Manual invalidation

## Best Practices
- Set appropriate TTL
- Handle cache misses
- Monitor cache hit rate
- Plan for cache failure
