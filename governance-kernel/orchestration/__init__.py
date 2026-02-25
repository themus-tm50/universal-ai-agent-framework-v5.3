"""
Orchestration Layer Module

Provides multi-agent orchestration capabilities with enterprise features:
- Message routing with policy enforcement
- Task delegation with isolation boundaries
- Conflict resolution mechanisms
- Escalation handling for time-sensitive tasks

Designed to ensure secure and compliant operation of multiple AI agents
within a single enterprise environment.
"""
from .agent_orchestrator import (
    AgentOrchestrator,
    AgentCapability,
    TaskMessage,
    MessageType,
    DelegationChain
)

__all__ = [
    'AgentOrchestrator',
    'AgentCapability',
    'TaskMessage',
    'MessageType',
    'DelegationChain'
]
