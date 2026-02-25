"""
Emergency Authority System
Version: 5.3.1
Author: Surasak Srisa-ard

Emergency decision-making with:
- Break-glass procedures
- Time-limited emergency powers
- Automatic escalation
- Post-emergency review
- Audit trail
"""
import logging
import asyncio
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger
from .authority_matrix import AuthorityMatrix, DecisionType, AuthorityLevel
from .escalation_service import EscalationService, EscalationLevel

logger = logging.getLogger("emergency_authority")

class EmergencyType(Enum):
    """Types of emergencies"""
    SECURITY_BREACH = "security_breach"
    SYSTEM_OUTAGE = "system_outage"
    DATA_CORRUPTION = "data_corruption"
    COMPLIANCE_VIOLATION = "compliance_violation"
    SAFETY_CRITICAL = "safety_critical"
    FINANCIAL_IMPACT = "financial_impact"

class EmergencyStatus(Enum):
    """Emergency status"""
    DECLARED = "declared"
    ACTIVE = "active"
    CONTAINED = "contained"
    RESOLVED = "resolved"
    REVIEW_PENDING = "review_pending"
    CLOSED = "closed"

@dataclass
class EmergencyAction:
    """Emergency action definition"""
    action_id: str
    description: str
    automated: bool
    requires_approval: bool
    rollback_procedure: str
    estimated_impact: str

class EmergencyAuthority:
    """
    Emergency authority management system.
    Handles break-glass procedures and emergency decision-making.
    """
    
    def __init__(self,
                 policy_registry: PolicyRegistry,
                 audit_logger: AuditLogger,
                 authority_matrix: AuthorityMatrix,
                 escalation_service: EscalationService):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.authority_matrix = authority_matrix
        self.escalation_service = escalation_service
        
        self.active_emergencies: Dict[str, Dict[str, Any]] = {}
        self.emergency_history: List[Dict[str, Any]] = []
        self.authorized_breakglass: Dict[str, Dict[str, Any]] = {}
        self._load_emergency_config()
    
    def _load_emergency_config(self):
        """Load emergency configuration"""
        config = self.policy_registry.get_policy("emergency_authority", {})
        
        self.emergency_actions = {
            EmergencyType.SECURITY_BREACH: [
                EmergencyAction("isolate_system", "Isolate affected systems", True, False, 
                              "reconnect_systems", "Service disruption"),
                EmergencyAction("revoke_tokens", "Revoke all active tokens", True, False,
                              "reissue_tokens", "User re-authentication required"),
                EmergencyAction("enable_waf", "Enable strict WAF rules", False, True,
                              "restore_waf_rules", "Potential false positives")
            ],
            EmergencyType.SYSTEM_OUTAGE: [
                EmergencyAction("failover", "Activate failover systems", True, False,
                              "failback", "Brief service interruption"),
                EmergencyAction("scale_emergency", "Emergency scale-up", True, False,
                              "scale_down", "Increased costs"),
                EmergencyAction("disable_features", "Disable non-critical features", False, True,
                              "enable_features", "Reduced functionality")
            ],
            EmergencyType.DATA_CORRUPTION: [
                EmergencyAction("stop_writes", "Stop all write operations", True, False,
                              "resume_writes", "Write unavailability"),
                EmergencyAction("restore_backup", "Restore from last backup", False, True,
                              "none", "Data loss since backup"),
                EmergencyAction("isolate_data", "Isolate corrupted data", True, False,
                              "reintegrate_data", "Data unavailability")
            ],
            EmergencyType.COMPLIANCE_VIOLATION: [
                EmergencyAction("block_processing", "Block data processing", True, False,
                              "resume_processing", "Service disruption"),
                EmergencyAction("notify_dpo", "Notify Data Protection Officer", False, False,
                              "none", "Regulatory notification"),
                EmergencyAction("audit_logs", "Generate audit report", True, False,
                              "none", "Resource usage")
            ],
            EmergencyType.SAFETY_CRITICAL: [
                EmergencyAction("emergency_stop", "Emergency system stop", True, False,
                              "restart_procedure", "Full service outage"),
                EmergencyAction("notify_authorities", "Notify regulatory authorities", False, True,
                              "none", "Regulatory scrutiny"),
                EmergencyAction("preserve_evidence", "Preserve all system logs", True, False,
                              "none", "Storage usage")
            ],
            EmergencyType.FINANCIAL_IMPACT: [
                EmergencyAction("freeze_transactions", "Freeze financial transactions", True, False,
                              "unfreeze_transactions", "Transaction delays"),
                EmergencyAction("notify_finance", "Notify finance team", False, False,
                              "none", "Operational notification"),
                EmergencyAction("enable_audit", "Enable full audit mode", True, False,
                              "disable_audit", "Performance impact")
            ]
        }
        
        self.breakglass_duration = config.get("breakglass_duration_hours", 4)
        self.emergency_timeout = config.get("emergency_timeout_hours", 24)
        self.auto_escalate_after = config.get("auto_escalate_after_minutes", 15)
    
    async def declare_emergency(self,
                               declarer_id: str,
                               declarer_role: str,
                               emergency_type: EmergencyType,
                               description: str,
                               affected_systems: List[str],
                               estimated_severity: int = 3) -> Dict[str, Any]:
        """
        Declare an emergency situation
        
        Args:
            declarer_id: Person declaring emergency
            declarer_role: Declarer role
            emergency_type: Type of emergency
            description: Emergency description
            affected_systems: List of affected systems
            estimated_severity: Severity 1-5
        
        Returns:
            Emergency declaration result
        """
        # Check if declarer has authority
        check = self.authority_matrix.check_authority(
            declarer_id,
            declarer_role,
            DecisionType.EMERGENCY,
            "decide"
        )
        
        if not check["has_authority"]:
            # Allow L2+ to declare emergencies even without explicit authority
            if check["actor_level"] not in [AuthorityLevel.L2_MANAGER.name, 
                                           AuthorityLevel.L3_DIRECTOR.name,
                                           AuthorityLevel.L4_VP.name,
                                           AuthorityLevel.L5_CTO.name]:
                raise PermissionError(f"Insufficient authority: {check['reason']}")
        
        # Create emergency ID
        emergency_id = f"EMRG-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{declarer_id[:6].upper()}"
        
        emergency = {
            "emergency_id": emergency_id,
            "emergency_type": emergency_type.value,
            "declarer_id": declarer_id,
            "declarer_role": declarer_role,
            "description": description,
            "affected_systems": affected_systems,
            "severity": estimated_severity,
            "status": EmergencyStatus.DECLARED.value,
            "declared_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(hours=self.emergency_timeout)).isoformat(),
            "actions_taken": [],
            "approvals": [],
            "notifications_sent": [],
            "estimated_resolution": None,
            "actual_resolution": None
        }
        
        self.active_emergencies[emergency_id] = emergency
        
        # Log emergency declaration
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=declarer_id,
            action="emergency_declared",
            action_category="CREATE",
            resource_type="emergency",
            resource_id=emergency_id,
            after_state={
                "emergency_type": emergency_type.value,
                "severity": estimated_severity,
                "affected_systems": affected_systems
            },
            compliance_tags=["EMERGENCY", "BREAK_GLASS"]
        )
        
        # Send immediate notifications
        await self._notify_emergency_contacts(emergency)
        
        # Activate break-glass for declarer
        breakglass_result = await self.activate_breakglass(
            declarer_id, 
            declarer_role,
            emergency_id,
            f"Emergency declaration: {description}"
        )
        
        # Schedule auto-escalation
        asyncio.create_task(self._schedule_escalation(emergency_id))
        
        return {
            "emergency_id": emergency_id,
            "status": EmergencyStatus.DECLARED.value,
            "breakglass_activated": breakglass_result["activated"],
            "expires_at": emergency["expires_at"],
            "available_actions": self._get_available_actions(emergency_type)
        }
    
    async def activate_breakglass(self,
                                 user_id: str,
                                 user_role: str,
                                 emergency_id: Optional[str] = None,
                                 reason: str = "") -> Dict[str, Any]:
        """
        Activate break-glass access for emergency
        
        Args:
            user_id: User requesting break-glass
            user_role: User role
            emergency_id: Associated emergency ID
            reason: Reason for break-glass
        
        Returns:
            Break-glass activation result
        """
        # Check minimum authority level (L2+)
        check = self.authority_matrix.check_authority(
            user_id, 
            user_role,
            DecisionType.EMERGENCY,
            "decide"
        )
        
        actor_level = self.authority_matrix.role_hierarchy.get(user_role, 0)
        if actor_level < AuthorityLevel.L2_MANAGER.value:
            raise PermissionError("Break-glass requires L2+ authority")
        
        breakglass_id = f"BG-{user_id}-{datetime.utcnow().strftime('%H%M%S')}"
        
        breakglass = {
            "breakglass_id": breakglass_id,
            "user_id": user_id,
            "user_role": user_role,
            "emergency_id": emergency_id,
            "reason": reason,
            "activated_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(hours=self.breakglass_duration)).isoformat(),
            "active": True,
            "elevated_permissions": self._get_elevated_permissions(user_role),
            "actions_performed": []
        }
        
        self.authorized_breakglass[breakglass_id] = breakglass
        
        # Log break-glass activation
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=user_id,
            action="breakglass_activated",
            action_category="SECURITY",
            resource_type="breakglass",
            resource_id=breakglass_id,
            after_state={
                "emergency_id": emergency_id,
                "reason": reason,
                "duration_hours": self.breakglass_duration
            },
            compliance_tags=["BREAK_GLASS", "EMERGENCY_ACCESS"]
        )
        
        # Notify security team
        await self.escalation_service.send_notification(
            channel="SECURITY_TEAM",
            message=f"🚨 BREAK-GLASS activated by {user_id} ({user_role})",
            priority=1
        )
        
        return {
            "breakglass_id": breakglass_id,
            "activated": True,
            "expires_at": breakglass["expires_at"],
            "elevated_permissions": breakglass["elevated_permissions"]
        }
    
    async def execute_emergency_action(self,
                                      emergency_id: str,
                                      action_id: str,
                                      executor_id: str,
                                      executor_role: str,
                                      parameters: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Execute an emergency action
        
        Args:
            emergency_id: Emergency ID
            action_id: Action to execute
            executor_id: Person executing action
            executor_role: Executor role
            parameters: Action parameters
        
        Returns:
            Action execution result
        """
        if emergency_id not in self.active_emergencies:
            raise ValueError(f"Emergency {emergency_id} not found")
        
        emergency = self.active_emergencies[emergency_id]
        
        # Check if executor has break-glass or emergency authority
        has_authority = self._check_emergency_authority(executor_id, emergency_id)
        
        if not has_authority:
            # Check if in responsible list for this emergency type
            check = self.authority_matrix.check_authority(
                executor_id,
                executor_role,
                DecisionType.EMERGENCY,
                "decide"
            )
            if not check["has_authority"]:
                raise PermissionError("No emergency authority")
        
        # Find action
        emergency_type = EmergencyType(emergency["emergency_type"])
        available_actions = self.emergency_actions.get(emergency_type, [])
        action = next((a for a in available_actions if a.action_id == action_id), None)
        
        if not action:
            raise ValueError(f"Action {action_id} not available for {emergency_type.value}")
        
        # Check if approval required
        if action.requires_approval:
            approval_check = self._check_action_approval(emergency_id, action_id)
            if not approval_check["approved"]:
                return {
                    "status": "approval_required",
                    "action_id": action_id,
                    "required_approvers": approval_check["required_approvers"]
                }
        
        # Execute action (simulated)
        execution_result = await self._execute_action(action, parameters or {})
        
        # Record action
        action_record = {
            "action_id": action_id,
            "description": action.description,
            "executed_by": executor_id,
            "executed_at": datetime.utcnow().isoformat(),
            "parameters": parameters,
            "result": execution_result,
            "automated": action.automated
        }
        
        emergency["actions_taken"].append(action_record)
        
        # Log action
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=executor_id,
            action="emergency_action_executed",
            action_category="EXECUTE",
            resource_type="emergency_action",
            resource_id=action_id,
            after_state={
                "emergency_id": emergency_id,
                "result": execution_result["status"],
                "automated": action.automated
            },
            compliance_tags=["EMERGENCY", "BREAK_GLASS"]
        )
        
        return {
            "action_id": action_id,
            "status": "executed",
            "result": execution_result,
            "rollback_procedure": action.rollback_procedure
        }
    
    async def resolve_emergency(self,
                               emergency_id: str,
                               resolver_id: str,
                               resolution_notes: str,
                               follow_up_actions: List[str]) -> Dict[str, Any]:
        """
        Mark emergency as resolved
        
        Args:
            emergency_id: Emergency ID
            resolver_id: Person resolving
            resolution_notes: Resolution notes
            follow_up_actions: Required follow-up actions
        
        Returns:
            Resolution result
        """
        if emergency_id not in self.active_emergencies:
            raise ValueError(f"Emergency {emergency_id} not found")
        
        emergency = self.active_emergencies[emergency_id]
        
        # Update status
        emergency["status"] = EmergencyStatus.RESOLVED.value
        emergency["resolved_at"] = datetime.utcnow().isoformat()
        emergency["resolved_by"] = resolver_id
        emergency["resolution_notes"] = resolution_notes
        emergency["follow_up_actions"] = follow_up_actions
        emergency["review_scheduled"] = (datetime.utcnow() + timedelta(days=1)).isoformat()
        
        # Move to history
        self.emergency_history.append(emergency)
        del self.active_emergencies[emergency_id]
        
        # Revoke all break-glass for this emergency
        await self._revoke_emergency_breakglass(emergency_id)
        
        # Log resolution
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=resolver_id,
            action="emergency_resolved",
            action_category="UPDATE",
            resource_type="emergency",
            resource_id=emergency_id,
            after_state={
                "resolution_notes": resolution_notes[:500],
                "follow_up_count": len(follow_up_actions)
            },
            compliance_tags=["EMERGENCY", "RESOLVED"]
        )
        
        # Schedule post-emergency review
        await self._schedule_post_emergency_review(emergency_id)
        
        return {
            "emergency_id": emergency_id,
            "status": EmergencyStatus.RESOLVED.value,
            "review_scheduled": emergency["review_scheduled"],
            "follow_up_required": len(follow_up_actions) > 0
        }
    
    def _check_emergency_authority(self, user_id: str, emergency_id: str) -> bool:
        """Check if user has emergency authority"""
        # Check active break-glass
        for breakglass in self.authorized_breakglass.values():
            if breakglass["user_id"] == user_id and breakglass["active"]:
                if breakglass["emergency_id"] == emergency_id or not breakglass["emergency_id"]:
                    return True
        return False
    
    def _check_action_approval(self, emergency_id: str, action_id: str) -> Dict[str, Any]:
        """Check if action has required approvals"""
        # For now, require one additional approval for sensitive actions
        sensitive_actions = ["restore_backup", "emergency_stop", "notify_authorities"]
        
        if action_id in sensitive_actions:
            return {
                "approved": False,
                "required_approvers": 1,
                "current_approvers": 0
            }
        
        return {"approved": True}
    
    async def _execute_action(self, action: EmergencyAction, parameters: Dict) -> Dict[str, Any]:
        """Execute emergency action (placeholder)"""
        # In real implementation, this would execute actual emergency procedures
        return {
            "status": "success",
            "action": action.action_id,
            "executed_at": datetime.utcnow().isoformat(),
            "automated": action.automated
        }
    
    async def _notify_emergency_contacts(self, emergency: Dict[str, Any]):
        """Notify emergency contacts"""
        contacts = [
            ("SECURITY_TEAM", 1),
            ("ONCALL_MANAGER", 2),
            ("INCIDENT_COMMANDER", 1)
        ]
        
        for channel, priority in contacts:
            try:
                await self.escalation_service.send_notification(
                    channel=channel,
                    message=f"🚨 EMERGENCY DECLARED: {emergency['emergency_type']}\n"
                           f"ID: {emergency['emergency_id']}\n"
                           f"Severity: {emergency['severity']}/5\n"
                           f"Declared by: {emergency['declarer_id']}",
                    priority=priority
                )
                emergency["notifications_sent"].append({
                    "channel": channel,
                    "sent_at": datetime.utcnow().isoformat()
                })
            except Exception as e:
                logger.error(f"Failed to notify {channel}: {e}")
    
    async def _schedule_escalation(self, emergency_id: str):
        """Schedule automatic escalation"""
        await asyncio.sleep(self.auto_escalate_after * 60)  # Convert to seconds
        
        if emergency_id in self.active_emergencies:
            emergency = self.active_emergencies[emergency_id]
            if emergency["status"] in [EmergencyStatus.DECLARED.value, EmergencyStatus.ACTIVE.value]:
                # Auto-escalate
                await self.escalation_service.escalate(
                    task_type="emergency",
                    current_level=EscalationLevel.L2,
                    reason=f"Emergency {emergency_id} auto-escalated after {self.auto_escalate_after} minutes"
                )
                
                await self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="emergency_system",
                    action="emergency_auto_escalated",
                    action_category="ESCALATE",
                    resource_type="emergency",
                    resource_id=emergency_id,
                    after_state={"escalation_reason": "timeout"}
                )
    
    async def _revoke_emergency_breakglass(self, emergency_id: str):
        """Revoke break-glass access for emergency"""
        for breakglass_id, breakglass in list(self.authorized_breakglass.items()):
            if breakglass["emergency_id"] == emergency_id:
                breakglass["active"] = False
                await self.audit_logger.log(
                    actor_type="SYSTEM",
                    actor_id="emergency_system",
                    action="breakglass_revoked",
                    action_category="SECURITY",
                    resource_type="breakglass",
                    resource_id=breakglass_id,
                    after_state={"reason": "emergency_resolved"}
                )
    
    async def _schedule_post_emergency_review(self, emergency_id: str):
        """Schedule post-emergency review"""
        # Create review task
        await self.escalation_service.create_human_review(
            task_type="post_emergency_review",
            priority=2,
            title=f"Post-Emergency Review: {emergency_id}",
            description="Review emergency response and identify improvements",
            context={"emergency_id": emergency_id}
        )
    
    def _get_elevated_permissions(self, user_role: str) -> List[str]:
        """Get elevated permissions for break-glass"""
        base_permissions = [
            "emergency:read",
            "emergency:execute",
            "system:read",
            "logs:read"
        ]
        
        # Add role-specific permissions
        if user_role in ["security_champion", "engineering_manager"]:
            base_permissions.extend([
                "security:modify",
                "firewall:modify",
                "access:revoke"
            ])
        
        if user_role in ["director", "vp_engineering", "cto"]:
            base_permissions.extend([
                "policy:override",
                "deployment:force",
                "system:modify"
            ])
        
        return base_permissions
    
    def _get_available_actions(self, emergency_type: EmergencyType) -> List[Dict[str, Any]]:
        """Get available actions for emergency type"""
        actions = self.emergency_actions.get(emergency_type, [])
        return [
            {
                "action_id": a.action_id,
                "description": a.description,
                "automated": a.automated,
                "requires_approval": a.requires_approval,
                "estimated_impact": a.estimated_impact
            }
            for a in actions
        ]
    
    def get_active_emergencies(self) -> List[Dict[str, Any]]:
        """Get all active emergencies"""
        return list(self.active_emergencies.values())
    
    def get_emergency_history(self, 
                             start_date: Optional[datetime] = None,
                             end_date: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get emergency history"""
        history = self.emergency_history
        
        if start_date:
            history = [h for h in history if datetime.fromisoformat(h["declared_at"]) >= start_date]
        
        if end_date:
            history = [h for h in history if datetime.fromisoformat(h["declared_at"]) <= end_date]
        
        return history

__all__ = [
    'EmergencyAuthority',
    'EmergencyType',
    'EmergencyStatus',
    'EmergencyAction'
]
