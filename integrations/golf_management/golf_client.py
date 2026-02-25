"""
Golf Management System Integration Client
Version: 5.3.1
Author: Surasak Srisa-ard

Features:
- Bi-directional integration with Golf Management System
- Circuit breaker pattern for fault tolerance
- Retry mechanism with exponential backoff
- HMAC verification for webhook security
- Policy-based data synchronization
- Compliance with Thai PDPA for golf data

This client enables secure and reliable integration between the
AI governance framework and the Golf Management System.
"""
import time
import hmac
import hashlib
import json
from typing import Dict, Any, Optional, List, Union, Callable, Tuple
from enum import Enum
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
import logging

from governance_kernel.core.policy_engine import PolicyEngine, EnforcementDecision
from governance_kernel.core.audit_logger import AuditLogger
from governance_kernel.core.policy_registry import PolicyRegistry

logger = logging.getLogger("golf_client")

class GolfAPIError(Exception):
    """Base exception for Golf API errors"""
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)

class GolfAPIConnectionError(GolfAPIError):
    """Connection error to Golf API"""

class GolfAPIRateLimitError(GolfAPIError):
    """Rate limit exceeded for Golf API"""

class GolfAPIDataError(GolfAPIError):
    """Data validation error from Golf API"""

class GolfAPIAuthError(GolfAPIError):
    """Authentication error with Golf API"""

class SyncDirection(Enum):
    """Synchronization direction"""
    GOLF_TO_AI = "golf_to_ai"
    AI_TO_GOLF = "ai_to_golf"
    BIDIRECTIONAL = "bidirectional"

class SyncStatus(Enum):
    """Synchronization status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"

class GolfClientConfig:
    """Configuration for Golf Management System client"""
    def __init__(self,
                 base_url: str,
                 api_key: str,
                 secret_key: str,
                 timeout: float = 10.0,
                 max_retries: int = 3,
                 retry_backoff: float = 1.0,
                 circuit_breaker_threshold: int = 5,
                 circuit_breaker_timeout: float = 30.0,
                 sync_interval: timedelta = timedelta(minutes=5)):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.secret_key = secret_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff
        self.circuit_breaker_threshold = circuit_breaker_threshold
        self.circuit_breaker_timeout = circuit_breaker_timeout
        self.sync_interval = sync_interval

class CircuitBreaker:
    """Circuit breaker implementation for fault tolerance"""
    def __init__(self, 
                 threshold: int, 
                 timeout: float,
                 logger: Optional[logging.Logger] = None):
        self.threshold = threshold
        self.timeout = timeout
        self.logger = logger or logging.getLogger("circuit_breaker")
        
        self.failures = 0
        self.last_failure_time = 0.0
        self.state = "closed"  # closed, open, half_open
    
    def call(self, func: Callable, *args, **kwargs):
        """Execute function with circuit breaker protection"""
        if self.state == "open":
            # Check if timeout has passed
            if time.time() - self.last_failure_time >= self.timeout:
                self.state = "half_open"
                self.logger.warning("Circuit breaker transitioning to half-open state")
            else:
                raise GolfAPIConnectionError("Service unavailable - circuit breaker open")
        
        try:
            result = func(*args, **kwargs)
            if self.state == "half_open":
                # Success in half-open state, reset circuit
                self.state = "closed"
                self.failures = 0
                self.logger.info("Circuit breaker reset after successful call")
            return result
        except Exception as e:
            self._handle_failure()
            raise
    
    def _handle_failure(self):
        """Handle a failed call"""
        self.failures += 1
        self.last_failure_time = time.time()
        
        if self.failures >= self.threshold:
            self.state = "open"
            self.logger.error(
                f"Circuit breaker opened after {self.failures} failures "
                f"(threshold: {self.threshold})"
            )

class GolfAPIClient:
    """Client for Golf Management System API"""
    def __init__(self, 
                 config: GolfClientConfig,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger):
        self.config = config
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.circuit_breaker = CircuitBreaker(
            threshold=config.circuit_breaker_threshold,
            timeout=config.circuit_breaker_timeout,
            logger=logger
        )
        self.last_sync = {}
        self.sync_locks = {}
    
    def _sign_request(self, payload: Dict[str, Any]) -> str:
        """Sign request payload with HMAC"""
        payload_str = json.dumps(payload, sort_keys=True)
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
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(GolfAPIConnectionError),
        before=before_log(logger, logging.INFO),
        after=after_log(logger, logging.WARN)
    )
    async def _make_request(self, 
                           method: str, 
                           endpoint: str, 
                           data: Optional[Dict] = None,
                           params: Optional[Dict] = None) -> Dict:
        """Make authenticated request to Golf API"""
        url = f"{self.config.base_url}{endpoint}"
        
        headers = {
            "X-API-Key": self.config.api_key,
            "Content-Type": "application/json"
        }
        
        # Prepare payload
        payload = {
            "timestamp": int(time.time()),
            "data": data or {}
        }
        
        # Add signature
        headers["X-Signature"] = self._sign_request(payload)
        
        try:
            async with httpx.AsyncClient(timeout=self.config.timeout) as client:
                response = await client.request(
                    method,
                    url,
                    json=payload,
                    params=params,
                    headers=headers
                )
                
                # Check status code
                if response.status_code >= 500:
                    raise GolfAPIConnectionError(
                        f"Server error: {response.status_code}",
                        status_code=response.status_code
                    )
                elif response.status_code == 429:
                    raise GolfAPIRateLimitError(
                        "Rate limit exceeded",
                        status_code=429
                    )
                elif response.status_code >= 400:
                    try:
                        error_data = response.json()
                        message = error_data.get("error", "API error")
                    except:
                        message = "API error"
                    
                    raise GolfAPIDataError(
                        message,
                        status_code=response.status_code,
                        response=error_data if 'error_data' in locals() else None
                    )
                
                # Verify response signature
                response_data = response.json()
                response_signature = response.headers.get("X-Signature")
                if response_signature and not self._verify_signature(response_data, response_signature):
                    raise GolfAPIAuthError("Invalid response signature")
                
                return response_data
                
        except httpx.HTTPError as e:
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="golf_client",
                action="api_request_failed",
                action_category="INTEGRATION",
                resource_type="golf_api",
                resource_id=endpoint,
                after_state={
                    "error": str(e),
                    "url": url,
                    "method": method
                }
            )
            raise GolfAPIConnectionError(f"Request failed: {str(e)}") from e
    
    async def get_caddy_schedule(self, date: str) -> Dict:
        """Get caddy schedule for specific date"""
        return await self._make_request(
            "GET",
            "/api/v1/caddy/schedule",
            params={"date": date}
        )
    
    async def update_caddy_schedule(self, schedule_data: Dict) -> Dict:
        """Update caddy schedule"""
        return await self._make_request(
            "POST",
            "/api/v1/caddy/schedule",
            data=schedule_data
        )
    
    async def get_golf_courses(self) -> List[Dict]:
        """Get list of golf courses"""
        return await self._make_request(
            "GET",
            "/api/v1/golf-courses"
        )
    
    async def get_booking_stats(self, 
                              start_date: str, 
                              end_date: str) -> Dict:
        """Get booking statistics"""
        return await self._make_request(
            "GET",
            "/api/v1/booking/stats",
            params={
                "start_date": start_date,
                "end_date": end_date
            }
        )
    
    async def create_booking(self, booking_data: Dict) -> Dict:
        """Create new booking"""
        return await self._make_request(
            "POST",
            "/api/v1/bookings",
            data=booking_data
        )
    
    async def get_booking(self, booking_id: str) -> Dict:
        """Get booking details"""
        return await self._make_request(
            "GET",
            f"/api/v1/bookings/{booking_id}"
        )
    
    async def update_booking(self, booking_id: str, booking_data: Dict) -> Dict:
        """Update booking"""
        return await self._make_request(
            "PUT",
            f"/api/v1/bookings/{booking_id}",
            data=booking_data
        )
    
    async def cancel_booking(self, booking_id: str) -> Dict:
        """Cancel booking"""
        return await self._make_request(
            "DELETE",
            f"/api/v1/bookings/{booking_id}"
        )

class GolfSyncService:
    """Synchronization service between AI governance and Golf Management"""
    def __init__(self,
                 golf_client: GolfAPIClient,
                 policy_engine: PolicyEngine,
                 audit_logger: AuditLogger):
        self.golf_client = golf_client
        self.policy_engine = policy_engine
        self.audit_logger = audit_logger
        self.sync_tasks = {}
        self.last_sync = {}
        self.sync_locks = {}
    
    async def sync_design_tokens(self, force: bool = False) -> Dict:
        """Synchronize design tokens between systems"""
        # Check policy for synchronization permission
        context = {
            "actor_type": "SYSTEM",
            "actor_id": "golf_sync",
            "action": "sync_design_tokens",
            "resource_type": "design_tokens",
            "resource_id": "golf-booking-system",
            "environment": {"stage": "production"}
        }
        
        decision = self.policy_engine.evaluate(context)
        if decision != EnforcementDecision.ALLOW:
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="golf_sync",
                action="sync_denied",
                action_category="POLICY",
                resource_type="design_tokens",
                resource_id="golf-booking-system",
                after_state={
                    "reason": "policy_denied",
                    "decision": decision.value
                }
            )
            raise PermissionError("Design token synchronization denied by policy")
        
        # Check if sync is needed
        last_sync = self.last_sync.get("design_tokens")
        if last_sync and not force:
            sync_interval = self.golf_client.config.sync_interval
            if datetime.utcnow() - last_sync < sync_interval:
                return {
                    "status": "skipped",
                    "reason": "sync_interval_not_elapsed",
                    "last_sync": last_sync.isoformat()
                }
        
        try:
            # Get current design tokens from AI system
            from governance_kernel.core.policy_registry import PolicyRegistry
            policy_registry = PolicyRegistry()
            design_tokens = policy_registry.get_policy("design_tokens", {})
            
            # Prepare for Golf API
            golf_tokens = {
                "primary_color": design_tokens.get("primary-color", "#2E7D32"),
                "secondary_color": design_tokens.get("secondary-color", "#1B5E20"),
                "font_family": design_tokens.get("font-family", "Sarabun, sans-serif"),
                "updated_at": datetime.utcnow().isoformat()
            }
            
            # Sync to Golf system
            result = await self.golf_client.update_design_tokens(golf_tokens)
            
            # Update last sync time
            self.last_sync["design_tokens"] = datetime.utcnow()
            
            # Log successful sync
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="golf_sync",
                action="design_tokens_synced",
                action_category="INTEGRATION",
                resource_type="design_tokens",
                resource_id="golf-booking-system",
                after_state={
                    "token_count": len(golf_tokens),
                    "result": result
                }
            )
            
            return {
                "status": "success",
                "tokens_synced": len(golf_tokens),
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="golf_sync",
                action="sync_failed",
                action_category="INTEGRATION",
                resource_type="design_tokens",
                resource_id="golf-booking-system",
                after_state={
                    "error": str(e),
                    "type": type(e).__name__
                }
            )
            raise
    
    async def sync_human_reviews(self) -> Dict:
        """Synchronize human review requests"""
        from governance_kernel.api.human_review_api import list_reviews
        
        # Get pending reviews from AI system
        pending_reviews = await list_reviews(
            status="PENDING",
            limit=100
        )
        
        # Sync each review to Golf system
        synced = 0
        for review in pending_reviews:
            try:
                # Convert to Golf system format
                golf_review = {
                    "title": review.title,
                    "description": review.description,
                    "priority": review.priority.value,
                    "type": review.review_type,
                    "deadline": review.deadline_at.isoformat(),
                    "context": review.context
                }
                
                # Create in Golf system
                await self.golf_client.create_review_request(golf_review)
                synced += 1
                
            except Exception as e:
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="golf_sync",
                    action="review_sync_failed",
                    action_category="INTEGRATION",
                    resource_type="human_review",
                    resource_id=review.review_id,
                    after_state={
                        "error": str(e),
                        "review_id": review.review_id
                    }
                )
        
        return {
            "status": "success",
            "reviews_synced": synced,
            "total_pending": len(pending_reviews),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def handle_webhook(self, request: Dict, signature: str) -> Dict:
        """
        Handle webhook from Golf Management System
        
        Verifies signature and processes the event
        """
        # Verify signature
        if not self.golf_client._verify_signature(request, signature):
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="golf_sync",
                action="webhook_invalid_signature",
                action_category="SECURITY",
                resource_type="webhook",
                resource_id="golf",
                after_state={
                    "request_id": request.get("id"),
                    "event_type": request.get("event")
                }
            )
            raise GolfAPIAuthError("Invalid webhook signature")
        
        # Process event based on type
        event_type = request.get("event")
        if not event_type:
            raise GolfAPIDataError("Missing event type")
        
        try:
            if event_type == "booking.created":
                return await self._handle_booking_created(request["data"])
            elif event_type == "booking.updated":
                return await self._handle_booking_updated(request["data"])
            elif event_type == "booking.cancelled":
                return await self._handle_booking_cancelled(request["data"])
            elif event_type == "caddy.schedule.updated":
                return await self._handle_caddy_schedule_updated(request["data"])
            else:
                self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="golf_sync",
                    action="webhook_unhandled_event",
                    action_category="INTEGRATION",
                    resource_type="webhook",
                    resource_id="golf",
                    after_state={
                        "event_type": event_type,
                        "request_id": request.get("id")
                    }
                )
                return {"status": "ignored", "reason": "unhandled_event"}
                
        except Exception as e:
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="golf_sync",
                action="webhook_processing_failed",
                action_category="INTEGRATION",
                resource_type="webhook",
                resource_id="golf",
                after_state={
                    "event_type": event_type,
                    "error": str(e),
                    "request_id": request.get("id")
                }
            )
            raise
    
    async def _handle_booking_created(self, booking_data: Dict) -> Dict:
        """Handle booking created event"""
        # Log the event
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="golf_sync",
            action="booking_created",
            action_category="INTEGRATION",
            resource_type="booking",
            resource_id=booking_data["id"],
            after_state=booking_data
        )
        
        # Could trigger AI workflows here
        # For example: generate analytics, update forecasts, etc.
        
        return {"status": "processed", "booking_id": booking_data["id"]}
    
    async def _handle_booking_updated(self, booking_data: Dict) -> Dict:
        """Handle booking updated event"""
        # Log the event
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="golf_sync",
            action="booking_updated",
            action_category="INTEGRATION",
            resource_type="booking",
            resource_id=booking_data["id"],
            after_state=booking_data
        )
        
        return {"status": "processed", "booking_id": booking_data["id"]}
    
    async def _handle_booking_cancelled(self, booking_data: Dict) -> Dict:
        """Handle booking cancelled event"""
        # Log the event
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="golf_sync",
            action="booking_cancelled",
            action_category="INTEGRATION",
            resource_type="booking",
            resource_id=booking_data["id"],
            after_state=booking_data
        )
        
        return {"status": "processed", "booking_id": booking_data["id"]}
    
    async def _handle_caddy_schedule_updated(self, schedule_data: Dict) -> Dict:
        """Handle caddy schedule updated event"""
        # Log the event
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="golf_sync",
            action="caddy_schedule_updated",
            action_category="INTEGRATION",
            resource_type="caddy_schedule",
            resource_id=schedule_data["date"],
            after_state=schedule_data
        )
        
        # Could trigger AI workflows here
        # For example: optimize future schedules, etc.
        
        return {"status": "processed", "date": schedule_data["date"]}

# Export integration components
__all__ = [
    'GolfAPIError',
    'GolfAPIConnectionError',
    'GolfAPIRateLimitError',
    'GolfAPIDataError',
    'GolfAPIAuthError',
    'SyncDirection',
    'SyncStatus',
    'GolfClientConfig',
    'CircuitBreaker',
    'GolfAPIClient',
    'GolfSyncService'
]
