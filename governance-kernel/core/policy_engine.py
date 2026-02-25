"""
Policy Engine
Version: 5.3.1
Author: Surasak Srisa-ard

Real-time policy evaluation with:
- RBAC enforcement
- Context-aware decisions
- Audit logging
- Thai PDPA compliance
"""
import logging
from enum import Enum
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass

from .policy_registry import PolicyRegistry

logger = logging.getLogger("policy_engine")

class EnforcementDecision(Enum):
    """Policy enforcement decisions"""
    ALLOW = "allow"
    DENY = "deny"
    CHALLENGE = "challenge"  # Requires human review
    AUDIT = "audit"          # Allow but log for audit

@dataclass
class PolicyEvaluationContext:
    """Context for policy evaluation"""
    actor_type: str  # HUMAN, AI_AGENT, SYSTEM
    actor_id: str
    actor_roles: List[str]
    action: str
    resource_type: str
    resource_id: str
    environment: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None

class PolicyEngine:
    """
    Real-time policy evaluation engine.
    Evaluates policies against context and returns enforcement decisions.
    """
    
    def __init__(self, policy_registry: PolicyRegistry):
        self.policy_registry = policy_registry
        self.last_reasons: List[str] = []
        self.evaluation_hooks: List[Callable] = []
    
    def evaluate(self, context: Dict[str, Any]) -> EnforcementDecision:
        """
        Evaluate policy against context
        
        Args:
            context: Dictionary containing:
                - actor_type: Type of actor (HUMAN, AI_AGENT, SYSTEM)
                - actor_id: Unique identifier
                - actor_roles: List of roles
                - action: Action being performed
                - resource_type: Type of resource
                - resource_id: Resource identifier
                - environment: Environment details (stage, etc.)
        
        Returns:
            EnforcementDecision: ALLOW, DENY, CHALLENGE, or AUDIT
        """
        self.last_reasons = []
        
        # Extract context
        actor_type = context.get("actor_type", "UNKNOWN")
        actor_id = context.get("actor_id", "unknown")
        actor_roles = context.get("actor_roles", [])
        action = context.get("action", "unknown")
        resource_type = context.get("resource_type", "unknown")
        resource_id = context.get("resource_id", "unknown")
        environment = context.get("environment", {})
        
        # Check 1: System actors bypass most checks
        if actor_type == "SYSTEM":
            self.last_reasons.append("System actor - allowed")
            return EnforcementDecision.ALLOW
        
        # Check 2: RBAC permissions
        rbac_decision = self._check_rbac(actor_roles, action, resource_type)
        if rbac_decision == EnforcementDecision.DENY:
            self.last_reasons.append(f"RBAC denied: {actor_roles} cannot {action} on {resource_type}")
            return EnforcementDecision.DENY
        
        # Check 3: Resource-specific policies
        resource_policy = self._check_resource_policy(resource_type, action, environment)
        if resource_policy == EnforcementDecision.DENY:
            self.last_reasons.append(f"Resource policy denied: {action} on {resource_type}")
            return EnforcementDecision.DENY
        
        # Check 4: Environment restrictions
        env_decision = self._check_environment_restrictions(environment, action)
        if env_decision == EnforcementDecision.DENY:
            self.last_reasons.append(f"Environment restriction denied: {action} in {environment}")
            return EnforcementDecision.DENY
        
        # Check 5: High-risk actions require challenge
        if self._is_high_risk_action(action, resource_type):
            self.last_reasons.append(f"High-risk action requires challenge: {action}")
            return EnforcementDecision.CHALLENGE
        
        # Check 6: Audit requirements
        if self._requires_audit(action, resource_type):
            self.last_reasons.append(f"Audit required for: {action} on {resource_type}")
            return EnforcementDecision.AUDIT
        
        # All checks passed
        self.last_reasons.append("All policy checks passed")
        
        # Call evaluation hooks
        for hook in self.evaluation_hooks:
            try:
                hook(context, EnforcementDecision.ALLOW)
            except Exception as e:
                logger.error(f"Evaluation hook failed: {e}")
        
        return EnforcementDecision.ALLOW
    
    def _check_rbac(self, roles: List[str], action: str, resource_type: str) -> EnforcementDecision:
        """Check RBAC permissions"""
        rbac_config = self.policy_registry.get_policy("rbac.roles", [])
        
        for role_config in rbac_config:
            role_name = role_config.get("name")
            if role_name in roles:
                permissions = role_config.get("permissions", [])
                
                # Check for wildcard permissions
                if "*" in permissions or f"{resource_type}:*" in permissions:
                    return EnforcementDecision.ALLOW
                
                # Check specific permission
                required_permission = f"{resource_type}:{action}"
                if required_permission in permissions:
                    return EnforcementDecision.ALLOW
        
        return EnforcementDecision.DENY
    
    def _check_resource_policy(self, resource_type: str, action: str, environment: Dict) -> EnforcementDecision:
        """Check resource-specific policies"""
        resource_policies = self.policy_registry.get_policy(f"resources.{resource_type}", {})
        
        if not resource_policies:
            return EnforcementDecision.ALLOW
        
        # Check if action is restricted
        restricted_actions = resource_policies.get("restricted_actions", [])
        if action in restricted_actions:
            return EnforcementDecision.DENY
        
        # Check environment restrictions
        env_restrictions = resource_policies.get("environment_restrictions", {})
        stage = environment.get("stage", "development")
        
        if stage in env_restrictions:
            restricted = env_restrictions[stage]
            if action in restricted:
                return EnforcementDecision.DENY
        
        return EnforcementDecision.ALLOW
    
    def _check_environment_restrictions(self, environment: Dict, action: str) -> EnforcementDecision:
        """Check environment-based restrictions"""
        stage = environment.get("stage", "development")
        
        # Production restrictions
        if stage == "production":
            # Some actions may be restricted in production
            restricted_in_prod = self.policy_registry.get_policy(
                "environment.production.restricted_actions", 
                []
            )
            if action in restricted_in_prod:
                return EnforcementDecision.DENY
        
        return EnforcementDecision.ALLOW
    
    def _is_high_risk_action(self, action: str, resource_type: str) -> bool:
        """Determine if action is high-risk"""
        high_risk_actions = self.policy_registry.get_policy("security.high_risk_actions", [])
        
        action_key = f"{resource_type}:{action}"
        return action in high_risk_actions or action_key in high_risk_actions
    
    def _requires_audit(self, action: str, resource_type: str) -> bool:
        """Determine if action requires audit logging"""
        audit_required = self.policy_registry.get_policy("audit.required_actions", [])
        
        action_key = f"{resource_type}:{action}"
        return action in audit_required or action_key in audit_required
    
    def get_last_reasons(self) -> List[str]:
        """Get reasons for last evaluation decision"""
        return self.last_reasons.copy()
    
    def register_evaluation_hook(self, hook: Callable[[Dict, EnforcementDecision], None]):
        """Register a hook to be called after policy evaluation"""
        self.evaluation_hooks.append(hook)
    
    def evaluate_bulk(self, contexts: List[Dict[str, Any]]) -> List[EnforcementDecision]:
        """Evaluate multiple contexts in batch"""
        return [self.evaluate(ctx) for ctx in contexts]
    
    def check_permission(self, actor_roles: List[str], permission: str) -> bool:
        """Simple permission check"""
        rbac_config = self.policy_registry.get_policy("rbac.roles", [])
        
        for role_config in rbac_config:
            role_name = role_config.get("name")
            if role_name in actor_roles:
                permissions = role_config.get("permissions", [])
                if permission in permissions or "*" in permissions:
                    return True
        
        return False

__all__ = ['PolicyEngine', 'EnforcementDecision', 'PolicyEvaluationContext']
