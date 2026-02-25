"""
Agent Isolation Service
Version: 5.3.1
Author: Surasak Srisa-ard

Strict isolation boundaries for multi-agent systems:
- Resource scoping
- Capability management
- Action validation
- Cross-boundary request handling
"""
import logging
from typing import Dict, Any, List, Optional, Set
from enum import Enum
from dataclasses import dataclass

from .policy_registry import PolicyRegistry
from .audit_logger import AuditLogger

logger = logging.getLogger("agent_isolation")

class ResourceScope(Enum):
    """Resource scope levels"""
    AGENT_LOCAL = "agent_local"      # Only accessible by the agent itself
    PROJECT = "project"              # Accessible within same project
    TEAM = "team"                    # Accessible within same team
    ORGANIZATION = "organization"    # Accessible across organization
    GLOBAL = "global"                # Global resources

class Capability(Enum):
    """Agent capabilities"""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    DELEGATE = "delegate"
    PRODUCE_EVENT = "produce_event"
    CONSUME_EVENT = "consume_event"

@dataclass
class AgentBoundary:
    """Defines an agent's isolation boundary"""
    agent_id: str
    agent_type: str
    project_id: str
    team_id: str
    organization_id: str
    allowed_scopes: Set[ResourceScope]
    capabilities: Set[Capability]
    resource_whitelist: Set[str]  # Specific resources allowed
    resource_blacklist: Set[str]  # Specific resources denied

class AgentIsolationService:
    """
    Enforces strict isolation boundaries between agents.
    Prevents unauthorized cross-agent access and resource contamination.
    """
    
    def __init__(self, policy_registry: PolicyRegistry, audit_logger: AuditLogger):
        self.policy_registry = policy_registry
        self.audit_logger = audit_logger
        self.agent_boundaries: Dict[str, AgentBoundary] = {}
        self._load_boundaries()
    
    def _load_boundaries(self):
        """Load agent boundaries from policy registry"""
        boundaries_config = self.policy_registry.get_policy("agent_boundaries", {})
        
        for agent_id, config in boundaries_config.items():
            boundary = AgentBoundary(
                agent_id=agent_id,
                agent_type=config.get("agent_type", "UNKNOWN"),
                project_id=config.get("project_id", "default"),
                team_id=config.get("team_id", "default"),
                organization_id=config.get("organization_id", "default"),
                allowed_scopes={ResourceScope(s) for s in config.get("allowed_scopes", ["agent_local"])},
                capabilities={Capability(c) for c in config.get("capabilities", ["read"])},
                resource_whitelist=set(config.get("resource_whitelist", [])),
                resource_blacklist=set(config.get("resource_blacklist", []))
            )
            self.agent_boundaries[agent_id] = boundary
    
    def register_agent(self, boundary: AgentBoundary):
        """Register a new agent with its isolation boundary"""
        self.agent_boundaries[boundary.agent_id] = boundary
        logger.info(f"Registered agent {boundary.agent_id} with boundary")
    
    def enforce_boundary(self,
                        agent_id: str,
                        action: str,
                        resource_type: str,
                        resource_id: str,
                        target_agent_id: Optional[str] = None) -> bool:
        """
        Enforce isolation boundary for an agent action
        
        Args:
            agent_id: ID of the acting agent
            action: Action being performed
            resource_type: Type of resource
            resource_id: Resource identifier
            target_agent_id: Target agent (if cross-agent action)
        
        Returns:
            bool: True if action is allowed, False otherwise
        """
        # Get agent boundary
        boundary = self.agent_boundaries.get(agent_id)
        if not boundary:
            logger.warning(f"No boundary found for agent {agent_id} - denying access")
            return False
        
        # Check if action is in capabilities
        action_cap = self._action_to_capability(action)
        if action_cap not in boundary.capabilities:
            self._log_violation(agent_id, action, resource_id, "capability_not_allowed")
            return False
        
        # Check resource blacklist
        if resource_id in boundary.resource_blacklist:
            self._log_violation(agent_id, action, resource_id, "resource_blacklisted")
            return False
        
        # Check resource whitelist (if not empty, must be in whitelist)
        if boundary.resource_whitelist and resource_id not in boundary.resource_whitelist:
            self._log_violation(agent_id, action, resource_id, "resource_not_whitelisted")
            return False
        
        # Determine required scope
        required_scope = self._determine_scope(
            boundary, resource_type, resource_id, target_agent_id
        )
        
        # Check if agent has required scope
        if required_scope not in boundary.allowed_scopes:
            self._log_violation(agent_id, action, resource_id, f"scope_{required_scope.value}_not_allowed")
            return False
        
        # All checks passed
        return True
    
    def _action_to_capability(self, action: str) -> Capability:
        """Map action string to capability"""
        action_map = {
            "read": Capability.READ,
            "write": Capability.WRITE,
            "create": Capability.WRITE,
            "update": Capability.WRITE,
            "delete": Capability.DELETE,
            "execute": Capability.EXECUTE,
            "run": Capability.EXECUTE,
            "delegate": Capability.DELEGATE,
            "produce": Capability.PRODUCE_EVENT,
            "consume": Capability.CONSUME_EVENT
        }
        return action_map.get(action.lower(), Capability.READ)
    
    def _determine_scope(self,
                        boundary: AgentBoundary,
                        resource_type: str,
                        resource_id: str,
                        target_agent_id: Optional[str]) -> ResourceScope:
        """Determine required scope for an action"""
        # Check if it's a cross-agent action
        if target_agent_id and target_agent_id != boundary.agent_id:
            target_boundary = self.agent_boundaries.get(target_agent_id)
            if target_boundary:
                # Same project
                if target_boundary.project_id == boundary.project_id:
                    return ResourceScope.PROJECT
                # Same team
                elif target_boundary.team_id == boundary.team_id:
                    return ResourceScope.TEAM
                # Same organization
                elif target_boundary.organization_id == boundary.organization_id:
                    return ResourceScope.ORGANIZATION
                # Different organization
                else:
                    return ResourceScope.GLOBAL
        
        # Check resource type patterns
        if resource_type.startswith("agent."):
            return ResourceScope.AGENT_LOCAL
        elif resource_type.startswith("project."):
            return ResourceScope.PROJECT
        elif resource_type.startswith("team."):
            return ResourceScope.TEAM
        elif resource_type.startswith("org."):
            return ResourceScope.ORGANIZATION
        
        # Default to agent local
        return ResourceScope.AGENT_LOCAL
    
    def _log_violation(self,
                      agent_id: str,
                      action: str,
                      resource_id: str,
                      reason: str):
        """Log isolation boundary violation"""
        self.audit_logger.log(
            actor_type="AI_AGENT",
            actor_id=agent_id,
            action="isolation_violation",
            action_category="SECURITY",
            resource_type="isolation_boundary",
            resource_id=resource_id,
            after_state={
                "attempted_action": action,
                "violation_reason": reason
            },
            compliance_tags=["SECURITY", "ISOLATION"]
        )
        logger.warning(f"Isolation violation by {agent_id}: {reason}")
    
    def can_communicate(self, source_agent_id: str, target_agent_id: str) -> bool:
        """Check if two agents can communicate"""
        source = self.agent_boundaries.get(source_agent_id)
        target = self.agent_boundaries.get(target_agent_id)
        
        if not source or not target:
            return False
        
        # Same project - always allowed
        if source.project_id == target.project_id:
            return True
        
        # Same team
        if source.team_id == target.team_id:
            return ResourceScope.TEAM in source.allowed_scopes
        
        # Same organization
        if source.organization_id == target.organization_id:
            return ResourceScope.ORGANIZATION in source.allowed_scopes
        
        # Different organization
        return ResourceScope.GLOBAL in source.allowed_scopes
    
    def get_agent_boundary(self, agent_id: str) -> Optional[AgentBoundary]:
        """Get boundary for an agent"""
        return self.agent_boundaries.get(agent_id)
    
    def list_agents_in_scope(self, agent_id: str) -> List[str]:
        """List all agents that an agent can interact with"""
        boundary = self.agent_boundaries.get(agent_id)
        if not boundary:
            return []
        
        allowed_agents = []
        for other_id, other_boundary in self.agent_boundaries.items():
            if other_id == agent_id:
                continue
            
            if self.can_communicate(agent_id, other_id):
                allowed_agents.append(other_id)
        
        return allowed_agents
    
    def update_agent_capabilities(self,
                                  agent_id: str,
                                  capabilities: Set[Capability]):
        """Update capabilities for an agent"""
        if agent_id not in self.agent_boundaries:
            raise ValueError(f"Agent {agent_id} not found")
        
        boundary = self.agent_boundaries[agent_id]
        boundary.capabilities = capabilities
        
        self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="isolation_service",
            action="update_agent_capabilities",
            action_category="UPDATE",
            resource_type="agent_boundary",
            resource_id=agent_id,
            after_state={"capabilities": [c.value for c in capabilities]},
            compliance_tags=["SECURITY"]
        )

__all__ = [
    'AgentIsolationService',
    'AgentBoundary',
    'ResourceScope',
    'Capability'
]
