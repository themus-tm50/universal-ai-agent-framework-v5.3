"""
Generic Integration Base Client
Version: 5.3.1
Author: Surasak Srisa-ard

Base client for all external system integrations with:
- Circuit breaker pattern
- Retry mechanism with exponential backoff
- HMAC authentication
- Rate limiting
- Audit logging
"""
import time
import hmac
import hashlib
import json
import logging
from typing import Dict, Any, Optional, List, Callable, TypeVar, Generic
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta

import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_log,
    after_log
)

from governance_kernel.core.policy_engine import PolicyEngine, EnforcementDecision
from governance_kernel.core.audit_logger import AuditLogger
from governance_kernel.core.policy_registry import PolicyRegistry

logger = logging.getLogger("base_client")

T = TypeVar('T')

class IntegrationError(Exception):
    """Base exception for integration errors"""
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)

class IntegrationConnectionError(IntegrationError):
    """Connection error to external system"""

class IntegrationRateLimitError(IntegrationError):
    """Rate limit exceeded"""

class IntegrationAuthError(IntegrationError):
    """Authentication error"""

class IntegrationDataError(IntegrationError):
    """Data validation error"""

class SyncDirection(Enum):
    """Synchronization direction"""
    TO_EXTERNAL = "to_external"
    FROM_EXTERNAL = "from_external"
    BIDIRECTIONAL = "bidirectional"

class SyncStatus(Enum):
    """Synchronization status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"

@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration"""
    threshold: int = 5
    timeout: float = 30.0
    half_open_max_calls: int = 3

@dataclass
class RetryConfig:
    """Retry configuration"""
    max_attempts: int = 3
    backoff_multiplier: float = 1.0
    min_wait: float = 1.0
    max_wait: float = 10.0

@dataclass
class IntegrationConfig:
    """Base integration configuration"""
    base_url: str
    api_key: str
    secret_key: str
    timeout: float = 10.0
    circuit_breaker: CircuitBreakerConfig = None
    retry: RetryConfig = None
    sync_interval: timedelta = timedelta(minutes=5)
    
    def __post_init__(self):
        if self.circuit_breaker is None:
            self.circuit_breaker = CircuitBreakerConfig()
        if self.retry is None:
            self.retry = RetryConfig()

class CircuitBreaker:
    """Circuit breaker implementation"""
    def __init__(self, config: CircuitBreakerConfig, logger: Optional[logging.Logger] = None):
        self.config = config
        self.logger = logger or logging.getLogger("circuit_breaker")
        
        self.failures = 0
        self.last_failure_time = 0.0
        self.state = "closed"  # closed, open, half_open
        self.half_open_calls = 0
    
    def call(self, func: Callable[..., T], *args, **kwargs) -> T:
        """Execute function with circuit breaker protection"""
        if self.state == "open":
            if time.time() - self.last_failure_time >= self.config.timeout:
                self.state = "half_open"
                self.half_open_calls = 0
                self.logger.warning("Circuit breaker transitioning to half-open")
            else:
                raise IntegrationConnectionError("Service unavailable - circuit breaker open")
        
        try:
            result = func(*args, **kwargs)
            
            if self.state == "half_open":
                self.half_open_calls += 1
                if self.half_open_calls >= self.config.half_open_max_calls:
                    self.state = "closed"
                    self.failures = 0
                    self.logger.info("Circuit breaker reset after successful calls")
            
            return result
            
        except Exception as e:
            self._handle_failure()
            raise
    
    def _handle_failure(self):
        """Handle a failed call"""
        self.failures += 1
        self.last_failure_time = time.time()
        
        if self.failures >= self.config.threshold:
            self.state = "open"
            self.logger.error(f"Circuit breaker opened after {self.failures} failures")

class BaseIntegrationClient:
    """
    Base client for external system integrations.
    Provides common functionality for authentication, retries, and error handling.
    """
    
    def __init__(self,
                 config: IntegrationConfig,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 integration_name: str = "generic"):
        self.config = config
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.integration_name = integration_name
        
        self.circuit_breaker = CircuitBreaker(config.circuit_breaker)
        self.last_sync: Dict[str, datetime] = {}
        self.sync_locks: Dict[str, bool] = {}
        
        # Ensure base_url doesn't have trailing slash
        self.config.base_url = self.config.base_url.rstrip('/')
    
    def _sign_request(self, payload: Dict[str, Any]) -> str:
        """Sign request payload with HMAC"""
        payload_str = json.dumps(payload, sort_keys=True, default=str)
        signature = hmac.new(
            self.config.secret_key.encode(),
            payload_str.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _verify_signature(self, payload: Dict[str, Any], signature: str) -> bool:
        """Verify HMAC signature of payload"""
        expected_signature = self._sign_request(payload)
        return hmac.compare_digest(expected_signature, signature)
    
    def _get_retry_config(self):
        """Get tenacity retry configuration"""
        return {
            'stop': stop_after_attempt(self.config.retry.max_attempts),
            'wait': wait_exponential(
                multiplier=self.config.retry.backoff_multiplier,
                min=self.config.retry.min_wait,
                max=self.config.retry.max_wait
            ),
            'retry': retry_if_exception_type(IntegrationConnectionError),
            'before': before_log(logger, logging.INFO),
            'after': after_log(logger, logging.WARNING)
        }
    
    @retry(**BaseIntegrationClient._get_retry_config.__func__())
    async def _make_request(self,
                           method: str,
                           endpoint: str,
                           data: Optional[Dict] = None,
                           params: Optional[Dict] = None,
                           headers: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Make authenticated request to external API
        
        Args:
            method: HTTP method
            endpoint: API endpoint (without base URL)
            data: Request body data
            params: Query parameters
            headers: Additional headers
        
        Returns:
            Response data as dictionary
        """
        url = f"{self.config.base_url}{endpoint}"
        
        # Prepare default headers
        request_headers = {
            "X-API-Key": self.config.api_key,
            "Content-Type": "application/json",
            "X-Request-ID": f"{self.integration_name}-{int(time.time() * 1000)}",
            **(headers or {})
        }
        
        # Prepare payload with timestamp
        payload = {
            "timestamp": int(time.time()),
            "data": data or {}
        }
        
        # Add signature
        request_headers["X-Signature"] = self._sign_request(payload)
        
        try:
            async with httpx.AsyncClient(timeout=self.config.timeout) as client:
                response = await client.request(
                    method,
                    url,
                    json=payload,
                    params=params,
                    headers=request_headers
                )
                
                # Handle status codes
                if response.status_code >= 500:
                    raise IntegrationConnectionError(
                        f"Server error: {response.status_code}",
                        status_code=response.status_code
                    )
                elif response.status_code == 429:
                    raise IntegrationRateLimitError(
                        "Rate limit exceeded",
                        status_code=429
                    )
                elif response.status_code >= 400:
                    try:
                        error_data = response.json()
                        message = error_data.get("error", "API error")
                    except:
                        message = f"API error: {response.status_code}"
                    
                    raise IntegrationDataError(
                        message,
                        status_code=response.status_code,
                        response=error_data if 'error_data' in locals() else None
                    )
                
                # Verify response signature if present
                response_data = response.json()
                response_signature = response.headers.get("X-Signature")
                if response_signature and not self._verify_signature(response_data, response_signature):
                    raise IntegrationAuthError("Invalid response signature")
                
                return response_data
                
        except httpx.HTTPError as e:
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_client",
                action="api_request_failed",
                action_category="INTEGRATION",
                resource_type="external_api",
                resource_id=endpoint,
                after_state={
                    "error": str(e),
                    "url": url,
                    "method": method
                }
            )
            raise IntegrationConnectionError(f"Request failed: {str(e)}") from e
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of external system
        
        Returns:
            Health status dictionary
        """
        try:
            start_time = time.time()
            response = await self._make_request("GET", "/health")
            response_time = time.time() - start_time
            
            return {
                "status": "healthy",
                "response_time_ms": response_time * 1000,
                "details": response
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "circuit_breaker_state": self.circuit_breaker.state
            }
    
    async def sync_data(self,
                       sync_name: str,
                       sync_func: Callable[[], T],
                       force: bool = False) -> Dict[str, Any]:
        """
        Generic data synchronization with caching
        
        Args:
            sync_name: Name of sync operation
            sync_func: Function to perform sync
            force: Force sync regardless of interval
        
        Returns:
            Sync result dictionary
        """
        # Check if already syncing
        if self.sync_locks.get(sync_name, False):
            return {
                "status": "skipped",
                "reason": "sync_in_progress",
                "sync_name": sync_name
            }
        
        # Check sync interval
        last_sync = self.last_sync.get(sync_name)
        if last_sync and not force:
            elapsed = datetime.utcnow() - last_sync
            if elapsed < self.config.sync_interval:
                return {
                    "status": "skipped",
                    "reason": "sync_interval_not_elapsed",
                    "sync_name": sync_name,
                    "last_sync": last_sync.isoformat(),
                    "next_sync": (last_sync + self.config.sync_interval).isoformat()
                }
        
        # Perform sync
        self.sync_locks[sync_name] = True
        
        try:
            result = await sync_func()
            
            self.last_sync[sync_name] = datetime.utcnow()
            
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_sync",
                action="data_synced",
                action_category="INTEGRATION",
                resource_type="sync_operation",
                resource_id=sync_name,
                after_state={"result": str(result)[:1000]}  # Truncate if too long
            )
            
            return {
                "status": "success",
                "sync_name": sync_name,
                "timestamp": datetime.utcnow().isoformat(),
                "result": result
            }
            
        except Exception as e:
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_sync",
                action="sync_failed",
                action_category="INTEGRATION",
                resource_type="sync_operation",
                resource_id=sync_name,
                after_state={"error": str(e)}
            )
            
            return {
                "status": "failed",
                "sync_name": sync_name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        finally:
            self.sync_locks[sync_name] = False
    
    async def handle_webhook(self,
                            request: Dict[str, Any],
                            signature: str,
                            event_handlers: Dict[str, Callable[[Dict], Any]]) -> Dict[str, Any]:
        """
        Generic webhook handler
        
        Args:
            request: Webhook request payload
            signature: HMAC signature from header
            event_handlers: Mapping of event types to handler functions
        
        Returns:
            Handler result
        """
        # Verify signature
        if not self._verify_signature(request, signature):
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_webhook",
                action="webhook_invalid_signature",
                action_category="SECURITY",
                resource_type="webhook",
                resource_id=self.integration_name,
                after_state={"request_id": request.get("id")}
            )
            raise IntegrationAuthError("Invalid webhook signature")
        
        # Get event type
        event_type = request.get("event")
        if not event_type:
            raise IntegrationDataError("Missing event type")
        
        # Find handler
        handler = event_handlers.get(event_type)
        if not handler:
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_webhook",
                action="webhook_unhandled_event",
                action_category="INTEGRATION",
                resource_type="webhook",
                resource_id=self.integration_name,
                after_state={"event_type": event_type}
            )
            return {"status": "ignored", "reason": "unhandled_event"}
        
        # Call handler
        try:
            result = await handler(request.get("data", {}))
            
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_webhook",
                action="webhook_processed",
                action_category="INTEGRATION",
                resource_type="webhook",
                resource_id=self.integration_name,
                after_state={
                    "event_type": event_type,
                    "handler_result": str(result)[:500]
                }
            )
            
            return {"status": "processed", "event_type": event_type, "result": result}
            
        except Exception as e:
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id=f"{self.integration_name}_webhook",
                action="webhook_processing_failed",
                action_category="INTEGRATION",
                resource_type="webhook",
                resource_id=self.integration_name,
                after_state={
                    "event_type": event_type,
                    "error": str(e)
                }
            )
            raise

__all__ = [
    'BaseIntegrationClient',
    'IntegrationConfig',
    'CircuitBreakerConfig',
    'RetryConfig',
    'IntegrationError',
    'IntegrationConnectionError',
    'IntegrationRateLimitError',
    'IntegrationAuthError',
    'IntegrationDataError',
    'SyncDirection',
    'SyncStatus',
    'CircuitBreaker'
]
