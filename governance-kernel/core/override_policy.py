"""
Override Policy System
Version: 5.3.1
Author: Surasak Srisa-ard

Policy override management with:
- Override request workflow
- Justification tracking
- Time-limited overrides
- Automatic expiration
- Audit trail
"""
import logging
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger
from .authority_matrix import AuthorityMatrix, DecisionType, AuthorityLevel

logger = logging.getLogger("override_policy")

class OverrideStatus(Enum):
    """Override request status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    REVOKED = "revoked"
    ACTIVE = "active"

class OverrideType(Enum):
    """Types of overrides"""
    POLICY_EXCEPTION = "policy_exception"
    THRESHOLD_ADJUSTMENT = "threshold_adjustment"
    TIMELINE_EXTENSION = "timeline_extension"
    REQUIREMENT_WAIVER = "requirement_waiver"

@dataclass
class OverrideJustification:
    """Override justification"""
    business_impact: str
    risk_assessment: str
    mitigation_plan: str
    alternative_considered: str
    stakeholder_approval: List[str]

class OverridePolicy:
    """
    Policy override management system.
    Handles override requests, approvals, and tracking.
    """
    
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 authority_matrix: AuthorityMatrix):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.authority_matrix = authority_matrix
        
        self.active_overrides: Dict[str, Dict[str, Any]] = {}
        self.override_history: List[Dict[str, Any]] = []
        self._load_overrides()
    
    def _load_overrides(self):
        """Load active overrides from policy registry"""
        stored_overrides = self.policy_registry.get_policy("active_overrides", {})
        for override_id, override_data in stored_overrides.items():
            # Check if expired
            expires_at = datetime.fromisoformat(override_data.get("expires_at", ""))
            if datetime.utcnow() > expires_at:
                override_data["status"] = OverrideStatus.EXPIRED.value
            else:
                self.active_overrides[override_id] = override_data
    
    async def request_override(self,
                              requester_id: str,
                              requester_role: str,
                              override_type: OverrideType,
                              policy_path: str,
                              current_value: Any,
                              proposed_value: Any,
                              justification: OverrideJustification,
                              duration_hours: int = 24) -> Dict[str, Any]:
        """
        Request a policy override
        
        Args:
            requester_id: Requester identifier
            requester_role: Requester role
            override_type: Type of override
            policy_path: Path to policy being overridden
            current_value: Current policy value
            proposed_value: Proposed override value
            justification: Override justification
            duration_hours: Requested duration
        
        Returns:
            Override request result
        """
        # Check if requester has authority
        check = self.authority_matrix.check_authority(
            requester_id, 
            requester_role, 
            DecisionType.POLICY,
            "decide"
        )
        
        if not check["has_authority"]:
            raise PermissionError(f"Insufficient authority: {check['reason']}")
        
        # Create override request
        override_id = f"OVR-{datetime.utcnow().strftime('%Y%m%d')}-{requester_id[:8].upper()}"
        
        override_request = {
            "override_id": override_id,
            "override_type": override_type.value,
            "policy_path": policy_path,
            "current_value": current_value,
            "proposed_value": proposed_value,
            "justification": {
                "business_impact": justification.business_impact,
                "risk_assessment": justification.risk_assessment,
                "mitigation_plan": justification.mitigation_plan,
                "alternative_considered": justification.alternative_considered,
                "stakeholder_approval": justification.stakeholder_approval
            },
            "requester_id": requester_id,
            "requester_role": requester_role,
            "requester_level": check["actor_level"],
            "status": OverrideStatus.PENDING.value,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(hours=duration_hours)).isoformat(),
            "duration_hours": duration_hours,
            "approvals": [],
            "rejections": []
        }
        
        # Auto-approve for senior roles (L4+)
        if check["actor_level"] in [AuthorityLevel.L4_VP.name, AuthorityLevel.L5_CTO.name, AuthorityLevel.L6_EXECUTIVE.name]:
            override_request["status"] = OverrideStatus.ACTIVE.value
            self.active_overrides[override_id] = override_request
            
            await self.audit_logger.log(
                actor_type="HUMAN",
                actor_id=requester_id,
                action="override_auto_approved",
                action_category="UPDATE",
                resource_type="policy_override",
                resource_id=override_id,
                after_state={
                    "policy_path": policy_path,
                    "proposed_value": str(proposed_value)[:500],
                    "duration_hours": duration_hours
                }
            )
        else:
            # Requires approval
            await self.audit_logger.log(
                actor_type="HUMAN",
                actor_id=requester_id,
                action="override_requested",
                action_category="CREATE",
                resource_type="policy_override",
                resource_id=override_id,
                after_state={
                    "policy_path": policy_path,
                    "justification": justification.business_impact[:200]
                }
            )
        
        return {
            "override_id": override_id,
            "status": override_request["status"],
            "requires_approval": override_request["status"] == OverrideStatus.PENDING.value,
            "expires_at": override_request["expires_at"]
        }
    
    async def approve_override(self,
                              override_id: str,
                              approver_id: str,
                              approver_role: str,
                              notes: str = "") -> Dict[str, Any]:
        """
        Approve a pending override request
        
        Args:
            override_id: Override request ID
            approver_id: Approver identifier
            approver_role: Approver role
            notes: Approval notes
        
        Returns:
            Approval result
        """
        # Find override request
        override = self._find_override(override_id)
        if not override:
            raise ValueError(f"Override {override_id} not found")
        
        if override["status"] != OverrideStatus.PENDING.value:
            raise ValueError(f"Override is not pending (status: {override['status']})")
        
        # Check approver authority
        check = self.authority_matrix.check_authority(
            approver_id,
            approver_role,
            DecisionType.POLICY,
            "approve"
        )
        
        if not check["has_authority"]:
            raise PermissionError(f"Insufficient authority to approve: {check['reason']}")
        
        # Check if approver is different from requester
        if approver_id == override["requester_id"]:
            raise PermissionError("Cannot approve your own override request")
        
        # Add approval
        approval = {
            "approver_id": approver_id,
            "approver_role": approver_role,
            "approved_at": datetime.utcnow().isoformat(),
            "notes": notes
        }
        
        override["approvals"].append(approval)
        
        # Check if enough approvals
        required_approvals = self._get_required_approvals(override)
        if len(override["approvals"]) >= required_approvals:
            override["status"] = OverrideStatus.ACTIVE.value
            self.active_overrides[override_id] = override
            
            await self.audit_logger.log(
                actor_type="HUMAN",
                actor_id=approver_id,
                action="override_approved",
                action_category="UPDATE",
                resource_type="policy_override",
                resource_id=override_id,
                after_state={
                    "approver_level": check["actor_level"],
                    "total_approvals": len(override["approvals"])
                }
            )
        else:
            await self.audit_logger.log(
                actor_type="HUMAN",
                actor_id=approver_id,
                action="override_approval_partial",
                action_category="UPDATE",
                resource_type="policy_override",
                resource_id=override_id,
                after_state={
                    "current_approvals": len(override["approvals"]),
                    "required_approvals": required_approvals
                }
            )
        
        return {
            "override_id": override_id,
            "status": override["status"],
            "approvals": len(override["approvals"]),
            "required_approvals": required_approvals
        }
    
    async def reject_override(self,
                             override_id: str,
                             rejector_id: str,
                             rejector_role: str,
                             reason: str) -> Dict[str, Any]:
        """
        Reject an override request
        
        Args:
            override_id: Override request ID
            rejector_id: Rejector identifier
            rejector_role: Rejector role
            reason: Rejection reason
        
        Returns:
            Rejection result
        """
        override = self._find_override(override_id)
        if not override:
            raise ValueError(f"Override {override_id} not found")
        
        # Check authority
        check = self.authority_matrix.check_authority(
            rejector_id,
            rejector_role,
            DecisionType.POLICY,
            "approve"
        )
        
        if not check["has_authority"]:
            raise PermissionError("Insufficient authority to reject")
        
        override["status"] = OverrideStatus.REJECTED.value
        override["rejections"].append({
            "rejector_id": rejector_id,
            "rejector_role": rejector_role,
            "rejected_at": datetime.utcnow().isoformat(),
            "reason": reason
        })
        
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=rejector_id,
            action="override_rejected",
            action_category="UPDATE",
            resource_type="policy_override",
            resource_id=override_id,
            after_state={"reason": reason}
        )
        
        return {
            "override_id": override_id,
            "status": OverrideStatus.REJECTED.value
        }
    
    async def revoke_override(self,
                             override_id: str,
                             revoker_id: str,
                             revoker_role: str,
                             reason: str) -> Dict[str, Any]:
        """
        Revoke an active override
        
        Args:
            override_id: Override ID
            revoker_id: Revoker identifier
            revoker_role: Revoker role
            reason: Revocation reason
        
        Returns:
            Revocation result
        """
        if override_id not in self.active_overrides:
            raise ValueError(f"Active override {override_id} not found")
        
        override = self.active_overrides[override_id]
        
        # Check if revoker is original requester or has higher authority
        if revoker_id != override["requester_id"]:
            check = self.authority_matrix.check_authority(
                revoker_id,
                revoker_role,
                DecisionType.POLICY,
                "approve"
            )
            if not check["has_authority"]:
                raise PermissionError("Cannot revoke this override")
        
        override["status"] = OverrideStatus.REVOKED.value
        override["revoked_at"] = datetime.utcnow().isoformat()
        override["revoked_by"] = revoker_id
        override["revocation_reason"] = reason
        
        # Move to history
        self.override_history.append(override)
        del self.active_overrides[override_id]
        
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=revoker_id,
            action="override_revoked",
            action_category="UPDATE",
            resource_type="policy_override",
            resource_id=override_id,
            after_state={"reason": reason}
        )
        
        return {
            "override_id": override_id,
            "status": OverrideStatus.REVOKED.value
        }
    
    def check_override(self, policy_path: str) -> Optional[Dict[str, Any]]:
        """
        Check if there's an active override for a policy path
        
        Args:
            policy_path: Policy path to check
        
        Returns:
            Active override if found, None otherwise
        """
        self._cleanup_expired_overrides()
        
        for override_id, override in self.active_overrides.items():
            if (override["policy_path"] == policy_path and 
                override["status"] == OverrideStatus.ACTIVE.value):
                return override
        
        return None
    
    def _find_override(self, override_id: str) -> Optional[Dict[str, Any]]:
        """Find override by ID"""
        if override_id in self.active_overrides:
            return self.active_overrides[override_id]
        
        # Check in history
        for override in self.override_history:
            if override["override_id"] == override_id:
                return override
        
        return None
    
    def _get_required_approvals(self, override: Dict[str, Any]) -> int:
        """Get number of required approvals based on override type"""
        override_type = override.get("override_type")
        
        # High-risk overrides need more approvals
        if override_type in [OverrideType.REQUIREMENT_WAIVER.value, OverrideType.POLICY_EXCEPTION.value]:
            return 2
        
        return 1
    
    def _cleanup_expired_overrides(self):
        """Clean up expired overrides"""
        now = datetime.utcnow()
        expired = []
        
        for override_id, override in self.active_overrides.items():
            expires_at = datetime.fromisoformat(override["expires_at"])
            if now > expires_at:
                override["status"] = OverrideStatus.EXPIRED.value
                self.override_history.append(override)
                expired.append(override_id)
        
        for override_id in expired:
            del self.active_overrides[override_id]
    
    def list_active_overrides(self) -> List[Dict[str, Any]]:
        """List all active overrides"""
        self._cleanup_expired_overrides()
        return list(self.active_overrides.values())
    
    def get_override_history(self, 
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get override history with optional date filtering"""
        history = self.override_history
        
        if start_date:
            history = [h for h in history if datetime.fromisoformat(h["created_at"]) >= start_date]
        
        if end_date:
            history = [h for h in history if datetime.fromisoformat(h["created_at"]) <= end_date]
        
        return history

__all__ = [
    'OverridePolicy',
    'OverrideStatus',
    'OverrideType',
    'OverrideJustification'
]
