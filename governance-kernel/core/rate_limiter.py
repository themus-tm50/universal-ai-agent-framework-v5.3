"""
Enterprise Rate Limiter
Version: 5.3.1
Author: Surasak Srisa-ard

Features:
- Three enterprise-grade rate limiting algorithms:
  * Token Bucket (smooth traffic)
  * Sliding Window (accurate counting)
  * Fixed Window (simple & efficient)
- Policy-based configuration
- Dynamic adjustment based on user role
- Real-time monitoring and alerting
- Compliance with enterprise security policies
- Integration with Policy Engine for dynamic thresholds

All rate limiting decisions are logged for audit and compliance purposes.
"""
import time
import asyncio
from typing import Dict, Optional, Callable, Any, Tuple, List
from enum import Enum
from collections import deque, defaultdict
from datetime import datetime, timedelta

from redis.asyncio import Redis
from redis.exceptions import RedisError
import aiokafka

from .policy_engine import PolicyEngine, EnforcementDecision
from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger

class RateLimitAlgorithm(Enum):
    TOKEN_BUCKET = "token_bucket"
    SLIDING_WINDOW = "sliding_window"
    FIXED_WINDOW = "fixed_window"

class RateLimitPolicy:
    """Rate limit policy definition"""
    def __init__(self,
                 limit: int,
                 window_seconds: int,
                 algorithm: RateLimitAlgorithm = RateLimitAlgorithm.SLIDING_WINDOW,
                 burst_capacity: Optional[int] = None,
                 priority: int = 1):
        self.limit = limit
        self.window_seconds = window_seconds
        self.algorithm = algorithm
        self.burst_capacity = burst_capacity or limit
        self.priority = priority

class RateLimitResult:
    """Result of a rate limit check"""
    def __init__(self,
                 allowed: bool,
                 remaining: int,
                 reset: int,
                 retry_after: Optional[int] = None,
                 policy: Optional[RateLimitPolicy] = None):
        self.allowed = allowed
        self.remaining = remaining
        self.reset = reset
        self.retry_after = retry_after
        self.policy = policy

class RateLimiter:
    """Base rate limiter interface"""
    def __init__(self, policy: RateLimitPolicy, audit_logger: AuditLogger):
        self.policy = policy
        self.audit_logger = audit_logger
        self.total_requests = 0
        self.blocked_requests = 0
    
    async def check(self, key: str) -> RateLimitResult:
        """Check if request should be allowed"""
        raise NotImplementedError
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get rate limiter metrics"""
        return {
            "total_requests": self.total_requests,
            "blocked_requests": self.blocked_requests,
            "allowed_rate": 1 - (self.blocked_requests / max(1, self.total_requests))
        }

class TokenBucketRateLimiter(RateLimiter):
    """Token bucket rate limiter implementation"""
    def __init__(self, policy: RateLimitPolicy, audit_logger: AuditLogger):
        super().__init__(policy, audit_logger)
        self.tokens = defaultdict(lambda: self.policy.burst_capacity)
        self.last_refill = defaultdict(float)
    
    async def check(self, key: str) -> RateLimitResult:
        """Check if request should be allowed using token bucket algorithm"""
        self.total_requests += 1
        current_time = time.time()
        
        # Refill tokens
        last = self.last_refill[key]
        tokens_to_add = (current_time - last) * (self.policy.burst_capacity / self.policy.window_seconds)
        self.tokens[key] = min(self.policy.burst_capacity, self.tokens[key] + tokens_to_add)
        self.last_refill[key] = current_time
        
        # Check if request can be served
        if self.tokens[key] >= 1:
            self.tokens[key] -= 1
            remaining = int(self.tokens[key])
            reset = int(self.last_refill[key] + self.policy.window_seconds - current_time)
            return RateLimitResult(
                allowed=True,
                remaining=remaining,
                reset=reset,
                policy=self.policy
            )
        
        # Request denied
        self.blocked_requests += 1
        retry_after = int(self.policy.window_seconds - (current_time - self.last_refill[key]))
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="rate_limiter",
            action="request_blocked",
            action_category="SECURITY",
            resource_type="api_request",
            resource_id=key,
            after_state={
                "reason": "rate_limit_exceeded",
                "policy": self.policy.__dict__,
                "retry_after": retry_after
            }
        )
        return RateLimitResult(
            allowed=False,
            remaining=0,
            reset=int(self.policy.window_seconds),
            retry_after=retry_after,
            policy=self.policy
        )

class SlidingWindowRateLimiter(RateLimiter):
    """Sliding window rate limiter implementation"""
    def __init__(self, policy: RateLimitPolicy, audit_logger: AuditLogger):
        super().__init__(policy, audit_logger)
        self.requests = defaultdict(deque)
    
    async def check(self, key: str) -> RateLimitResult:
        """Check if request should be allowed using sliding window algorithm"""
        self.total_requests += 1
        now = time.time()
        window_start = now - self.policy.window_seconds
        
        # Clean up old requests
        while self.requests[key] and self.requests[key][0] < window_start:
            self.requests[key].popleft()
        
        # Check if limit exceeded
        if len(self.requests[key]) < self.policy.limit:
            self.requests[key].append(now)
            remaining = self.policy.limit - len(self.requests[key])
            reset = int(window_start + self.policy.window_seconds - now)
            return RateLimitResult(
                allowed=True,
                remaining=remaining,
                reset=reset,
                policy=self.policy
            )
        
        # Request denied
        self.blocked_requests += 1
        retry_after = int(window_start + self.policy.window_seconds - now)
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="rate_limiter",
            action="request_blocked",
            action_category="SECURITY",
            resource_type="api_request",
            resource_id=key,
            after_state={
                "reason": "rate_limit_exceeded",
                "policy": self.policy.__dict__,
                "retry_after": retry_after
            }
        )
        return RateLimitResult(
            allowed=False,
            remaining=0,
            reset=int(self.policy.window_seconds),
            retry_after=retry_after,
            policy=self.policy
        )

class FixedWindowRateLimiter(RateLimiter):
    """Fixed window rate limiter implementation"""
    def __init__(self, policy: RateLimitAlgorithm, audit_logger: AuditLogger):
        super().__init__(policy, audit_logger)
        self.counts = defaultdict(int)
        self.window_start = defaultdict(float)
    
    async def check(self, key: str) -> RateLimitResult:
        """Check if request should be allowed using fixed window algorithm"""
        self.total_requests += 1
        now = time.time()
        
        # Reset window if needed
        if now - self.window_start[key] > self.policy.window_seconds:
            self.counts[key] = 0
            self.window_start[key] = now
        
        # Check if limit exceeded
        if self.counts[key] < self.policy.limit:
            self.counts[key] += 1
            remaining = self.policy.limit - self.counts[key]
            reset = int(self.window_start[key] + self.policy.window_seconds - now)
            return RateLimitResult(
                allowed=True,
                remaining=remaining,
                reset=reset,
                policy=self.policy
            )
        
        # Request denied
        self.blocked_requests += 1
        retry_after = int(self.window_start[key] + self.policy.window_seconds - now)
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="rate_limiter",
            action="request_blocked",
            action_category="SECURITY",
            resource_type="api_request",
            resource_id=key,
            after_state={
                "reason": "rate_limit_exceeded",
                "policy": self.policy.__dict__,
                "retry_after": retry_after
            }
        )
        return RateLimitResult(
            allowed=False,
            remaining=0,
            reset=int(self.policy.window_seconds),
            retry_after=retry_after,
            policy=self.policy
        )

class RedisTokenBucketRateLimiter(RateLimiter):
    """Redis-backed token bucket rate limiter"""
    def __init__(self,
                 policy: RateLimitPolicy,
                 redis: Redis,
                 audit_logger: AuditLogger):
        super().__init__(policy, audit_logger)
        self.redis = redis
        self.key_prefix = "rl:tb:"
    
    async def check(self, key: str) -> RateLimitResult:
        """Check rate limit using Redis token bucket algorithm"""
        self.total_requests += 1
        full_key = f"{self.key_prefix}{key}"
        current_time = time.time()
        
        try:
            # Use Redis pipeline for atomic operations
            async with self.redis.pipeline() as pipe:
                # Get current token count and last refill time
                await pipe.hget(full_key, "tokens")
                await pipe.hget(full_key, "last_refill")
                results = await pipe.execute()
                
                tokens = float(results[0]) if results[0] else self.policy.burst_capacity
                last_refill = float(results[1]) if results[1] else current_time
                
                # Calculate new tokens
                tokens_to_add = (current_time - last_refill) * (self.policy.burst_capacity / self.policy.window_seconds)
                new_tokens = min(self.policy.burst_capacity, tokens + tokens_to_add)
                
                # Check if request can be served
                if new_tokens >= 1:
                    # Deduct token and update
                    new_tokens -= 1
                    await self.redis.hset(
                        full_key,
                        mapping={
                            "tokens": new_tokens,
                            "last_refill": current_time
                        }
                    )
                    await self.redis.expire(full_key, self.policy.window_seconds * 2)
                    
                    remaining = int(new_tokens)
                    reset = int(self.policy.window_seconds - (current_time - last_refill))
                    return RateLimitResult(
                        allowed=True,
                        remaining=remaining,
                        reset=reset,
                        policy=self.policy
                    )
                
                # Request denied
                self.blocked_requests += 1
                retry_after = int(self.policy.window_seconds - (current_time - last_refill))
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="rate_limiter",
                    action="request_blocked",
                    action_category="SECURITY",
                    resource_type="api_request",
                    resource_id=key,
                    after_state={
                        "reason": "rate_limit_exceeded",
                        "policy": self.policy.__dict__,
                        "retry_after": retry_after
                    }
                )
                return RateLimitResult(
                    allowed=False,
                    remaining=0,
                    reset=int(self.policy.window_seconds),
                    retry_after=retry_after,
                    policy=self.policy
                )
                
        except RedisError as e:
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="rate_limiter",
                action="redis_error",
                action_category="SYSTEM",
                resource_type="redis",
                resource_id="rate_limit",
                after_state={
                    "error": str(e),
                    "key": key
                }
            )
            # Fallback to in-memory limiter if Redis fails
            fallback = TokenBucketRateLimiter(self.policy, self.audit_logger)
            return await fallback.check(key)

class RedisSlidingWindowRateLimiter(RateLimiter):
    """Redis-backed sliding window rate limiter"""
    def __init__(self,
                 policy: RateLimitPolicy,
                 redis: Redis,
                 audit_logger: AuditLogger):
        super().__init__(policy, audit_logger)
        self.redis = redis
        self.key_prefix = "rl:sw:"
        self.window_key = "requests"
    
    async def check(self, key: str) -> RateLimitResult:
        """Check rate limit using Redis sliding window algorithm"""
        self.total_requests += 1
        full_key = f"{self.key_prefix}{key}"
        current_time = int(time.time() * 1000)  # Milliseconds
        window_start = current_time - (self.policy.window_seconds * 1000)
        
        try:
            # Use Redis pipeline
            async with self.redis.pipeline() as pipe:
                # Add current request timestamp to sorted set
                await pipe.zadd(full_key, {str(current_time): current_time})
                # Remove old requests
                await pipe.zremrangebyscore(full_key, 0, window_start)
                # Get current request count
                await pipe.zcard(full_key)
                results = await pipe.execute()
                
                # Results: [zadd_result, zrem_result, zcard_result]
                count = results[2]
                
                if count <= self.policy.limit:
                    remaining = self.policy.limit - count
                    reset = int((window_start + (self.policy.window_seconds * 1000) - current_time) / 1000)
                    return RateLimitResult(
                        allowed=True,
                        remaining=remaining,
                        reset=reset,
                        policy=self.policy
                    )
                
                # Request denied
                self.blocked_requests += 1
                retry_after = int((window_start + (self.policy.window_seconds * 1000) - current_time) / 1000)
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="rate_limiter",
                    action="request_blocked",
                    action_category="SECURITY",
                    resource_type="api_request",
                    resource_id=key,
                    after_state={
                        "reason": "rate_limit_exceeded",
                        "policy": self.policy.__dict__,
                        "retry_after": retry_after
                    }
                )
                return RateLimitResult(
                    allowed=False,
                    remaining=0,
                    reset=int(self.policy.window_seconds),
                    retry_after=retry_after,
                    policy=self.policy
                )
                
        except RedisError as e:
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="rate_limiter",
                action="redis_error",
                action_category="SYSTEM",
                resource_type="redis",
                resource_id="rate_limit",
                after_state={
                    "error": str(e),
                    "key": key
                }
            )
            # Fallback to in-memory limiter
            fallback = SlidingWindowRateLimiter(self.policy, self.audit_logger)
            return await fallback.check(key)

class EnterpriseRateLimiter:
    """Enterprise rate limiting service with policy integration"""
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 redis: Optional[Redis] = None):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.redis = redis
        self.limiters = {}
        self.user_policies = {}
        self.kafka_producer = None
        self._load_policies()
    
    def _load_policies(self):
        """Load rate limiting policies from registry"""
        rate_limit_policies = self.policy_registry.get_policy("policies.rate_limits", [])
        
        for policy_config in rate_limit_policies:
            resource = policy_config["resource"]
            algorithm = RateLimitAlgorithm[policy_config["algorithm"].upper()]
            policy = RateLimitPolicy(
                limit=policy_config["limit"],
                window_seconds=policy_config["window_seconds"],
                algorithm=algorithm,
                burst_capacity=policy_config.get("burst_capacity"),
                priority=policy_config.get("priority", 1)
            )
            
            # Create appropriate limiter
            if self.redis and policy_config.get("use_redis", True):
                if algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
                    limiter = RedisTokenBucketRateLimiter(policy, self.redis, self.audit_logger)
                elif algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
                    limiter = RedisSlidingWindowRateLimiter(policy, self.redis, self.audit_logger)
                else:
                    # Fixed window not implemented for Redis yet
                    limiter = TokenBucketRateLimiter(policy, self.audit_logger)
            else:
                if algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
                    limiter = TokenBucketRateLimiter(policy, self.audit_logger)
                elif algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
                    limiter = SlidingWindowRateLimiter(policy, self.audit_logger)
                else:
                    limiter = FixedWindowRateLimiter(policy, self.audit_logger)
            
            self.limiters[resource] = limiter
    
    async def _get_user_policy(self, user_id: str) -> RateLimitPolicy:
        """Get rate limit policy for specific user"""
        if user_id in self.user_policies:
            return self.user_policies[user_id]
        
        # Check policy registry for user-specific policies
        user_policies = self.policy_registry.get_policy("policies.user_rate_limits", {})
        user_policy = user_policies.get(user_id)
        
        if user_policy:
            policy = RateLimitPolicy(
                limit=user_policy["limit"],
                window_seconds=user_policy["window_seconds"],
                algorithm=RateLimitAlgorithm[user_policy["algorithm"].upper()],
                burst_capacity=user_policy.get("burst_capacity"),
                priority=user_policy.get("priority", 1)
            )
            self.user_policies[user_id] = policy
            return policy
        
        # Default to global policy
        global_policy = self.policy_registry.get_policy("policies.rate_limits.global", {})
        if global_policy:
            return RateLimitPolicy(
                limit=global_policy["limit"],
                window_seconds=global_policy["window_seconds"],
                algorithm=RateLimitAlgorithm[global_policy["algorithm"].upper()],
                burst_capacity=global_policy.get("burst_capacity"),
                priority=global_policy.get("priority", 1)
            )
        
        # Fallback to default
        return RateLimitPolicy(
            limit=100,
            window_seconds=60,
            algorithm=RateLimitAlgorithm.SLIDING_WINDOW
        )
    
    async def check(self, 
                   resource: str, 
                   key: str, 
                   user_id: Optional[str] = None) -> RateLimitResult:
        """
        Check if request should be allowed
        
        Args:
            resource: Resource being accessed (e.g., "api/v1/design")
            key: Identifier for rate limiting (e.g., IP address or user ID)
            user_id: Optional user ID for personalized rate limits
        
        Returns:
            RateLimitResult with allowance decision
        """
        # First check policy engine for overrides
        if user_id:
            context = {
                "actor_type": "HUMAN" if not user_id.startswith("agent_") else "AI_AGENT",
                "actor_id": user_id,
                "action": "rate_limit_check",
                "resource_type": "api_request",
                "resource_id": resource,
                "environment": {"stage": "production" if self.policy_registry.is_production() else "staging"}
            }
            
            decision = self.policy_registry.policy_engine.evaluate(context)
            if decision == EnforcementDecision.DENY:
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="rate_limiter",
                    action="policy_override",
                    action_category="SECURITY",
                    resource_type="rate_limit",
                    resource_id=resource,
                    after_state={
                        "reason": "policy_engine_override",
                        "user_id": user_id
                    }
                )
                return RateLimitResult(
                    allowed=False,
                    remaining=0,
                    reset=3600,  # Block for 1 hour
                    retry_after=3600
                )
        
        # Get appropriate limiter for resource
        limiter = self.limiters.get(resource)
        if not limiter:
            # Check if there's a wildcard match
            for pattern, l in self.limiters.items():
                if pattern.endswith("*") and resource.startswith(pattern[:-1]):
                    limiter = l
                    break
        
        if not limiter:
            # Use default limiter if none found
            default_policy = RateLimitPolicy(
                limit=100,
                window_seconds=60,
                algorithm=RateLimitAlgorithm.SLIDING_WINDOW
            )
            limiter = SlidingWindowRateLimiter(default_policy, self.audit_logger)
            self.limiters[resource] = limiter
        
        # Check rate limit
        result = await limiter.check(key)
        
        # If blocked, check if user has higher limit
        if not result.allowed and user_id:
            user_policy = await self._get_user_policy(user_id)
            if user_policy.limit > limiter.policy.limit:
                # Create temporary limiter with user's policy
                if user_policy.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
                    user_limiter = TokenBucketRateLimiter(user_policy, self.audit_logger)
                elif user_policy.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
                    user_limiter = SlidingWindowRateLimiter(user_policy, self.audit_logger)
                else:
                    user_limiter = FixedWindowRateLimiter(user_policy, self.audit_logger)
                
                result = await user_limiter.check(key)
                if result.allowed:
                    # Update the main limiter to reflect user's policy
                    self.limiters[resource] = user_limiter
        
        # Log rate limit decision
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="rate_limiter",
            action="rate_limit_check",
            action_category="SECURITY",
            resource_type="api_request",
            resource_id=resource,
            after_state={
                "key": key,
                "user_id": user_id,
                "allowed": result.allowed,
                "remaining": result.remaining,
                "reset": result.reset
            }
        )
        
        return result
    
    async def start_kafka_monitoring(self, bootstrap_servers: str):
        """Start Kafka monitoring for rate limit metrics"""
        self.kafka_producer = aiokafka.AIOKafkaProducer(
            bootstrap_servers=bootstrap_servers
        )
        await self.kafka_producer.start()
        
        # Start background task to send metrics
        asyncio.create_task(self._send_metrics_loop())
    
    async def _send_metrics_loop(self):
        """Send rate limit metrics to Kafka"""
        while True:
            try:
                metrics = self.get_metrics()
                message = {
                    "timestamp": datetime.utcnow().isoformat(),
                    "metrics": metrics
                }
                
                await self.kafka_producer.send(
                    "rate-limit-metrics",
                    json.dumps(message).encode()
                )
                
                await asyncio.sleep(60)  # Send metrics every minute
            except Exception as e:
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="rate_limiter",
                    action="metrics_error",
                    action_category="SYSTEM",
                    resource_type="kafka",
                    resource_id="rate-limit-metrics",
                    after_state={"error": str(e)}
                )
                await asyncio.sleep(10)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get metrics for all limiters"""
        metrics = {
            "total_requests": 0,
            "blocked_requests": 0,
            "limiters": {}
        }
        
        for resource, limiter in self.limiters.items():
            limiter_metrics = limiter.get_metrics()
            metrics["total_requests"] += limiter_metrics["total_requests"]
            metrics["blocked_requests"] += limiter_metrics["blocked_requests"]
            metrics["limiters"][resource] = limiter_metrics
        
        metrics["allowed_rate"] = 1 - (metrics["blocked_requests"] / max(1, metrics["total_requests"]))
        return metrics

# Export rate limiting components
__all__ = [
    'RateLimitAlgorithm',
    'RateLimitPolicy',
    'RateLimitResult',
    'RateLimiter',
    'TokenBucketRateLimiter',
    'SlidingWindowRateLimiter',
    'FixedWindowRateLimiter',
    'RedisTokenBucketRateLimiter',
    'RedisSlidingWindowRateLimiter',
    'EnterpriseRateLimiter'
]
