"""
Decision Authority Matrix (RACI)
Version: 5.3.1
Author: Surasak Srisa-ard

Enterprise RACI enforcement with:
- Role-based decision authority
- Cross-functional approval chains
- Override tracking
- Emergency authority delegation
"""
import logging
from typing import Dict, Any, List, Optional, Set
from enum import Enum
from dataclasses import dataclass
from datetime import datetime

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger
from .escalation_service import EscalationService, EscalationLevel

logger = logging.getLogger("authority_matrix")

class RACIType(Enum):
    """RACI responsibility types"""
    RESPONSIBLE = "R"      # Does the work
    ACCOUNTABLE = "A"      # Ultimately answerable
    CONSULTED = "C"        # Provides input
    INFORMED = "I"         # Kept informed

class DecisionType(Enum):
    """Types of decisions"""
    ARCHITECTURE = "architecture"
    SECURITY = "security"
    DEPLOYMENT = "deployment"
    BUDGET = "budget"
    VENDOR = "vendor"
    POLICY = "policy"
    EMERGENCY = "emergency"

class AuthorityLevel(Enum):
    """Authority levels"""
    L1_TEAM = 1           # Team lead
    L2_MANAGER = 2        # Engineering manager
    L3_DIRECTOR = 3       # Director
    L4_VP = 4            # VP Engineering
    L5_CTO = 5           # CTO
    L6_EXECUTIVE = 6      # Executive committee

@dataclass
class RACIEntry:
    """Single RACI entry"""
    role: str
    raci_type: RACIType
    authority_level: AuthorityLevel
    conditions: Optional[List[str]] = None

@dataclass
class DecisionAuthority:
    """Decision authority definition"""
    decision_type: DecisionType
    accountable: str
    responsible: List[str]
    consulted: List[str]
    informed: List[str]
    min_approval_level: AuthorityLevel
    requires_second_approval: bool = False
    max_delegation_level: int = 1

class AuthorityMatrix:
    """
    Enterprise RACI authority matrix.
    Enforces decision-making responsibilities and approval chains.
    """
    
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 escalation_service: EscalationService):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.escalation_service = escalation_service
        
        self.authority_matrix: Dict[DecisionType, DecisionAuthority] = {}
        self.role_hierarchy: Dict[str, int] = {}
        self.active_delegations: Dict[str, Dict[str, Any]] = {}
        self._load_matrix()
    
    def _load_matrix(self):
        """Load authority matrix from policy registry"""
        matrix_config = self.policy_registry.get_policy("authority_matrix", {})
        
        # Load role hierarchy
        self.role_hierarchy = matrix_config.get("role_hierarchy", {
            "team_lead": 1,
            "senior_engineer": 1,
            "engineering_manager": 2,
            "security_champion": 2,
            "architect": 2,
            "director": 3,
            "vp_engineering": 4,
            "cto": 5,
            "ceo": 6,
            "executive_committee": 6
        })
        
        # Load decision authorities
        for decision_type_str, authority_config in matrix_config.get("decisions", {}).items():
            decision_type = DecisionType(decision_type_str)
            
            authority = DecisionAuthority(
                decision_type=decision_type,
                accountable=authority_config["accountable"],
                responsible=authority_config.get("responsible", []),
                consulted=authority_config.get("consulted", []),
                informed=authority_config.get("informed", []),
                min_approval_level=AuthorityLevel(authority_config.get("min_approval_level", 1)),
                requires_second_approval=authority_config.get("requires_second_approval", False),
                max_delegation_level=authority_config.get("max_delegation_level", 1)
            )
            
            self.authority_matrix[decision_type] = authority
    
    def get_authority(self, decision_type: DecisionType) -> Optional[DecisionAuthority]:
        """Get authority definition for decision type"""
        return self.authority_matrix.get(decision_type)
    
    def check_authority(self,
                       actor_id: str,
                       actor_role: str,
                       decision_type: DecisionType,
                       action: str = "decide") -> Dict[str, Any]:
        """
        Check if actor has authority for a decision
        
        Args:
            actor_id: Actor identifier
            actor_role: Actor role
            decision_type: Type of decision
            action: Action being performed (decide, approve, delegate)
        
        Returns:
            Authority check result
        """
        authority = self.authority_matrix.get(decision_type)
        if not authority:
            return {
                "has_authority": False,
                "reason": f"No authority defined for {decision_type.value}",
                "required_level": None,
                "actor_level": None
            }
        
        actor_level = self.role_hierarchy.get(actor_role, 0)
        required_level = authority.min_approval_level.value
        
        # Check if actor is in responsible list for 'decide' action
        if action == "decide":
            if actor_role not in authority.responsible and actor_role != authority.accountable:
                return {
                    "has_authority": False,
                    "reason": f"Role {actor_role} is not responsible for {decision_type.value}",
                    "required_role": authority.responsible,
                    "actor_role": actor_role
                }
        
        # Check if actor is accountable for 'approve' action
        if action == "approve":
            if actor_role != authority.accountable and actor_level < required_level:
                return {
                    "has_authority": False,
                    "reason": f"Insufficient authority level for approval",
                    "required_level": authority.min_approval_level.name,
                    "actor_level": AuthorityLevel(actor_level).name if actor_level > 0 else "UNKNOWN"
                }
        
        # Check delegation
        if action == "delegate":
            if actor_level > authority.max_delegation_level:
                return {
                    "has_authority": False,
                    "reason": f"Cannot delegate beyond level {authority.max_delegation_level}",
                    "actor_level": actor_level
                }
        
        return {
            "has_authority": True,
            "actor_level": AuthorityLevel(actor_level).name if actor_level > 0 else "UNKNOWN",
            "required_level": authority.min_approval_level.name,
            "raci_role": self._get_raci_role(actor_role, authority)
        }
    
    def _get_raci_role(self, actor_role: str, authority: DecisionAuthority) -> Optional[RACIType]:
        """Get RACI role for actor"""
        if actor_role == authority.accountable:
            return RACIType.ACCOUNTABLE
        elif actor_role in authority.responsible:
            return RACIType.RESPONSIBLE
        elif actor_role in authority.consulted:
            return RACIType.CONSULTED
        elif actor_role in authority.informed:
            return RACIType.INFORMED
        return None
    
    async def require_approval(self,
                              decision_id: str,
                              decision_type: DecisionType,
                              context: Dict[str, Any],
                              requester_id: str,
                              requester_role: str) -> Dict[str, Any]:
        """
        Require approval for a decision
        
        Args:
            decision_id: Unique decision identifier
            decision_type: Type of decision
            context: Decision context
            requester_id: Requester identifier
            requester_role: Requester role
        
        Returns:
            Approval request result
        """
        authority = self.authority_matrix.get(decision_type)
        if not authority:
            raise ValueError(f"No authority defined for {decision_type.value}")
        
        # Check if requester has authority to request
        check = self.check_authority(requester_id, requester_role, decision_type, "decide")
        if not check["has_authority"]:
            raise PermissionError(check["reason"])
        
        # Determine approvers
        approvers = self._determine_approvers(authority, requester_role)
        
        # Create approval request
        approval_request = {
            "decision_id": decision_id,
            "decision_type": decision_type.value,
            "requester_id": requester_id,
            "requester_role": requester_role,
            "approvers": approvers,
            "context": context,
            "status": "pending",
            "created_at": datetime.utcnow().isoformat(),
            "required_approvals": 2 if authority.requires_second_approval else 1,
            "current_approvals": 0,
            "approval_chain": []
        }
        
        # Log approval request
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=requester_id,
            action="approval_requested",
            action_category="CREATE",
            resource_type="approval_request",
            resource_id=decision_id,
            after_state={
                "decision_type": decision_type.value,
                "approvers": approvers,
                "required_approvals": approval_request["required_approvals"]
            }
        )
        
        # Create human review if needed
        if authority.min_approval_level.value >= AuthorityLevel.L3_DIRECTOR.value:
            review_id = await self.escalation_service.create_human_review(
                task_type=f"{decision_type.value}_approval",
                priority=self._map_authority_to_priority(authority.min_approval_level),
                title=f"Approval Required: {decision_type.value} decision",
                context=context,
                description=f"Decision {decision_id} requires {authority.min_approval_level.name} approval"
            )
            approval_request["review_id"] = review_id
        
        return approval_request
    
    def _determine_approvers(self, authority: DecisionAuthority, requester_role: str) -> List[str]:
        """Determine list of approvers"""
        approvers = [authority.accountable]
        
        # Add second approver if required
        if authority.requires_second_approval:
            # Find next level up
            requester_level = self.role_hierarchy.get(requester_role, 0)
            for role, level in self.role_hierarchy.items():
                if level == requester_level + 1:
                    approvers.append(role)
                    break
        
        return approvers
    
    def _map_authority_to_priority(self, level: AuthorityLevel) -> int:
        """Map authority level to escalation priority"""
        mapping = {
            AuthorityLevel.L1_TEAM: 3,
            AuthorityLevel.L2_MANAGER: 3,
            AuthorityLevel.L3_DIRECTOR: 2,
            AuthorityLevel.L4_VP: 2,
            AuthorityLevel.L5_CTO: 1,
            AuthorityLevel.L6_EXECUTIVE: 1
        }
        return mapping.get(level, 3)
    
    async def delegate_authority(self,
                                delegator_id: str,
                                delegator_role: str,
                                delegate_id: str,
                                delegate_role: str,
                                decision_type: DecisionType,
                                duration_hours: int = 24,
                                reason: str = "") -> Dict[str, Any]:
        """
        Delegate authority to another role
        
        Args:
            delegator_id: Delegator identifier
            delegator_role: Delegator role
            delegate_id: Delegate identifier
            delegate_role: Delegate role
            decision_type: Type of decision
            duration_hours: Delegation duration
            reason: Delegation reason
        
        Returns:
            Delegation result
        """
        # Check if delegator has authority
        check = self.check_authority(delegator_id, delegator_role, decision_type, "delegate")
        if not check["has_authority"]:
            raise PermissionError(check["reason"])
        
        # Check if already delegated
        delegation_key = f"{delegator_id}:{decision_type.value}"
        if delegation_key in self.active_delegations:
            raise PermissionError("Authority already delegated")
        
        # Create delegation
        delegation = {
            "delegator_id": delegator_id,
            "delegator_role": delegator_role,
            "delegate_id": delegate_id,
            "delegate_role": delegate_role,
            "decision_type": decision_type.value,
            "delegated_at": datetime.utcnow().isoformat(),
            "expires_at": datetime.utcnow().timestamp() + (duration_hours * 3600),
            "reason": reason,
            "active": True
        }
        
        self.active_delegations[delegation_key] = delegation
        
        # Log delegation
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=delegator_id,
            action="authority_delegated",
            action_category="UPDATE",
            resource_type="authority",
            resource_id=decision_type.value,
            after_state={
                "delegate_id": delegate_id,
                "delegate_role": delegate_role,
                "duration_hours": duration_hours,
                "reason": reason
            }
        )
        
        return {
            "status": "delegated",
            "delegation": delegation,
            "expires_at": delegation["expires_at"]
        }
    
    def check_delegation(self, actor_id: str, decision_type: DecisionType) -> Optional[Dict[str, Any]]:
        """Check if actor has active delegation for decision type"""
        for delegation_key, delegation in self.active_delegations.items():
            if (delegation["delegate_id"] == actor_id and 
                delegation["decision_type"] == decision_type.value and
                delegation["active"]):
                
                # Check if expired
                if datetime.utcnow().timestamp() > delegation["expires_at"]:
                    delegation["active"] = False
                    return None
                
                return delegation
        
        return None
    
    def get_raci_matrix(self, decision_type: DecisionType) -> Dict[str, List[str]]:
        """
        Get RACI matrix for a decision type
        
        Returns:
            Dictionary with R, A, C, I roles
        """
        authority = self.authority_matrix.get(decision_type)
        if not authority:
            return {}
        
        return {
            "Responsible": authority.responsible,
            "Accountable": [authority.accountable],
            "Consulted": authority.consulted,
            "Informed": authority.informed
        }
    
    def list_authorities(self) -> List[Dict[str, Any]]:
        """List all defined authorities"""
        return [
            {
                "decision_type": auth.decision_type.value,
                "accountable": auth.accountable,
                "responsible": auth.responsible,
                "min_approval_level": auth.min_approval_level.name,
                "requires_second_approval": auth.requires_second_approval
            }
            for auth in self.authority_matrix.values()
        ]

__all__ = [
    'AuthorityMatrix',
    'RACIType',
    'DecisionType',
    'AuthorityLevel',
    'RACIEntry',
    'DecisionAuthority'
]
