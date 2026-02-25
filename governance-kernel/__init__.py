"""
Universal AI-Agent Governance Framework
Version: 5.3.1
Core Package Initialization

This package provides enterprise-grade governance for AI-agent systems,
ensuring compliance with PDPA, ISO 27001, and internal security policies.

Key features:
- Multi-agent orchestration with strict isolation boundaries
- Policy enforcement at runtime
- Human-in-the-loop decision points
- Comprehensive audit trail with immutable logs
- Enterprise escalation matrix
"""
from .core import AuditLogger, PolicyEngine, AgentIsolationService, EscalationService
from .api import HumanReviewAPI
from .orchestration import AgentOrchestrator
from .validation import ValidationPipeline

__all__ = [
    'AuditLogger',
    'PolicyEngine',
    'AgentIsolationService',
    'EscalationService',
    'HumanReviewAPI',
    'AgentOrchestrator',
    'ValidationPipeline'
]

# Package metadata
__version__ = "5.3.1"
__author__ = "Surasak Srisa-ard"
__license__ = "Enterprise License"
__enterprise__ = True
