"""
Enterprise Conflict Resolution Service
Version: 5.3.1
Author: Surasak Srisa-ard

Features:
- Multi-agent conflict detection and resolution
- Confidence-based conflict resolution
- Human escalation for critical conflicts
- Audit trail for all conflict resolutions
- Policy-aware conflict handling

This service resolves conflicts when multiple agents attempt to modify
the same resource, ensuring data consistency and integrity.
"""
import uuid
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple, Callable
from enum import Enum

from pydantic import BaseModel

from .policy_engine import PolicyEngine, EnforcementDecision
from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger
from .escalation_service import EscalationService, EscalationLevel
from .decision_signer import DecisionSigner

logger = logging.getLogger("conflict_resolver")

class ConflictType(Enum):
    """Types of conflicts that can occur"""
    RESOURCE_MODIFICATION = "resource_modification"  # Multiple agents modifying same resource
    POLICY_VIOLATION = "policy_violation"          # Conflicting policy interpretations
    RESOURCE_ALLOCATION = "resource_allocation"    # Resource contention (e.g., same task ID)
    DECISION_CONFLICT = "decision_conflict"        # Conflicting decisions on same matter

class ConflictResolutionStrategy(Enum):
    """Strategies for resolving conflicts"""
    FIRST_COME_FIRST_SERVED = "first_come_first_served"
    HIGHEST_CONFIDENCE = "highest_confidence"
    HUMAN_ESCALATION = "human_escalation"
    MERGE = "merge"
    REJECTION = "rejection"

class ConflictSeverity(Enum):
    """Severity levels for conflicts"""
    LOW = "low"       # Can be auto-resolved
    MEDIUM = "medium" # May require human review
    HIGH = "high"     # Requires immediate human intervention
    CRITICAL = "critical" # Business-critical conflict

class ConflictResolution(BaseModel):
    """Result of a conflict resolution"""
    conflict_id: str
    resolution_strategy: ConflictResolutionStrategy
    resolved_by: str  # Agent ID or "human"
    resolved_at: datetime
    resolution_details: Dict[str, Any]
    requires_human_review: bool = False
    human_review_id: Optional[str] = None
    confidence_score: float = 1.0  # 0.0-1.0, higher is more certain

class ConflictContext(BaseModel):
    """Context information for a conflict"""
    conflict_type: ConflictType
    resource_type: str
    resource_id: str
    involved_agents: List[str]
    conflict_details: Dict[str, Any]
    timestamp: datetime
    severity: ConflictSeverity
    confidence: float  # Confidence in the conflict detection

class ConflictResolver:
    """Service for detecting and resolving conflicts between agents"""
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 policy_engine: PolicyEngine,
                 escalation_service: EscalationService,
                 decision_signer: DecisionSigner):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.policy_engine = policy_engine
        self.escalation_service = escalation_service
        self.decision_signer = decision_signer
        self.active_conflicts: Dict[str, ConflictContext] = {}
        self.resolution_history: Dict[str, ConflictResolution] = {}
        self.conflict_policies = self._load_conflict_policies()
    
    def _load_conflict_policies(self) -> Dict[str, Dict]:
        """Load conflict resolution policies from registry"""
        return self.policy_registry.get_policy("policies.conflict_resolution", {})
    
    def detect_conflict(self, 
                       conflict_type: ConflictType,
                       resource_type: str,
                       resource_id: str,
                       involved_agents: List[str],
                       conflict_details: Dict[str, Any],
                       confidence: float = 1.0) -> Optional[str]:
        """
        Detect and register a conflict
        
        Returns:
        - conflict_id if conflict was registered
        - None if conflict was auto-resolved or not a real conflict
        """
        # Check if this is a real conflict (confidence threshold)
        if confidence < 0.7:
            logger.info(f"Ignoring potential conflict with low confidence ({confidence}): {conflict_type} on {resource_type}/{resource_id}")
            return None
        
        # Create conflict context
        conflict_id = f"CF-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.utcnow()
        
        # Determine severity based on policy
        severity = self._determine_severity(conflict_type, resource_type, resource_id, conflict_details)
        
        conflict_context = ConflictContext(
            conflict_id=conflict_id,
            conflict_type=conflict_type,
            resource_type=resource_type,
            resource_id=resource_id,
            involved_agents=involved_agents,
            conflict_details=conflict_details,
            timestamp=timestamp,
            severity=severity,
            confidence=confidence
        )
        
        # Register conflict
        self.active_conflicts[conflict_id] = conflict_context
        
        # Log conflict detection
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="conflict_resolver",
            action="conflict_detected",
            action_category="CONFLICT",
            resource_type=resource_type,
            resource_id=resource_id,
            after_state={
                "conflict_id": conflict_id,
                "conflict_type": conflict_type.value,
                "severity": severity.value,
                "involved_agents": involved_agents,
                "confidence": confidence
            },
            compliance_tags=["CONFLICT_MANAGEMENT"]
        )
        
        # Auto-resolve if possible
        if severity == ConflictSeverity.LOW:
            resolution = self._auto_resolve_conflict(conflict_context)
            if resolution:
                return None  # Conflict was auto-resolved
        
        return conflict_id
    
    def _determine_severity(self,
                          conflict_type: ConflictType,
                          resource_type: str,
                          resource_id: str,
                          conflict_details: Dict[str, Any]) -> ConflictSeverity:
        """Determine severity of a conflict based on policies"""
        # Check specific policy for this conflict type
        type_policy = self.conflict_policies.get(conflict_type.value)
        if type_policy:
            severity_map = type_policy.get("severity_map", {})
            for pattern, severity in severity_map.items():
                if pattern in resource_id or pattern in resource_type:
                    return ConflictSeverity(severity)
        
        # Check resource-based policies
        resource_policy = self.conflict_policies.get(resource_type)
        if resource_policy and "severity" in resource_policy:
            return ConflictSeverity(resource_policy["severity"])
        
        # Default severity based on conflict type
        if conflict_type == ConflictType.RESOURCE_MODIFICATION:
            return ConflictSeverity.MEDIUM
        elif conflict_type == ConflictType.DECISION_CONFLICT:
            return ConflictSeverity.HIGH
        elif conflict_type == ConflictType.POLICY_VIOLATION:
            return ConflictSeverity.CRITICAL
        else:
            return ConflictSeverity.LOW
    
    def _auto_resolve_conflict(self, conflict: ConflictContext) -> Optional[ConflictResolution]:
        """Attempt to auto-resolve a conflict"""
        # Get resolution strategy based on policy
        strategy = self._get_resolution_strategy(conflict)
        
        if strategy == ConflictResolutionStrategy.FIRST_COME_FIRST_SERVED:
            # Use the first agent that made the change
            resolution = self._resolve_first_come_first_served(conflict)
        elif strategy == ConflictResolutionStrategy.HIGHEST_CONFIDENCE:
            # Use the agent with highest confidence
            resolution = self._resolve_highest_confidence(conflict)
        elif strategy == ConflictResolutionStrategy.MERGE:
            # Attempt to merge changes
            resolution = self._resolve_merge(conflict)
        elif strategy == ConflictResolutionStrategy.REJECTION:
            # Reject all changes
            resolution = self._resolve_rejection(conflict)
        else:
            # No auto-resolution possible
            return None
        
        if resolution:
            # Record resolution
            self._record_resolution(conflict.conflict_id, resolution)
            
            # Log resolution
            self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="conflict_resolver",
                action="conflict_auto_resolved",
                action_category="CONFLICT",
                resource_type=conflict.resource_type,
                resource_id=conflict.resource_id,
                after_state={
                    "conflict_id": conflict.conflict_id,
                    "resolution_strategy": resolution.resolution_strategy.value,
                    "resolved_by": resolution.resolved_by,
                    "confidence_score": resolution.confidence_score
                },
                compliance_tags=["CONFLICT_MANAGEMENT"]
            )
            
            return resolution
        
        return None
    
    def _get_resolution_strategy(self, conflict: ConflictContext) -> ConflictResolutionStrategy:
        """Determine appropriate resolution strategy based on policy"""
        # Check specific policy for this conflict type
        type_policy = self.conflict_policies.get(conflict.conflict_type.value)
        if type_policy and "resolution_strategy" in type_policy:
            return ConflictResolutionStrategy(type_policy["resolution_strategy"])
        
        # Check resource-based policies
        resource_policy = self.conflict_policies.get(conflict.resource_type)
        if resource_policy and "resolution_strategy" in resource_policy:
            return ConflictResolutionStrategy(resource_policy["resolution_strategy"])
        
        # Default strategy based on severity
        if conflict.severity == ConflictSeverity.LOW:
            return ConflictResolutionStrategy.HIGHEST_CONFIDENCE
        elif conflict.severity == ConflictSeverity.MEDIUM:
            return ConflictResolutionStrategy.FIRST_COME_FIRST_SERVED
        else:
            return ConflictResolutionStrategy.HUMAN_ESCALATION
    
    def _resolve_first_come_first_served(self, conflict: ConflictContext) -> Optional[ConflictResolution]:
        """Resolve conflict using first-come-first-served strategy"""
        # In a real system, we'd have timestamps for each change
        # For this example, we'll assume the first agent in the list is the first
        if not conflict.involved_agents:
            return None
        
        resolver = conflict.involved_agents[0]
        
        return ConflictResolution(
            conflict_id=conflict.conflict_id,
            resolution_strategy=ConflictResolutionStrategy.FIRST_COME_FIRST_SERVED,
            resolved_by=resolver,
            resolved_at=datetime.utcnow(),
            resolution_details={
                "selected_agent": resolver,
                "reason": "First agent to modify resource"
            },
            confidence_score=0.95
        )
    
    def _resolve_highest_confidence(self, conflict: ConflictContext) -> Optional[ConflictResolution]:
        """Resolve conflict by selecting highest confidence change"""
        if not conflict.conflict_details.get("agent_confidences"):
            return None
        
        # Find agent with highest confidence
        highest_confidence = -1
        best_agent = None
        
        for agent, confidence in conflict.conflict_details["agent_confidences"].items():
            if confidence > highest_confidence:
                highest_confidence = confidence
                best_agent = agent
        
        if not best_agent:
            return None
        
        return ConflictResolution(
            conflict_id=conflict.conflict_id,
            resolution_strategy=ConflictResolutionStrategy.HIGHEST_CONFIDENCE,
            resolved_by=best_agent,
            resolved_at=datetime.utcnow(),
            resolution_details={
                "selected_agent": best_agent,
                "confidence_score": highest_confidence,
                "reason": "Highest confidence change"
            },
            confidence_score=highest_confidence
        )
    
    def _resolve_merge(self, conflict: ConflictContext) -> Optional[ConflictResolution]:
        """Attempt to merge conflicting changes"""
        # This is highly domain-specific
        # For this example, we'll only attempt merge for design tokens
        if conflict.resource_type != "design_token":
            return None
        
        changes = conflict.conflict_details.get("changes", [])
        if len(changes) != 2:
            return None  # Only support merging two changes for simplicity
        
        # Simple merge strategy for design tokens
        # In reality, would need more sophisticated merge logic
        merged_changes = {}
        for change in changes:
            for token, value in change.items():
                # If both agents changed the same token, use the one with higher confidence
                if token in merged_changes:
                    current_confidence = merged_changes.get(f"{token}_confidence", 0)
                    new_confidence = change.get(f"{token}_confidence", 0)
                    if new_confidence > current_confidence:
                        merged_changes[token] = value
                        merged_changes[f"{token}_confidence"] = new_confidence
                else:
                    merged_changes[token] = value
                    merged_changes[f"{token}_confidence"] = change.get(f"{token}_confidence", 0.8)
        
        # Remove confidence metadata from final changes
        final_changes = {k: v for k, v in merged_changes.items() if not k.endswith("_confidence")}
        
        # Calculate overall confidence
        confidences = [v for k, v in merged_changes.items() if k.endswith("_confidence")]
        overall_confidence = sum(confidences) / len(confidences) if confidences else 0.8
        
        return ConflictResolution(
            conflict_id=conflict.conflict_id,
            resolution_strategy=ConflictResolutionStrategy.MERGE,
            resolved_by="conflict_resolver",
            resolved_at=datetime.utcnow(),
            resolution_details={
                "merged_changes": final_changes,
                "overall_confidence": overall_confidence,
                "reason": "Merged changes from multiple agents"
            },
            confidence_score=overall_confidence
        )
    
    def _resolve_rejection(self, conflict: ConflictContext) -> Optional[ConflictResolution]:
        """Reject all conflicting changes"""
        return ConflictResolution(
            conflict_id=conflict.conflict_id,
            resolution_strategy=ConflictResolutionStrategy.REJECTION,
            resolved_by="conflict_resolver",
            resolved_at=datetime.utcnow(),
            resolution_details={
                "rejected_agents": conflict.involved_agents,
                "reason": "All changes rejected per policy"
            },
            confidence_score=1.0
        )
    
    def _record_resolution(self, conflict_id: str, resolution: ConflictResolution):
        """Record conflict resolution in history"""
        self.resolution_history[conflict_id] = resolution
        
        # Remove from active conflicts
        if conflict_id in self.active_conflicts:
            del self.active_conflicts[conflict_id]
    
    async def resolve_conflict(self, conflict_id: str) -> ConflictResolution:
        """
        Resolve a conflict, potentially escalating to human if needed
        
        Returns:
        - ConflictResolution object with resolution details
        """
        if conflict_id not in self.active_conflicts:
            raise ValueError(f"Conflict {conflict_id} not found or already resolved")
        
        conflict = self.active_conflicts[conflict_id]
        
        # First, try auto-resolution
        resolution = self._auto_resolve_conflict(conflict)
        if resolution:
            return resolution
        
        # If auto-resolution not possible, escalate based on severity
        if conflict.severity in [ConflictSeverity.HIGH, ConflictSeverity.CRITICAL]:
            # Escalate to human
            resolution = await self._escalate_to_human(conflict)
        else:
            # Try alternative resolution strategies
            resolution = self._try_alternative_strategies(conflict)
        
        # Record resolution
        self._record_resolution(conflict_id, resolution)
        
        return resolution
    
    async def _escalate_to_human(self, conflict: ConflictContext) -> ConflictResolution:
        """Escalate conflict to human for resolution"""
        # Create human review request
        review_id = await self.escalation_service.create_human_review(
            task_type="conflict_resolution",
            priority=self._map_severity_to_priority(conflict.severity),
            title=f"Conflict Resolution Required: {conflict.conflict_type.value} on {conflict.resource_type}/{conflict.resource_id}",
            context={
                "conflict_id": conflict.conflict_id,
                "conflict_type": conflict.conflict_type.value,
                "resource_type": conflict.resource_type,
                "resource_id": conflict.resource_id,
                "involved_agents": conflict.involved_agents,
                "conflict_details": conflict.conflict_details
            }
        )
        
        return ConflictResolution(
            conflict_id=conflict.conflict_id,
            resolution_strategy=ConflictResolutionStrategy.HUMAN_ESCALATION,
            resolved_by="human",
            resolved_at=datetime.utcnow(),
            resolution_details={
                "human_review_id": review_id,
                "reason": "Human escalation required due to conflict severity"
            },
            requires_human_review=True,
            human_review_id=review_id,
            confidence_score=0.0  # Human decision will determine final confidence
        )
    
    def _map_severity_to_priority(self, severity: ConflictSeverity) -> int:
        """Map conflict severity to human review priority"""
        priority_map = {
            ConflictSeverity.LOW: 3,       # Medium priority
            ConflictSeverity.MEDIUM: 2,    # High priority
            ConflictSeverity.HIGH: 1,      # Critical priority
            ConflictSeverity.CRITICAL: 1   # Critical priority
        }
        return priority_map.get(severity, 3)
    
    def _try_alternative_strategies(self, conflict: ConflictContext) -> ConflictResolution:
        """Try alternative resolution strategies when primary strategy fails"""
        # Try highest confidence if first-come-first-served failed
        resolution = self._resolve_highest_confidence(conflict)
        if resolution:
            return resolution
        
        # Try merge if applicable
        resolution = self._resolve_merge(conflict)
        if resolution:
            return resolution
        
        # Fall back to rejection
        return self._resolve_rejection(conflict)
    
    async def handle_human_resolution(self, 
                                    conflict_id: str, 
                                    resolved_by: str, 
                                    resolution_details: Dict[str, Any],
                                    confidence: float = 0.9) -> ConflictResolution:
        """Handle resolution from human decision"""
        if conflict_id not in self.active_conflicts:
            raise ValueError(f"Conflict {conflict_id} not found or already resolved")
        
        conflict = self.active_conflicts[conflict_id]
        
        # Create decision signature
        decision_data = {
            "conflict_id": conflict_id,
            "resolved_by": resolved_by,
            "resolution_details": resolution_details,
            "timestamp": datetime.utcnow().isoformat()
        }
        signature = self.decision_signer.sign_decision(decision_data)
        
        # Create resolution record
        resolution = ConflictResolution(
            conflict_id=conflict_id,
            resolution_strategy=ConflictResolutionStrategy.HUMAN_ESCALATION,
            resolved_by=resolved_by,
            resolved_at=datetime.utcnow(),
            resolution_details=resolution_details,
            confidence_score=confidence,
            decision_signature_id=signature.decision_id
        )
        
        # Record resolution
        self._record_resolution(conflict_id, resolution)
        
        # Log human resolution
        self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=resolved_by,
            action="conflict_resolved_by_human",
            action_category="CONFLICT",
            resource_type=conflict.resource_type,
            resource_id=conflict.resource_id,
            after_state={
                "conflict_id": conflict_id,
                "resolution_details": resolution_details,
                "confidence": confidence,
                "decision_signature": signature.decision_id
            },
            compliance_tags=["CONFLICT_MANAGEMENT", "HUMAN_DECISION"]
        )
        
        return resolution
    
    def get_conflict_status(self, conflict_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a conflict"""
        if conflict_id not in self.active_conflicts and conflict_id not in self.resolution_history:
            return None
        
        if conflict_id in self.resolution_history:
            resolution = self.resolution_history[conflict_id]
            return {
                "status": "resolved",
                "resolution": resolution.dict()
            }
        
        conflict = self.active_conflicts[conflict_id]
        return {
            "status": "pending",
            "conflict": conflict.dict()
        }
    
    def get_active_conflicts(self) -> List[Dict[str, Any]]:
        """Get all active conflicts"""
        return [c.dict() for c in self.active_conflicts.values()]
    
    def get_resolution_history(self) -> List[Dict[str, Any]]:
        """Get history of resolved conflicts"""
        return [r.dict() for r in self.resolution_history.values()]
    
    async def monitor_conflicts(self, check_interval: int = 300):
        """Monitor for stale conflicts and escalate as needed"""
        while True:
            try:
                current_time = datetime.utcnow()
                stale_conflicts = []
                
                # Check active conflicts
                for conflict_id, conflict in self.active_conflicts.items():
                    age = current_time - conflict.timestamp
                    
                    # Escalate if conflict is too old based on severity
                    if (conflict.severity == ConflictSeverity.HIGH and age > timedelta(minutes=15) or
                        conflict.severity == ConflictSeverity.MEDIUM and age > timedelta(minutes=30) or
                        conflict.severity == ConflictSeverity.LOW and age > timedelta(minutes=60)):
                        stale_conflicts.append(conflict_id)
                
                # Escalate stale conflicts
                for conflict_id in stale_conflicts:
                    conflict = self.active_conflicts[conflict_id]
                    logger.warning(f"Escalating stale conflict {conflict_id} (age: {(current_time - conflict.timestamp).total_seconds()}s)")
                    
                    try:
                        await self.resolve_conflict(conflict_id)
                    except Exception as e:
                        logger.error(f"Failed to escalate conflict {conflict_id}: {str(e)}")
                
                # Wait for next check
                await asyncio.sleep(check_interval)
                
            except Exception as e:
                logger.error(f"Conflict monitoring error: {str(e)}")
                await asyncio.sleep(60)

# Export conflict resolution components
__all__ = [
    'ConflictType',
    'ConflictResolutionStrategy',
    'ConflictSeverity',
    'ConflictResolution',
    'ConflictContext',
    'ConflictResolver'
]
