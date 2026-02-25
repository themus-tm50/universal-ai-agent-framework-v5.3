"""
Core Services Module

Provides the foundational services for enterprise AI governance:
- Audit logging with compliance tagging
- Policy evaluation and enforcement
- Agent isolation and capability management
- Escalation matrix implementation
- Decision signing and verification
- Authority matrix with RACI enforcement
- Policy override management
- Emergency authority and break-glass
- Cross-project veto rights

All services are designed with enterprise requirements in mind:
- Immutable audit trails
- Real-time policy enforcement
- Strict resource isolation
- Multi-level escalation paths
- Decision authority enforcement
"""
from .audit_logger import AuditLogger
from .policy_engine import PolicyEngine, EnforcementDecision, PolicyEvaluationContext
from .agent_isolation import AgentIsolationService, AgentBoundary, ResourceScope, Capability
from .escalation_service import EscalationService, EscalationLevel
from .policy_registry import PolicyRegistry
from .decision_signer import DecisionSigner
from .authority_matrix import AuthorityMatrix, DecisionType, AuthorityLevel, RACIAssignment
from .override_policy import OverridePolicy, OverrideStatus, OverrideType, OverrideJustification
from .emergency_authority import EmergencyAuthority, EmergencyType, EmergencyStatus, EmergencyAction
from .cross_project_veto import CrossProjectVeto, VetoType, VetoStatus, ImpactSeverity, DependencyLink, ImpactAssessment

__all__ = [
    'AuditLogger',
    'PolicyEngine',
    'EnforcementDecision',
    'PolicyEvaluationContext',
    'AgentIsolationService',
    'AgentBoundary',
    'ResourceScope',
    'Capability',
    'EscalationService',
    'EscalationLevel',
    'PolicyRegistry',
    'DecisionSigner',
    'AuthorityMatrix',
    'DecisionType',
    'AuthorityLevel',
    'RACIAssignment',
    'OverridePolicy',
    'OverrideStatus',
    'OverrideType',
    'OverrideJustification',
    'EmergencyAuthority',
    'EmergencyType',
    'EmergencyStatus',
    'EmergencyAction',
    'CrossProjectVeto',
    'VetoType',
    'VetoStatus',
    'ImpactSeverity',
    'DependencyLink',
    'ImpactAssessment'
]
