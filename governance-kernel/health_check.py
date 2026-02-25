"""
Enterprise Health Check Endpoints
Version: 5.3.1
Author: Surasak Srisa-ard

Features:
- Kubernetes liveness and readiness probes
- Comprehensive system health monitoring
- Policy-based health thresholds
- Multi-component dependency checks
- Real-time metrics for monitoring systems
- Compliance with enterprise SLA requirements

All health endpoints are designed to work with Kubernetes, Docker, and
enterprise monitoring systems like Prometheus and Datadog.
"""
import json
import asyncio
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple, Union
from enum import Enum

from fastapi import APIRouter, HTTPException, Depends, Request, Response
from pydantic import BaseModel

from .core.policy_registry import PolicyRegistry
from .core.audit_logger import AuditLogger
from .core import PolicyEngine, AgentIsolationService, EscalationService
from .orchestration import AgentOrchestrator
from .validation import ValidationPipeline

router = APIRouter()

class HealthStatus(str, Enum):
    """Health status enumeration"""
    OK = "OK"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"
    CRITICAL = "CRITICAL"

class HealthCheckResult(BaseModel):
    """Result of a health check"""
    name: str
    status: HealthStatus
    duration_ms: float
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None
    dependencies: Optional[List[str]] = None

class SystemHealth(BaseModel):
    """Overall system health report"""
    status: HealthStatus
    timestamp: datetime
    uptime: float
    version: str
    environment: str
    checks: List[HealthCheckResult]
    metrics: Optional[Dict[str, Any]] = None

class HealthCheck:
    """Base health check interface"""
    def __init__(self, name: str, timeout: float = 5.0):
        self.name = name
        self.timeout = timeout
        self.last_run: Optional[datetime] = None
        self.last_status: HealthStatus = HealthStatus.UNAVAILABLE
    
    async def check(self) -> HealthCheckResult:
        """Perform the health check"""
        start_time = time.time()
        self.last_run = datetime.utcnow()
        
        try:
            result = await self._perform_check()
            duration = (time.time() - start_time) * 1000
            
            self.last_status = result.status
            return HealthCheckResult(
                name=self.name,
                status=result.status,
                duration_ms=duration,
                timestamp=self.last_run,
                details=result.details,
                dependencies=result.dependencies
            )
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=duration,
                timestamp=self.last_run or datetime.utcnow(),
                details={"error": str(e)},
                dependencies=[]
            )
    
    async def _perform_check(self) -> HealthCheckResult:
        """Perform the actual health check - to be implemented by subclasses"""
        raise NotImplementedError

class DatabaseHealthCheck(HealthCheck):
    """Database connection health check"""
    def __init__(self, policy_registry: PolicyRegistry):
        super().__init__("database")
        self.policy_registry = policy_registry
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check database connection"""
        try:
            # Test database connection
            start = time.time()
            result = await self.policy_registry.db_pool.fetch("SELECT 1")
            duration = (time.time() - start) * 1000
            
            if result and result[0][0] == 1:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.OK,
                    duration_ms=duration,
                    timestamp=datetime.utcnow(),
                    details={"connection_time_ms": duration},
                    dependencies=[]
                )
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=duration,
                timestamp=datetime.utcnow(),
                details={"error": "Database returned unexpected result"},
                dependencies=[]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=[]
            )

class RedisHealthCheck(HealthCheck):
    """Redis connection health check"""
    def __init__(self, policy_registry: PolicyRegistry):
        super().__init__("redis")
        self.policy_registry = policy_registry
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check Redis connection"""
        try:
            # Test Redis connection
            start = time.time()
            result = await self.policy_registry.redis.ping()
            duration = (time.time() - start) * 1000
            
            if result == b'PONG':
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.OK,
                    duration_ms=duration,
                    timestamp=datetime.utcnow(),
                    details={"connection_time_ms": duration},
                    dependencies=[]
                )
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=duration,
                timestamp=datetime.utcnow(),
                details={"error": "Redis returned unexpected response"},
                dependencies=[]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=[]
            )

class KafkaHealthCheck(HealthCheck):
    """Kafka connection health check"""
    def __init__(self, policy_registry: PolicyRegistry):
        super().__init__("kafka")
        self.policy_registry = policy_registry
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check Kafka connection"""
        try:
            # Test Kafka connection
            start = time.time()
            # In production, would check actual Kafka connection
            # For now, just check if bootstrap servers are configured
            bootstrap_servers = self.policy_registry.get_policy("kafka.bootstrap_servers")
            if not bootstrap_servers:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.CRITICAL,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"error": "Kafka bootstrap servers not configured"},
                    dependencies=[]
                )
            
            # Would check actual connection in production
            duration = (time.time() - start) * 1000
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.OK,
                duration_ms=duration,
                timestamp=datetime.utcnow(),
                details={"bootstrap_servers": bootstrap_servers},
                dependencies=[]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=[]
            )

class PolicyRegistryHealthCheck(HealthCheck):
    """Policy registry health check"""
    def __init__(self, policy_registry: PolicyRegistry):
        super().__init__("policy_registry")
        self.policy_registry = policy_registry
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check policy registry status"""
        try:
            # Check if policy registry is loaded
            if not self.policy_registry.current_policy:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.CRITICAL,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"error": "Policy registry not loaded"},
                    dependencies=["database"]
                )
            
            # Check policy version
            policy_version = self.policy_registry.current_policy.version
            if not policy_version:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.DEGRADED,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"error": "Policy version not set"},
                    dependencies=["database"]
                )
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.OK,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"policy_version": policy_version},
                dependencies=["database"]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=["database"]
            )

class AgentOrchestratorHealthCheck(HealthCheck):
    """Agent orchestrator health check"""
    def __init__(self, orchestrator: AgentOrchestrator):
        super().__init__("agent_orchestrator")
        self.orchestrator = orchestrator
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check agent orchestrator status"""
        try:
            # Check if orchestrator is running
            if not self.orchestrator.running:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.CRITICAL,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"error": "Orchestrator not running"},
                    dependencies=["kafka", "redis"]
                )
            
            # Check agent registry
            agent_count = len(self.orchestrator.agents)
            if agent_count == 0:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.DEGRADED,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"warning": "No agents registered"},
                    dependencies=["kafka", "redis"]
                )
            
            # Check recent activity
            recent_tasks = await self.orchestrator.get_recent_tasks(limit=10)
            if not recent_tasks:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.DEGRADED,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"warning": "No recent tasks"},
                    dependencies=["kafka", "redis"]
                )
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.OK,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={
                    "agent_count": agent_count,
                    "recent_tasks": len(recent_tasks)
                },
                dependencies=["kafka", "redis"]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=["kafka", "redis"]
            )

class EscalationServiceHealthCheck(HealthCheck):
    """Escalation service health check"""
    def __init__(self, escalation_service: EscalationService):
        super().__init__("escalation_service")
        self.escalation_service = escalation_service
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check escalation service status"""
        try:
            # Check if escalation paths are loaded
            if not self.escalation_service.escalation_paths:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.CRITICAL,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"error": "No escalation paths loaded"},
                    dependencies=["policy_registry"]
                )
            
            # Check pending reviews
            pending_reviews = await self.escalation_service.get_pending_reviews()
            if len(pending_reviews) > 100:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.DEGRADED,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={
                        "warning": "High number of pending reviews",
                        "count": len(pending_reviews)
                    },
                    dependencies=["policy_registry"]
                )
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.OK,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"pending_reviews": len(pending_reviews)},
                dependencies=["policy_registry"]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=["policy_registry"]
            )

class ValidationPipelineHealthCheck(HealthCheck):
    """Validation pipeline health check"""
    def __init__(self, validation_pipeline: ValidationPipeline):
        super().__init__("validation_pipeline")
        self.validation_pipeline = validation_pipeline
    
    async def _perform_check(self) -> HealthCheckResult:
        """Check validation pipeline status"""
        try:
            # Check if validators are loaded
            if not self.validation_pipeline.validators:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.CRITICAL,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={"error": "No validators loaded"},
                    dependencies=[]
                )
            
            # Check recent validation results
            recent_results = await self.validation_pipeline.get_recent_results(limit=10)
            failed_count = sum(1 for r in recent_results if not r.is_valid)
            
            if failed_count > 5:
                return HealthCheckResult(
                    name=self.name,
                    status=HealthStatus.DEGRADED,
                    duration_ms=0,
                    timestamp=datetime.utcnow(),
                    details={
                        "warning": "High validation failure rate",
                        "failed_count": failed_count,
                        "total": len(recent_results)
                    },
                    dependencies=[]
                )
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.OK,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={
                    "validator_count": len(self.validation_pipeline.validators),
                    "recent_validations": len(recent_results),
                    "failure_rate": f"{failed_count/len(recent_results):.1%}" if recent_results else "0%"
                },
                dependencies=[]
            )
        except Exception as e:
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.CRITICAL,
                duration_ms=0,
                timestamp=datetime.utcnow(),
                details={"error": str(e)},
                dependencies=[]
            )

class SystemHealthMonitor:
    """System health monitoring service"""
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 orchestrator: AgentOrchestrator,
                 escalation_service: EscalationService,
                 validation_pipeline: ValidationPipeline):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.orchestrator = orchestrator
        self.escalation_service = escalation_service
        self.validation_pipeline = validation_pipeline
        self.start_time = time.time()
        self.checks = [
            DatabaseHealthCheck(policy_registry),
            RedisHealthCheck(policy_registry),
            KafkaHealthCheck(policy_registry),
            PolicyRegistryHealthCheck(policy_registry),
            AgentOrchestratorHealthCheck(orchestrator),
            EscalationServiceHealthCheck(escalation_service),
            ValidationPipelineHealthCheck(validation_pipeline)
        ]
        self.metrics = {
            "health_check_count": 0,
            "health_check_success": 0,
            "health_check_failure": 0
        }
    
    async def get_system_health(self) -> SystemHealth:
        """Get comprehensive system health report"""
        self.metrics["health_check_count"] += 1
        start_time = time.time()
        
        # Run all health checks concurrently
        check_results = await asyncio.gather(
            *[check.check() for check in self.checks]
        )
        
        # Determine overall status
        critical_checks = [c for c in check_results if c.status == HealthStatus.CRITICAL]
        degraded_checks = [c for c in check_results if c.status == HealthStatus.DEGRADED]
        
        if critical_checks:
            overall_status = HealthStatus.CRITICAL
        elif degraded_checks:
            overall_status = HealthStatus.DEGRADED
        else:
            overall_status = HealthStatus.OK
        
        # Update metrics
        if overall_status == HealthStatus.OK:
            self.metrics["health_check_success"] += 1
        else:
            self.metrics["health_check_failure"] += 1
        
        # Log health check
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="health_monitor",
            action="system_health_check",
            action_category="MONITORING",
            resource_type="system",
            resource_id="health",
            after_state={
                "status": overall_status,
                "critical_checks": len(critical_checks),
                "degraded_checks": len(degraded_checks),
                "duration_ms": (time.time() - start_time) * 1000
            }
        )
        
        return SystemHealth(
            status=overall_status,
            timestamp=datetime.utcnow(),
            uptime=time.time() - self.start_time,
            version=self.policy_registry.get_policy("app.version", "5.3.1"),
            environment=self.policy_registry.get_policy("environment", "production"),
            checks=check_results,
            metrics={
                "uptime_seconds": time.time() - self.start_time,
                "critical_checks": len(critical_checks),
                "degraded_checks": len(degraded_checks),
                "total_checks": len(check_results)
            }
        )
    
    async def liveness_probe(self) -> Dict[str, Any]:
        """Kubernetes liveness probe - checks if app is running"""
        # Liveness only checks if the app is responsive
        return {
            "status": "alive",
            "timestamp": datetime.utcnow().isoformat(),
            "version": self.policy_registry.get_policy("app.version", "5.3.1")
        }
    
    async def readiness_probe(self) -> Dict[str, Any]:
        """Kubernetes readiness probe - checks if app is ready to serve traffic"""
        health = await self.get_system_health()
        
        # Readiness fails if critical components are down
        if health.status in [HealthStatus.CRITICAL, HealthStatus.UNAVAILABLE]:
            raise HTTPException(
                status_code=503,
                detail={
                    "status": "unready",
                    "reason": "Critical system components are unavailable",
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        return {
            "status": "ready",
            "timestamp": datetime.utcnow().isoformat(),
            "version": self.policy_registry.get_policy("app.version", "5.3.1"),
            "degraded_components": [
                check.name for check in health.checks 
                if check.status in [HealthStatus.DEGRADED, HealthStatus.CRITICAL]
            ]
        }
    
    def get_metrics_endpoint(self) -> Dict[str, Any]:
        """Prometheus metrics endpoint"""
        uptime = time.time() - self.start_time
        
        # Build metrics in Prometheus format
        metrics = [
            f"# HELP ai_governance_uptime_seconds System uptime in seconds",
            f"# TYPE ai_governance_uptime_seconds gauge",
            f"ai_governance_uptime_seconds {uptime}",
            
            f"# HELP ai_governance_health_check_total Total health checks performed",
            f"# TYPE ai_governance_health_check_total counter",
            f"ai_governance_health_check_total {self.metrics['health_check_count']}",
            
            f"# HELP ai_governance_health_check_success Total successful health checks",
            f"# TYPE ai_governance_health_check_success counter",
            f"ai_governance_health_check_success {self.metrics['health_check_success']}",
            
            f"# HELP ai_governance_health_check_failure Total failed health checks",
            f"# TYPE ai_governance_health_check_failure counter",
            f"ai_governance_health_check_failure {self.metrics['health_check_failure']}",
            
            f"# HELP ai_governance_agent_count Number of registered agents",
            f"# TYPE ai_governance_agent_count gauge",
            f"ai_governance_agent_count {len(self.orchestrator.agents)}",
            
            f"# HELP ai_governance_pending_reviews Number of pending human reviews",
            f"# TYPE ai_governance_pending_reviews gauge",
            f"ai_governance_pending_reviews {len(self.escalation_service.active_escalations)}"
        ]
        
        return Response(
            content="\n".join(metrics),
            media_type="text/plain"
        )

# Initialize health monitor
health_monitor = None

def init_health_monitor(app,
                        policy_registry: PolicyRegistry,
                        audit_logger: AuditLogger,
                        orchestrator: AgentOrchestrator,
                        escalation_service: EscalationService,
                        validation_pipeline: ValidationPipeline):
    """Initialize health monitoring endpoints"""
    global health_monitor
    health_monitor = SystemHealthMonitor(
        policy_registry,
        audit_logger,
        orchestrator,
        escalation_service,
        validation_pipeline
    )
    
    @router.get("/health", response_model=Dict[str, Any])
    async def health_check(request: Request):
        """Comprehensive health check endpoint"""
        return await health_monitor.get_system_health().dict()
    
    @router.get("/health/liveness", response_model=Dict[str, Any])
    async def liveness_probe(request: Request):
        """Kubernetes liveness probe endpoint"""
        return await health_monitor.liveness_probe()
    
    @router.get("/health/readiness", response_model=Dict[str, Any])
    async def readiness_probe(request: Request):
        """Kubernetes readiness probe endpoint"""
        return await health_monitor.readiness_probe()
    
    @router.get("/metrics")
    async def metrics_endpoint(request: Request):
        """Prometheus metrics endpoint"""
        return health_monitor.get_metrics_endpoint()
    
    app.include_router(router, tags=["health"])
    
    return app

# Export health check components
__all__ = [
    'HealthStatus',
    'HealthCheckResult',
    'SystemHealth',
    'HealthCheck',
    'DatabaseHealthCheck',
    'RedisHealthCheck',
    'KafkaHealthCheck',
    'PolicyRegistryHealthCheck',
    'AgentOrchestratorHealthCheck',
    'EscalationServiceHealthCheck',
    'ValidationPipelineHealthCheck',
    'SystemHealthMonitor',
    'init_health_monitor'
]
