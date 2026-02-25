"""
Resilient Escalation Service
Version: 9.1.0
Author: Surasak Srisa-ard

Features:
- Multi-layer fallback (delegated → conditional → quorum → automated)
- Emergency quorum formation for critical decisions
- Multi-signature decision support
- Automated policy-based decisions as last resort
- Graceful degradation when services are unavailable

This module addresses Challenge 3: "Authority Escalation Recursion"
from the v9.1 Governance Challenges document.
"""
import uuid
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set
from enum import Enum
from dataclasses import dataclass, field
from abc import ABC, abstractmethod

from pydantic import BaseModel

from .audit_logger import AuditLogger
from .authority_matrix import AuthorityMatrix
from .decision_signer import DecisionSigner
from .policy_registry import PolicyRegistry

logger = logging.getLogger("resilient_escalation")


class AuthorityLevel(Enum):
    """Authority levels in the governance hierarchy"""
    L1 = 1
    L2 = 2
    L3 = 3  # Manager
    L4 = 4  # Director
    L5 = 5  # Executive/CTO
    EMERGENCY = 6


class ApprovalType(Enum):
    """Types of approval mechanisms"""
    STANDARD = "STANDARD"
    DELEGATED_AUTHORITY = "DELEGATED_AUTHORITY"
    CONDITIONAL_ESCALATION = "CONDITIONAL_ESCALATION"
    EMERGENCY_QUORUM = "EMERGENCY_QUORUM"
    AUTOMATED_FALLBACK = "AUTOMATED_FALLBACK"


class QuorumMember(BaseModel):
    """Member of an emergency quorum"""
    member_id: str
    member_level: AuthorityLevel
    is_available: bool
    assigned_at: Optional[datetime] = None


@dataclass
class Delegation:
    """Pre-delegated authority"""
    primary_authority: AuthorityLevel
    delegate_id: str
    delegate_level: AuthorityLevel
    conditions: List[str] = field(default_factory=list)
    expiration: Optional[datetime] = None


@dataclass
class EscalationResult:
    """Result of escalation attempt"""
    success: bool
    approver_id: str
    approver_level: AuthorityLevel
    approval_type: ApprovalType
    conditions: List[str] = field(default_factory=list)
    expires_at: Optional[datetime] = None
    error: Optional[str] = None
    quorum_members: List[str] = field(default_factory=list)
    signatures: List[str] = field(default_factory=list)
    automated_decision: bool = False


@dataclass
class FallbackLayer:
    """Configuration for a fallback layer"""
    layer_number: int
    name: str
    enabled: bool = True
    timeout_seconds: int = 60


# ============================================
# Fallback Registry
# ============================================


class FallbackRegistry:
    """
    Registry for managing delegated authorities and fallback rules.
    """
    
    def __init__(self, policy_registry: PolicyRegistry):
        self.policy_registry = policy_registry
        self.delegations: Dict[int, List[Delegation]] = {}  # authority_level -> delegations
        self._load_delegations()
    
    def _load_delegations(self):
        """Load delegations from policy registry"""
        config = self.policy_registry.get_policy("resilient_escalation.delegations", [])
        
        for del_config in config:
            primary_value = del_config.get("primary_authority", "L3")
            primary = AuthorityLevel[primary_value].value
            
            if primary not in self.delegations:
                self.delegations[primary] = []
            
            self.delegations[primary].append(Delegation(
                primary_authority=AuthorityLevel[primary_value],
                delegate_id=del_config["delegate_id"],
                delegate_level=AuthorityLevel[del_config["delegate_level"]],
                conditions=del_config.get("conditions", []),
                expiration=datetime.fromisoformat(del_config["expiration"]) 
                          if del_config.get("expiration") else None
            ))
    
    async def get_delegate(
        self, 
        primary_authority: AuthorityLevel,
        context: Dict[str, Any]
    ) -> Optional[Delegation]:
        """
        Get an available delegate for the given authority level.
        
        Filters out expired delegations and checks conditions.
        """
        level_key = primary_authority.value
        
        if level_key not in self.delegations:
            return None
        
        now = datetime.utcnow()
        
        for delegation in self.delegations[level_key]:
            # Check expiration
            if delegation.expiration and delegation.expiration < now:
                continue
            
            # Check conditions (simplified - in production would evaluate context)
            if not self._check_delegation_conditions(delegation, context):
                continue
            
            return delegation
        
        return None
    
    def _check_delegation_conditions(
        self, 
        delegation: Delegation,
        context: Dict[str, Any]
    ) -> bool:
        """Check if delegation conditions are met"""
        if not delegation.conditions:
            return True
        
        # Simplified condition checking
        # In production, would evaluate actual conditions
        for condition in delegation.conditions:
            if condition.startswith("if_"):
                # Dynamic condition - would be evaluated
                pass
        
        return True
    
    def get_all_delegations(self) -> Dict[str, List[Dict]]:
        """Get all delegations as dict"""
        return {
            str(level): [
                {
                    "delegate_id": d.delegate_id,
                    "delegate_level": d.delegate_level.value,
                    "conditions": d.conditions,
                    "expiration": d.expiration.isoformat() if d.expiration else None
                }
                for d in delegations
            ]
            for level, delegations in self.delegations.items()
        }


# ============================================
# Quorum Manager
# ============================================


class QuorumManager:
    """
    Manages emergency quorum formation for critical decisions.
    """
    
    def __init__(self, authority_matrix: AuthorityMatrix):
        self.authority_matrix = authority_matrix
        self.quorum_config = {
            "min_size": 3,
            "min_level": AuthorityLevel.L3,
            "approval_threshold": 0.66  # 2/3 majority
        }
    
    async def form_quorum(
        self,
        min_level: AuthorityLevel = AuthorityLevel.L3,
        exclude_unavailable: bool = True,
        min_size: int = 3
    ) -> List[QuorumMember]:
        """
        Form an emergency quorum from available authorities.
        
        This ensures critical decisions can be made even when
        normal escalation paths are unavailable.
        """
        # Get available authorities from matrix
        available_authorities = await self._get_available_authorities(
            min_level=min_level,
            exclude_unavailable=exclude_unavailable
        )
        
        # Form quorum
        quorum = available_authorities[:min_size]
        
        if len(quorum) < min_size:
            logger.warning(
                f"Could not form quorum: needed {min_size}, got {len(quorum)}"
            )
            return []
        
        logger.info(f"Formed quorum with {len(quorum)} members")
        
        return quorum
    
    async def _get_available_authorities(
        self,
        min_level: AuthorityLevel,
        exclude_unavailable: bool
    ) -> List[QuorumMember]:
        """Get list of available authorities"""
        # Simplified: in production would query authority matrix
        # Return placeholder available members
        members = []
        
        for level_value in range(min_level.value, AuthorityLevel.EMERGENCY.value + 1):
            level = AuthorityLevel(level_value)
            member = QuorumMember(
                member_id=f"authority-{level.name}",
                member_level=level,
                is_available=True,
                assigned_at=datetime.utcnow()
            )
            members.append(member)
        
        return members
    
    async def collect_votes(
        self, 
        quorum: List[QuorumMember],
        context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Collect votes from quorum members"""
        votes = []
        
        for member in quorum:
            # In production, would actually request vote from member
            # For now, simulate voting
            vote = {
                "member_id": member.member_id,
                "approved": True,  # Simulated
                "timestamp": datetime.utcnow()
            }
            votes.append(vote)
        
        return votes
    
    def check_approval_threshold(
        self, 
        votes: List[Dict[str, Any]],
        threshold: float = 0.66
    ) -> bool:
        """Check if votes meet approval threshold"""
        if not votes:
            return False
        
        approved = sum(1 for v in votes if v.get("approved", False))
        return (approved / len(votes)) >= threshold


# ============================================
# Resilient Escalation Service
# ============================================


class ResilientEscalationService:
    """
    Escalation service with multiple fallback layers.
    
    Addresses Challenge 3: "What happens when the safety net has holes?"
    
    Fallback Layers:
    1. Pre-delegated authority
    2. Lower level with conditions
    3. Emergency quorum
    4. Automated decision (last resort)
    """
    
    def __init__(self,
                 audit_logger: AuditLogger,
                 authority_matrix: AuthorityMatrix,
                 decision_signer: DecisionSigner,
                 policy_registry: PolicyRegistry):
        self.audit_logger = audit_logger
        self.authority_matrix = authority_matrix
        self.decision_signer = decision_signer
        self.policy_registry = policy_registry
        
        # Initialize fallback components
        self.fallback_registry = FallbackRegistry(policy_registry)
        self.quorum_manager = QuorumManager(authority_matrix)
        
        # Configure fallback layers
        self._configure_fallback_layers()
    
    def _configure_fallback_layers(self):
        """Configure fallback layers"""
        self.fallback_layers = [
            FallbackLayer(
                layer_number=1,
                name="DELEGATED_AUTHORITY",
                enabled=True,
                timeout_seconds=30
            ),
            FallbackLayer(
                layer_number=2,
                name="CONDITIONAL_ESCALATION",
                enabled=True,
                timeout_seconds=60
            ),
            FallbackLayer(
                layer_number=3,
                name="EMERGENCY_QUORUM",
                enabled=True,
                timeout_seconds=120
            ),
            FallbackLayer(
                layer_number=4,
                name="AUTOMATED_FALLBACK",
                enabled=True,
                timeout_seconds=10
            )
        ]
    
    # ============================================
    # MAIN ESCALATION WITH FALLBACK
    # ============================================
    
    async def escalate_with_fallback(
        self,
        requester_id: str,
        required_level: AuthorityLevel,
        context: Dict[str, Any],
        timeout_seconds: int = 300
    ) -> EscalationResult:
        """
        Escalate with automatic fallback on failure.
        
        This is the main entry point that tries each fallback layer
        in sequence until one succeeds.
        """
        logger.info(
            f"Escalation request: {requester_id} needs {required_level.name} approval"
        )
        
        # Try each fallback layer
        for layer in self.fallback_layers:
            if not layer.enabled:
                continue
            
            try:
                result = await self._try_fallback_layer(
                    layer=layer,
                    requester_id=requester_id,
                    required_level=required_level,
                    context=context,
                    timeout=layer.timeout_seconds
                )
                
                if result.success:
                    # Log successful escalation
                    await self._log_escalation_success(result, required_level)
                    return result
                    
            except Exception as e:
                logger.warning(f"Layer {layer.name} failed: {e}")
                continue
        
        # All layers failed
        return EscalationResult(
            success=False,
            approver_id="",
            approver_level=AuthorityLevel.L1,
            approval_type=ApprovalType.STANDARD,
            error="All escalation layers failed"
        )
    
    async def _try_fallback_layer(
        self,
        layer: FallbackLayer,
        requester_id: str,
        required_level: AuthorityLevel,
        context: Dict[str, Any],
        timeout: int
    ) -> EscalationResult:
        """Try a specific fallback layer"""
        
        if layer.name == "DELEGATED_AUTHORITY":
            return await self._try_delegated_authority(required_level, context)
        
        elif layer.name == "CONDITIONAL_ESCALATION":
            return await self._try_conditional_escalation(
                requester_id, required_level, context
            )
        
        elif layer.name == "EMERGENCY_QUORUM":
            return await self._try_emergency_quorum(required_level, context)
        
        elif layer.name == "AUTOMATED_FALLBACK":
            return await self._try_automated_decision(required_level, context)
        
        else:
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=AuthorityLevel.L1,
                approval_type=ApprovalType.STANDARD,
                error=f"Unknown layer: {layer.name}"
            )
    
    # ============================================
    # FALLBACK LAYER 1: DELEGATED AUTHORITY
    # ============================================
    
    async def _try_delegated_authority(
        self,
        required_level: AuthorityLevel,
        context: Dict[str, Any]
    ) -> EscalationResult:
        """
        Fallback Layer 1: Use pre-delegated authority.
        
        If the primary authority is unavailable, check if there's
        a pre-delegated authority that can act on their behalf.
        """
        # Get delegate
        delegate = await self.fallback_registry.get_delegate(
            primary_authority=required_level,
            context=context
        )
        
        if not delegate:
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=AuthorityLevel.L1,
                approval_type=ApprovalType.DELEGATED_AUTHORITY,
                error="No delegate available"
            )
        
        # Verify delegate is available (simplified)
        if not await self._verify_delegate_available(delegate.delegate_id):
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=AuthorityLevel.L1,
                approval_type=ApprovalType.DELEGATED_AUTHORITY,
                error="Delegate unavailable"
            )
        
        return EscalationResult(
            success=True,
            approver_id=delegate.delegate_id,
            approver_level=delegate.delegate_level,
            approval_type=ApprovalType.DELEGATED_AUTHORITY,
            conditions=delegate.conditions,
            expires_at=delegate.expiration
        )
    
    async def _verify_delegate_available(self, delegate_id: str) -> bool:
        """Verify delegate is available to make decisions"""
        # Simplified: in production would check delegate's status
        return True
    
    # ============================================
    # FALLBACK LAYER 2: CONDITIONAL ESCALATION
    # ============================================
    
    async def _try_conditional_escalation(
        self,
        requester_id: str,
        required_level: AuthorityLevel,
        context: Dict[str, Any]
    ) -> EscalationResult:
        """
        Fallback Layer 2: Lower level with additional conditions.
        
        Allow a lower authority level to approve with enhanced
        monitoring and post-approval requirements.
        """
        # Get requester's level
        requester_level = await self._get_requester_level(requester_id)
        
        if not requester_level:
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=AuthorityLevel.L1,
                approval_type=ApprovalType.CONDITIONAL_ESCALATION,
                error="Requester level unknown"
            )
        
        # Check if conditional escalation is allowed
        # Can only escalate 1 level down
        if required_level.value - requester_level.value > 1:
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=requester_level,
                approval_type=ApprovalType.CONDITIONAL_ESCALATION,
                error="Cannot conditional escalate more than 1 level"
            )
        
        # Verify conditions for conditional approval
        conditions_met = await self._verify_conditional_conditions(context)
        
        if not conditions_met:
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=requester_level,
                approval_type=ApprovalType.CONDITIONAL_ESCALATION,
                error="Conditional escalation criteria not met"
            )
        
        return EscalationResult(
            success=True,
            approver_id=requester_id,
            approver_level=requester_level,
            approval_type=ApprovalType.CONDITIONAL_ESCALATION,
            conditions=[
                "Real-time monitoring enabled",
                "Rollback plan documented",
                "Post-implementation review required within 24h",
                "Auto-rollback if error rate > 1%"
            ],
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
    
    async def _get_requester_level(self, requester_id: str) -> Optional[AuthorityLevel]:
        """Get requester's authority level"""
        # Simplified: would query authority matrix
        # Return placeholder
        return AuthorityLevel.L3
    
    async def _verify_conditional_conditions(
        self, 
        context: Dict[str, Any]
    ) -> bool:
        """Verify conditions for conditional escalation"""
        # Check for required context
        required_fields = ["rollback_plan", "monitoring_enabled"]
        
        for field in required_fields:
            if field not in context:
                return False
        
        return True
    
    # ============================================
    # FALLBACK LAYER 3: EMERGENCY QUORUM
    # ============================================
    
    async def _try_emergency_quorum(
        self,
        required_level: AuthorityLevel,
        context: Dict[str, Any]
    ) -> EscalationResult:
        """
        Fallback Layer 3: Emergency quorum decision.
        
        Form a quorum of available authorities to make a collective decision.
        """
        # Form quorum
        quorum = await self.quorum_manager.form_quorum(
            min_level=AuthorityLevel.L3,
            exclude_unavailable=True,
            min_size=3
        )
        
        if len(quorum) < 3:
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=AuthorityLevel.L1,
                approval_type=ApprovalType.EMERGENCY_QUORUM,
                error="Could not form quorum"
            )
        
        # Collect votes
        votes = await self.quorum_manager.collect_votes(quorum, context)
        
        # Check threshold
        if not self.quorum_manager.check_approval_threshold(votes, 0.66):
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=AuthorityLevel.L1,
                approval_type=ApprovalType.EMERGENCY_QUORUM,
                error="Quorum did not reach approval threshold"
            )
        
        # Create multi-signature decision
        signatures = await self._collect_signatures(quorum, context)
        
        return EscalationResult(
            success=True,
            approver_id=f"QUORUM-{len(quorum)}-MEMBERS",
            approver_level=AuthorityLevel.L3,
            approval_type=ApprovalType.EMERGENCY_QUORUM,
            quorum_members=[m.member_id for m in quorum],
            signatures=signatures,
            conditions=[
                f"Approved by {sum(1 for v in votes if v.get('approved'))}/{len(quorum)} quorum members",
                "Full audit trail of all votes",
                "Review by L5 within 7 days"
            ],
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
    
    async def _collect_signatures(
        self,
        quorum: List[QuorumMember],
        context: Dict[str, Any]
    ) -> List[str]:
        """Collect signatures from quorum members"""
        signatures = []
        
        for member in quorum:
            try:
                # Create decision data for signing
                decision_data = {
                    "decision_type": "QUORUM_APPROVAL",
                    "member_id": member.member_id,
                    "context": context,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                signature = self.decision_signer.sign_decision(decision_data)
                signatures.append(signature.signature)
                
            except Exception as e:
                logger.warning(f"Failed to collect signature from {member.member_id}: {e}")
        
        return signatures
    
    # ============================================
    # FALLBACK LAYER 4: AUTOMATED DECISION
    # ============================================
    
    async def _try_automated_decision(
        self,
        required_level: AuthorityLevel,
        context: Dict[str, Any]
    ) -> EscalationResult:
        """
        Fallback Layer 4: Automated decision based on policy rules.
        
        As last resort, use automated policy evaluation for
        low-risk scenarios.
        """
        # Only allow automated for specific scenarios
        if not await self._is_automatable(context):
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=required_level,
                approval_type=ApprovalType.AUTOMATED_FALLBACK,
                error="Scenario not eligible for automated decision"
            )
        
        # Run automated policy evaluation
        decision = await self._automated_policy_evaluation(context)
        
        if not decision.get("approved"):
            return EscalationResult(
                success=False,
                approver_id="",
                approver_level=required_level,
                approval_type=ApprovalType.AUTOMATED_FALLBACK,
                error="Automated policy evaluation denied"
            )
        
        # Sign with system key
        signature = self.decision_signer.sign_decision({
            "decision_type": "AUTOMATED_FALLBACK",
            "context": context,
            "decided_at": datetime.utcnow().isoformat()
        })
        
        return EscalationResult(
            success=True,
            approver_id="SYSTEM_AUTOMATED",
            approver_level=required_level,
            approval_type=ApprovalType.AUTOMATED_FALLBACK,
            automated_decision=True,
            signatures=[signature.signature],
            expires_at=datetime.utcnow() + timedelta(hours=4)
        )
    
    async def _is_automatable(self, context: Dict[str, Any]) -> bool:
        """Check if scenario is eligible for automated decision"""
        # Only allow automated for low-risk scenarios
        automatable_scenarios = [
            "deployment_approval",
            "config_change",
            "routine_maintenance"
        ]
        
        scenario = context.get("scenario", "")
        return scenario in automatable_scenarios
    
    async def _automated_policy_evaluation(
        self, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Automated policy evaluation for fallback decisions"""
        # Simplified policy evaluation
        # In production, would use actual policy engine
        
        # Default: approve routine operations with proper context
        return {
            "approved": True,
            "policy": "automated_fallback_policy",
            "reason": "Routine operation with proper rollback plan"
        }
    
    # ============================================
    # LOGGING
    # ============================================
    
    async def _log_escalation_success(
        self, 
        result: EscalationResult,
        original_required: AuthorityLevel
    ):
        """Log successful escalation"""
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="resilient_escalation",
            action="escalation_successful",
            action_category="ESCALATION",
            resource_type="escalation_request",
            resource_id=str(uuid.uuid4()),
            after_state={
                "approver_id": result.approver_id,
                "approver_level": result.approver_level.value,
                "approval_type": result.approval_type.value,
                "original_required": original_required.value
            },
            compliance_tags=["RESILIENT_ESCALATION", result.approval_type.value]
        )
    
    # ============================================
    # HEALTH CHECK
    # ============================================
    
    async def get_escalation_health(self) -> Dict[str, Any]:
        """Get health status of escalation service"""
        health = {
            "fallback_layers": [
                {
                    "name": layer.name,
                    "enabled": layer.enabled,
                    "timeout_seconds": layer.timeout_seconds
                }
                for layer in self.fallback_layers
            ],
            "delegations_count": sum(
                len(delegations) 
                for delegations in self.fallback_registry.delegations.values()
            ),
            "quorum_config": self.quorum_manager.quorum_config
        }
        
        return health


# Export components
__all__ = [
    'ResilientEscalationService',
    'FallbackRegistry',
    'QuorumManager',
    'Delegation',
    'QuorumMember',
    'EscalationResult',
    'FallbackLayer',
    'AuthorityLevel',
    'ApprovalType'
]
