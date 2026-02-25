"""
Cross-Project Veto Rights System
Version: 5.3.1
Author: Surasak Srisa-ard

Cross-project veto management with:
- Dependency-based veto rights
- Impact assessment
- Veto override with escalation
- Conflict resolution
- Audit trail
"""
import logging
from typing import Dict, Any, List, Optional, Set
from enum import Enum
from dataclasses import dataclass
from datetime import datetime, timedelta

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger
from .authority_matrix import AuthorityMatrix, DecisionType, AuthorityLevel
from .escalation_service import EscalationService, EscalationLevel

logger = logging.getLogger("cross_project_veto")

class VetoType(Enum):
    """Types of vetoes"""
    TECHNICAL_DEPENDENCY = "technical_dependency"
    RESOURCE_CONFLICT = "resource_conflict"
    ARCHITECTURE_IMPACT = "architecture_impact"
    SECURITY_CONCERN = "security_concern"
    COMPLIANCE_IMPACT = "compliance_impact"
    OPERATIONAL_IMPACT = "operational_impact"

class VetoStatus(Enum):
    """Veto status"""
    PENDING = "pending"
    ACTIVE = "active"
    OVERRIDDEN = "overridden"
    RESOLVED = "resolved"
    EXPIRED = "expired"

class ImpactSeverity(Enum):
    """Impact severity levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class DependencyLink:
    """Project dependency link"""
    source_project: str
    target_project: str
    dependency_type: str
    criticality: str
    interfaces: List[str]

@dataclass
class ImpactAssessment:
    """Impact assessment for veto"""
    affected_projects: List[str]
    affected_services: List[str]
    estimated_downtime: str
    data_impact: str
    user_impact: str
    rollback_complexity: str
    mitigation_options: List[str]

class CrossProjectVeto:
    """
    Cross-project veto rights management.
    Handles vetoes based on project dependencies and impacts.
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
        
        self.active_vetoes: Dict[str, Dict[str, Any]] = {}
        self.veto_history: List[Dict[str, Any]] = []
        self.project_dependencies: Dict[str, List[DependencyLink]] = {}
        self._load_dependencies()
    
    def _load_dependencies(self):
        """Load project dependencies from policy registry"""
        deps_config = self.policy_registry.get_policy("project_dependencies", {})
        
        for project_id, deps in deps_config.items():
            self.project_dependencies[project_id] = [
                DependencyLink(
                    source_project=project_id,
                    target_project=d["target_project"],
                    dependency_type=d["dependency_type"],
                    criticality=d["criticality"],
                    interfaces=d.get("interfaces", [])
                )
                for d in deps
            ]
    
    async def register_dependency(self,
                                 source_project: str,
                                 target_project: str,
                                 dependency_type: str,
                                 criticality: str,
                                 interfaces: List[str],
                                 registered_by: str) -> Dict[str, Any]:
        """
        Register a project dependency
        
        Args:
            source_project: Source project ID
            target_project: Target project ID
            dependency_type: Type of dependency
            criticality: Dependency criticality
            interfaces: Affected interfaces
            registered_by: Person registering
        
        Returns:
            Registration result
        """
        dependency = DependencyLink(
            source_project=source_project,
            target_project=target_project,
            dependency_type=dependency_type,
            criticality=criticality,
            interfaces=interfaces
        )
        
        if source_project not in self.project_dependencies:
            self.project_dependencies[source_project] = []
        
        self.project_dependencies[source_project].append(dependency)
        
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=registered_by,
            action="dependency_registered",
            action_category="CREATE",
            resource_type="project_dependency",
            resource_id=f"{source_project}->{target_project}",
            after_state={
                "dependency_type": dependency_type,
                "criticality": criticality,
                "interfaces": interfaces
            }
        )
        
        return {
            "source_project": source_project,
            "target_project": target_project,
            "dependency_type": dependency_type,
            "registered": True
        }
    
    async def assert_veto(self,
                         project_id: str,
                         vetoer_id: str,
                         vetoer_role: str,
                         veto_type: VetoType,
                         target_project: str,
                         target_change: str,
                         impact_assessment: ImpactAssessment,
                         justification: str,
                         proposed_resolution: str) -> Dict[str, Any]:
        """
        Assert a cross-project veto
        
        Args:
            project_id: Project asserting veto
            vetoer_id: Person asserting veto
            vetoer_role: Vetoer role
            veto_type: Type of veto
            target_project: Project being vetoed
            target_change: Change being vetoed
            impact_assessment: Impact assessment
            justification: Veto justification
            proposed_resolution: Proposed resolution
        
        Returns:
            Veto assertion result
        """
        # Check if project has dependency relationship
        if not self._has_dependency_relationship(project_id, target_project):
            raise PermissionError(
                f"No dependency relationship between {project_id} and {target_project}"
            )
        
        # Check vetoer authority
        check = self.authority_matrix.check_authority(
            vetoer_id,
            vetoer_role,
            DecisionType.ARCHITECTURE,
            "decide"
        )
        
        if not check["has_authority"]:
            raise PermissionError(f"Insufficient authority: {check['reason']}")
        
        # Check if vetoer is from affected project
        if not self._is_project_member(vetoer_id, project_id):
            raise PermissionError(f"Must be member of {project_id} to assert veto")
        
        # Create veto
        veto_id = f"VETO-{datetime.utcnow().strftime('%Y%m%d')}-{project_id[:4].upper()}-{target_project[:4].upper()}"
        
        veto = {
            "veto_id": veto_id,
            "project_id": project_id,
            "vetoer_id": vetoer_id,
            "vetoer_role": vetoer_role,
            "veto_type": veto_type.value,
            "target_project": target_project,
            "target_change": target_change,
            "impact_assessment": {
                "affected_projects": impact_assessment.affected_projects,
                "affected_services": impact_assessment.affected_services,
                "estimated_downtime": impact_assessment.estimated_downtime,
                "data_impact": impact_assessment.data_impact,
                "user_impact": impact_assessment.user_impact,
                "rollback_complexity": impact_assessment.rollback_complexity,
                "mitigation_options": impact_assessment.mitigation_options
            },
            "justification": justification,
            "proposed_resolution": proposed_resolution,
            "status": VetoStatus.ACTIVE.value,
            "asserted_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(days=7)).isoformat(),
            "overrides": [],
            "resolutions": []
        }
        
        self.active_vetoes[veto_id] = veto
        
        # Calculate severity
        severity = self._calculate_severity(impact_assessment)
        
        # Log veto
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=vetoer_id,
            action="veto_asserted",
            action_category="CREATE",
            resource_type="cross_project_veto",
            resource_id=veto_id,
            after_state={
                "target_project": target_project,
                "target_change": target_change[:200],
                "severity": severity,
                "veto_type": veto_type.value
            },
            compliance_tags=["CROSS_PROJECT", "VETO"]
        )
        
        # Notify target project
        await self._notify_veto_target(veto)
        
        # If critical severity, escalate immediately
        if severity >= ImpactSeverity.HIGH.value:
            await self.escalation_service.create_human_review(
                task_type="critical_veto",
                priority=1,
                title=f"Critical Cross-Project Veto: {veto_id}",
                description=f"Veto asserted by {project_id} against {target_project}",
                context={"veto_id": veto_id, "severity": severity}
            )
        
        return {
            "veto_id": veto_id,
            "status": VetoStatus.ACTIVE.value,
            "severity": severity,
            "expires_at": veto["expires_at"],
            "requires_resolution": severity >= ImpactSeverity.HIGH.value
        }
    
    async def override_veto(self,
                           veto_id: str,
                           overrider_id: str,
                           overrider_role: str,
                           override_reason: str,
                           risk_acceptance: str) -> Dict[str, Any]:
        """
        Override an active veto
        
        Args:
            veto_id: Veto to override
            overrider_id: Person overriding
            overrider_role: Overrider role
            override_reason: Reason for override
            risk_acceptance: Risk acceptance statement
        
        Returns:
            Override result
        """
        if veto_id not in self.active_vetoes:
            raise ValueError(f"Veto {veto_id} not found")
        
        veto = self.active_vetoes[veto_id]
        
        if veto["status"] != VetoStatus.ACTIVE.value:
            raise ValueError(f"Veto is not active (status: {veto['status']})")
        
        # Check override authority (must be L4+ or target project director)
        check = self.authority_matrix.check_authority(
            overrider_id,
            overrider_role,
            DecisionType.ARCHITECTURE,
            "approve"
        )
        
        actor_level = self.authority_matrix.role_hierarchy.get(overrider_role, 0)
        
        # Must be L4+ or member of target project with L3+
        if actor_level < AuthorityLevel.L4_VP.value:
            if not (self._is_project_member(overrider_id, veto["target_project"]) and 
                    actor_level >= AuthorityLevel.L3_DIRECTOR.value):
                raise PermissionError("Insufficient authority to override veto")
        
        # Add override
        override = {
            "overrider_id": overrider_id,
            "overrider_role": overrider_role,
            "override_reason": override_reason,
            "risk_acceptance": risk_acceptance,
            "overridden_at": datetime.utcnow().isoformat()
        }
        
        veto["overrides"].append(override)
        
        # Check if enough overrides to proceed
        if len(veto["overrides"]) >= 2 or actor_level >= AuthorityLevel.L5_CTO.value:
            veto["status"] = VetoStatus.OVERRIDDEN.value
            
            # Log override
            await self.audit_logger.log(
                actor_type="HUMAN",
                actor_id=overrider_id,
                action="veto_overridden",
                action_category="UPDATE",
                resource_type="cross_project_veto",
                resource_id=veto_id,
                after_state={
                    "override_reason": override_reason[:500],
                    "risk_acceptance": risk_acceptance[:500],
                    "overrider_level": actor_level
                },
                compliance_tags=["CROSS_PROJECT", "VETO_OVERRIDE"]
            )
            
            # Notify vetoing project
            await self._notify_veto_override(veto)
            
            return {
                "veto_id": veto_id,
                "status": VetoStatus.OVERRIDDEN.value,
                "overrides_count": len(veto["overrides"]),
                "can_proceed": True
            }
        else:
            # Partial override, needs another
            await self.audit_logger.log(
                actor_type="HUMAN",
                actor_id=overrider_id,
                action="veto_override_partial",
                action_category="UPDATE",
                resource_type="cross_project_veto",
                resource_id=veto_id,
                after_state={
                    "current_overrides": len(veto["overrides"]),
                    "required_overrides": 2
                }
            )
            
            return {
                "veto_id": veto_id,
                "status": VetoStatus.ACTIVE.value,
                "overrides_count": len(veto["overrides"]),
                "required_overrides": 2,
                "can_proceed": False
            }
    
    async def resolve_veto(self,
                          veto_id: str,
                          resolver_id: str,
                          resolution_type: str,
                          resolution_details: str,
                          preventive_measures: List[str]) -> Dict[str, Any]:
        """
        Resolve a veto through negotiation
        
        Args:
            veto_id: Veto to resolve
            resolver_id: Person resolving
            resolution_type: Type of resolution
            resolution_details: Resolution details
            preventive_measures: Measures to prevent future issues
        
        Returns:
            Resolution result
        """
        if veto_id not in self.active_vetoes:
            raise ValueError(f"Veto {veto_id} not found")
        
        veto = self.active_vetoes[veto_id]
        
        if veto["status"] not in [VetoStatus.ACTIVE.value, VetoStatus.OVERRIDDEN.value]:
            raise ValueError(f"Veto cannot be resolved (status: {veto['status']})")
        
        # Check resolver is from either project
        if not (self._is_project_member(resolver_id, veto["project_id"]) or 
                self._is_project_member(resolver_id, veto["target_project"])):
            raise PermissionError("Must be member of either project to resolve")
        
        resolution = {
            "resolver_id": resolver_id,
            "resolution_type": resolution_type,
            "resolution_details": resolution_details,
            "preventive_measures": preventive_measures,
            "resolved_at": datetime.utcnow().isoformat()
        }
        
        veto["resolutions"].append(resolution)
        veto["status"] = VetoStatus.RESOLVED.value
        
        # Move to history
        self.veto_history.append(veto)
        del self.active_vetoes[veto_id]
        
        # Log resolution
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=resolver_id,
            action="veto_resolved",
            action_category="UPDATE",
            resource_type="cross_project_veto",
            resource_id=veto_id,
            after_state={
                "resolution_type": resolution_type,
                "preventive_measures": preventive_measures
            },
            compliance_tags=["CROSS_PROJECT", "VETO_RESOLVED"]
        )
        
        # Update dependencies if needed
        if resolution_type == "dependency_modified":
            await self._update_dependencies(veto)
        
        return {
            "veto_id": veto_id,
            "status": VetoStatus.RESOLVED.value,
            "resolution_type": resolution_type
        }
    
    def _has_dependency_relationship(self, project_a: str, project_b: str) -> bool:
        """Check if projects have dependency relationship"""
        # Check A depends on B
        if project_a in self.project_dependencies:
            for dep in self.project_dependencies[project_a]:
                if dep.target_project == project_b:
                    return True
        
        # Check B depends on A
        if project_b in self.project_dependencies:
            for dep in self.project_dependencies[project_b]:
                if dep.target_project == project_a:
                    return True
        
        return False
    
    def _is_project_member(self, user_id: str, project_id: str) -> bool:
        """Check if user is member of project"""
        # In real implementation, would check project membership
        # For now, allow all for demo
        return True
    
    def _calculate_severity(self, impact: ImpactAssessment) -> int:
        """Calculate impact severity"""
        severity = ImpactSeverity.LOW.value
        
        # Check affected projects
        if len(impact.affected_projects) > 5:
            severity = max(severity, ImpactSeverity.CRITICAL.value)
        elif len(impact.affected_projects) > 2:
            severity = max(severity, ImpactSeverity.HIGH.value)
        elif len(impact.affected_projects) > 0:
            severity = max(severity, ImpactSeverity.MEDIUM.value)
        
        # Check user impact
        if "all users" in impact.user_impact.lower():
            severity = max(severity, ImpactSeverity.CRITICAL.value)
        elif "significant" in impact.user_impact.lower():
            severity = max(severity, ImpactSeverity.HIGH.value)
        
        # Check data impact
        if "data loss" in impact.data_impact.lower():
            severity = max(severity, ImpactSeverity.CRITICAL.value)
        elif "data corruption" in impact.data_impact.lower():
            severity = max(severity, ImpactSeverity.HIGH.value)
        
        # Check rollback complexity
        if "complex" in impact.rollback_complexity.lower():
            severity = max(severity, ImpactSeverity.HIGH.value)
        
        return severity
    
    async def _notify_veto_target(self, veto: Dict[str, Any]):
        """Notify target project of veto"""
        message = f"""
🛑 CROSS-PROJECT VETO ASSERTED

Veto ID: {veto['veto_id']}
Asserted by: {veto['project_id']}
Target: {veto['target_project']}
Change: {veto['target_change'][:100]}

Impact:
- Affected Projects: {', '.join(veto['impact_assessment']['affected_projects'])}
- User Impact: {veto['impact_assessment']['user_impact']}
- Data Impact: {veto['impact_assessment']['data_impact']}

Proposed Resolution:
{veto['proposed_resolution'][:200]}

Action Required: Contact {veto['vetoer_id']} to resolve
        """
        
        await self.escalation_service.send_notification(
            channel=f"project_{veto['target_project']}",
            message=message,
            priority=2
        )
    
    async def _notify_veto_override(self, veto: Dict[str, Any]):
        """Notify of veto override"""
        message = f"""
⚠️ VETO OVERRIDDEN

Veto ID: {veto['veto_id']}
Overridden by: {veto['overrides'][-1]['overrider_id']}
Risk Acceptance: {veto['overrides'][-1]['risk_acceptance'][:200]}

The change can now proceed despite the veto.
        """
        
        await self.escalation_service.send_notification(
            channel=f"project_{veto['project_id']}",
            message=message,
            priority=1
        )
    
    async def _update_dependencies(self, veto: Dict[str, Any]):
        """Update dependencies after resolution"""
        # In real implementation, would update dependency graph
        logger.info(f"Updating dependencies after veto resolution: {veto['veto_id']}")
    
    def get_active_vetoes(self, 
                         project_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get active vetoes, optionally filtered by project"""
        vetoes = list(self.active_vetoes.values())
        
        if project_id:
            vetoes = [
                v for v in vetoes 
                if v["project_id"] == project_id or v["target_project"] == project_id
            ]
        
        return vetoes
    
    def get_project_dependencies(self, project_id: str) -> List[Dict[str, Any]]:
        """Get dependencies for a project"""
        deps = self.project_dependencies.get(project_id, [])
        return [
            {
                "target_project": d.target_project,
                "dependency_type": d.dependency_type,
                "criticality": d.criticality,
                "interfaces": d.interfaces
            }
            for d in deps
        ]
    
    def check_change_blocked(self, 
                            project_id: str, 
                            change_description: str) -> Optional[Dict[str, Any]]:
        """Check if a change is blocked by active vetoes"""
        for veto in self.active_vetoes.values():
            if (veto["target_project"] == project_id and 
                change_description in veto["target_change"] and
                veto["status"] == VetoStatus.ACTIVE.value):
                return veto
        
        return None

__all__ = [
    'CrossProjectVeto',
    'VetoType',
    'VetoStatus',
    'ImpactSeverity',
    'DependencyLink',
    'ImpactAssessment'
]
