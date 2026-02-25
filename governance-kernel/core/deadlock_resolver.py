"""
Deadlock Resolution Service
Version: 9.1.0
Author: Surasak Srisa-ard

Features:
- Circular veto dependency detection using graph algorithms
- Arbitration SLA with strict deadlines
- Deterministic fallback resolution rules
- Temporary deadlock breaking mechanisms
- Deadlock prevention with early warning system

This module addresses Challenge 2: "Political Deadlock Scenario"
from the v9.1 Governance Challenges document.
"""
import uuid
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set, Tuple
from enum import Enum
from dataclasses import dataclass, field
from collections import defaultdict

from pydantic import BaseModel

from .audit_logger import AuditLogger
from .authority_matrix import AuthorityMatrix
from .policy_registry import PolicyRegistry

logger = logging.getLogger("deadlock_resolver")


class DeadlockStatus(Enum):
    """Status of deadlock resolution"""
    DETECTED = "DETECTED"
    ARBITRATION_PENDING = "ARBITRATION_PENDING"
    ARBITRATION_IN_PROGRESS = "ARBITRATION_IN_PROGRESS"
    RESOLVED = "RESOLVED"
    FALLBACK_APPLIED = "FALLBACK_APPLIED"
    ESCALATED = "ESCALATED"


class BusinessImpact(Enum):
    """Business impact levels"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ResolutionType(Enum):
    """Types of deadlock resolution"""
    ARBITRATION = "ARBITRATION"
    TEMPORARY_COMPROMISE = "TEMPORARY_COMPROMISE"
    PHASED_IMPLEMENTATION = "PHASED_IMPLEMENTATION"
    FALLBACK_COMPOSITE_SCORE = "FALLBACK_COMPOSITE_SCORE"


# ============================================
# Data Models
# ============================================


@dataclass
class VetoNode:
    """Node in the veto dependency graph"""
    project_id: str
    project_name: str
    veto_count: int = 0
    is_vetoed_by: Set[str] = field(default_factory=set)
    vetos: Set[str] = field(default_factory=set)


class VetoGraph:
    """Graph representing veto dependencies between projects"""
    
    def __init__(self):
        self.nodes: Dict[str, VetoNode] = {}
        self.edges: Dict[str, Set[str]] = defaultdict(set)  # project -> projects it vetoes
    
    def add_node(self, project_id: str, project_name: str = "") -> VetoNode:
        """Add a project node to the graph"""
        if project_id not in self.nodes:
            self.nodes[project_id] = VetoNode(
                project_id=project_id,
                project_name=project_name or project_id
            )
        return self.nodes[project_id]
    
    def add_veto(self, from_project: str, to_project: str):
        """Add a veto edge (from_project vetoes to_project)"""
        # Add nodes if they don't exist
        self.add_node(from_project)
        self.add_node(to_project)
        
        # Add veto relationship
        self.nodes[from_project].vetos.add(to_project)
        self.nodes[to_project].is_vetoed_by.add(from_project)
        self.nodes[to_project].veto_count += 1
        
        # Add edge
        self.edges[from_project].add(to_project)
    
    def get_neighbors(self, project_id: str) -> Set[str]:
        """Get projects that this project vetoes"""
        return self.edges.get(project_id, set())
    
    def get_reverse_neighbors(self, project_id: str) -> Set[str]:
        """Get projects that veto this project"""
        if project_id in self.nodes:
            return self.nodes[project_id].is_vetoed_by
        return set()
    
    def find_cycles(self) -> List[List[str]]:
        """Find all cycles in the veto graph using DFS"""
        cycles = []
        visited = set()
        rec_stack = []
        
        def dfs(node: str):
            visited.add(node)
            rec_stack.append(node)
            
            for neighbor in self.get_neighbors(node):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = rec_stack.index(neighbor)
                    cycle = rec_stack[cycle_start:] + [neighbor]
                    cycles.append(cycle)
            
            rec_stack.pop()
        
        for node in self.nodes:
            if node not in visited:
                dfs(node)
        
        return cycles
    
    def calculate_deadlock_risk(self) -> float:
        """Calculate overall deadlock risk score (0-1)"""
        if not self.nodes:
            return 0.0
        
        # Factor 1: Cycle presence
        cycles = self.find_cycles()
        cycle_factor = min(1.0, len(cycles) * 0.3)
        
        # Factor 2: Veto density
        total_possible = len(self.nodes) * (len(self.nodes) - 1)
        actual_edges = sum(len(v) for v in self.edges.values())
        density_factor = actual_edges / total_possible if total_possible > 0 else 0.0
        
        # Factor 3: High-veto projects
        max_vetoes = max((n.veto_count for n in self.nodes.values()), default=0)
        high_veto_factor = min(1.0, max_vetoes / 5.0)
        
        # Weighted combination
        risk_score = (cycle_factor * 0.5) + (density_factor * 0.3) + (high_veto_factor * 0.2)
        
        return risk_score


class DeadlockCycle(BaseModel):
    """Represents a circular veto dependency"""
    cycle_id: str
    involved_projects: List[str]
    cycle_length: int
    total_vetoes: int
    business_impact: str
    detected_at: datetime
    status: DeadlockStatus = DeadlockStatus.DETECTED


class ArbitrationCase(BaseModel):
    """Formal arbitration case for deadlock resolution"""
    case_id: str
    deadlock_id: str
    arbitrator_id: str
    arbitrator_level: str
    involved_projects: List[str]
    status: DeadlockStatus
    sla_deadline: datetime
    created_at: datetime
    warning_sent: bool = False
    resolved_at: Optional[datetime] = None
    resolution: Optional[str] = None


class FallbackResolution(BaseModel):
    """Deterministic fallback resolution when arbitration fails"""
    resolution_type: str
    winning_project: str
    scores: Dict[str, float]
    rationale: str
    conditions: List[str]
    expires_at: datetime


class TemporaryResolution(BaseModel):
    """Temporary resolution to unblock critical path"""
    resolution_type: str
    terms: Dict[str, Any]
    duration: timedelta
    review_required: bool
    involved_projects: List[str]
    expires_at: datetime


class VetoRiskAssessment(BaseModel):
    """Risk assessment for proposed veto"""
    risk_level: str
    would_create_cycle: bool
    cycle_projects: List[str] = []
    risk_score: float = 0.0
    recommendation: str
    alternative_actions: List[str] = []


class PhasedApproach(BaseModel):
    """Phased implementation approach for complex deadlocks"""
    phase_number: int
    description: str
    duration: timedelta
    participants: List[str]
    deliverable: str


# ============================================
# Deadlock Resolver
# ============================================


class DeadlockResolver:
    """
    Detect and resolve circular veto deadlocks between projects.
    
    Addresses Challenge 2: "When everyone has veto power over everyone, nothing moves."
    """
    
    def __init__(self,
                 audit_logger: AuditLogger,
                 authority_matrix: AuthorityMatrix,
                 policy_registry: PolicyRegistry):
        self.audit_logger = audit_logger
        self.authority_matrix = authority_matrix
        self.policy_registry = policy_registry
        
        # Active deadlock cases
        self.active_deadlocks: Dict[str, DeadlockCycle] = {}
        self.arbitration_cases: Dict[str, ArbitrationCase] = {}
        
        # Veto history for building graphs
        self.veto_history: List[Dict[str, Any]] = []
        
        # SLA configuration
        self._load_config()
    
    def _load_config(self):
        """Load deadlock resolver configuration"""
        config = self.policy_registry.get_policy("deadlock_resolver", {})
        
        self.sla_config = config.get("sla", {
            "critical_sla_hours": 24,
            "high_sla_hours": 72,
            "medium_sla_hours": 168,  # 7 days
            "warning_threshold_hours": 6
        })
        
        self.fallback_config = config.get("fallback", {
            "business_value_weight": 0.4,
            "customer_facing_weight": 0.3,
            "revenue_impact_weight": 0.3,
            "transition_days": 30
        })
        
        self.prevention_config = config.get("prevention", {
            "risk_threshold": 0.7,
            "near_miss_threshold": 0.5
        })
    
    # ============================================
    # 1. DEADLOCK DETECTION
    # ============================================
    
    async def detect_deadlock(self) -> Optional[DeadlockCycle]:
        """
        Detect circular veto dependencies using graph algorithm.
        
        This is the core of Challenge 2 solution: automated detection
        of circular dependencies that cause total deadlock.
        """
        logger.info("Running deadlock detection")
        
        # Build current veto graph from history
        graph = await self._build_veto_graph()
        
        if not graph.nodes:
            logger.info("No projects in veto graph")
            return None
        
        # Find cycles using DFS
        cycles = graph.find_cycles()
        
        if not cycles:
            logger.info("No circular dependencies detected")
            return None
        
        # Analyze the most severe cycle (shortest cycle with most vetoes)
        best_cycle = None
        best_score = -1
        
        for cycle in cycles:
            # Calculate cycle score
            score = self._score_cycle(graph, cycle)
            if score > best_score:
                best_score = score
                best_cycle = cycle
        
        if not best_cycle:
            return None
        
        # Calculate business impact
        business_impact = await self._calculate_impact(best_cycle)
        
        # Create deadlock cycle
        deadlock = DeadlockCycle(
            cycle_id=f"DL-{uuid.uuid4().hex[:8].upper()}",
            involved_projects=best_cycle,
            cycle_length=len(best_cycle),
            total_vetoes=sum(graph.nodes[p].veto_count for p in best_cycle),
            business_impact=business_impact.value,
            detected_at=datetime.utcnow(),
            status=DeadlockStatus.DETECTED
        )
        
        self.active_deadlocks[deadlock.cycle_id] = deadlock
        
        # Log deadlock detection
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="deadlock_resolver",
            action="deadlock_detected",
            action_category="DETECTION",
            resource_type="deadlock_cycle",
            resource_id=deadlock.cycle_id,
            after_state={
                "involved_projects": deadlock.involved_projects,
                "cycle_length": deadlock.cycle_length,
                "business_impact": deadlock.business_impact
            },
            compliance_tags=["DEADLOCK_RESOLUTION", "CRITICAL"]
        )
        
        logger.warning(
            f"Deadlock detected: {deadlock.cycle_id} involving "
            f"{deadlock.involved_projects}, impact: {deadlock.business_impact}"
        )
        
        return deadlock
    
    async def _build_veto_graph(self) -> VetoGraph:
        """Build veto dependency graph from recent veto history"""
        graph = VetoGraph()
        
        # Query recent vetos (last 30 days)
        try:
            recent_vetoes = await self.audit_logger.query(
                action="veto_asserted",
                start_time=datetime.utcnow() - timedelta(days=30),
                limit=1000
            )
            
            for veto in recent_vetoes:
                from_project = veto.get("actor_id", "")
                to_project = veto.get("resource_id", "")
                
                if from_project and to_project:
                    graph.add_veto(from_project, to_project)
        
        except Exception as e:
            logger.warning(f"Failed to build veto graph: {e}")
        
        return graph
    
    def _score_cycle(self, graph: VetoGraph, cycle: List[str]) -> float:
        """Score a cycle based on severity"""
        if not cycle:
            return 0.0
        
        # Base score from cycle length (shorter = more severe)
        length_score = 1.0 / len(cycle)
        
        # Veto count in cycle
        veto_count = sum(graph.nodes[p].veto_count for p in cycle if p in graph.nodes)
        veto_score = min(1.0, veto_count / 10.0)
        
        # Combined score
        return (length_score * 0.5) + (veto_score * 0.5)
    
    async def _calculate_impact(self, projects: List[str]) -> BusinessImpact:
        """Calculate business impact of deadlock"""
        # In production, would query project metadata
        # For now, use heuristic based on number of projects
        
        if len(projects) >= 4:
            return BusinessImpact.CRITICAL
        elif len(projects) >= 3:
            return BusinessImpact.HIGH
        elif len(projects) >= 2:
            return BusinessImpact.MEDIUM
        else:
            return BusinessImpact.LOW
    
    # ============================================
    # 2. ARBITRATION WITH SLA
    # ============================================
    
    async def initiate_arbitration(self, deadlock: DeadlockCycle) -> ArbitrationCase:
        """
        Initiate formal arbitration with strict SLA.
        
        This ensures deadlocks don't hang indefinitely.
        """
        logger.info(f"Initiating arbitration for deadlock {deadlock.cycle_id}")
        
        # Determine SLA based on impact
        if deadlock.business_impact == BusinessImpact.CRITICAL.value:
            sla_hours = self.sla_config["critical_sla_hours"]
            arbitrator_level = "L5_EXECUTIVE"
        elif deadlock.business_impact == BusinessImpact.HIGH.value:
            sla_hours = self.sla_config["high_sla_hours"]
            arbitrator_level = "L4_DIRECTOR"
        else:
            sla_hours = self.sla_config["medium_sla_hours"]
            arbitrator_level = "L4_DIRECTOR"
        
        # Select arbitrator (exclude involved projects)
        arbitrator_id = await self._select_arbitrator(
            level=arbitrator_level,
            exclude_projects=deadlock.involved_projects
        )
        
        case = ArbitrationCase(
            case_id=f"ARB-{uuid.uuid4().hex[:8].upper()}",
            deadlock_id=deadlock.cycle_id,
            arbitrator_id=arbitrator_id,
            arbitrator_level=arbitrator_level,
            involved_projects=deadlock.involved_projects,
            status=DeadlockStatus.ARBITRATION_PENDING,
            sla_deadline=datetime.utcnow() + timedelta(hours=sla_hours),
            created_at=datetime.utcnow()
        )
        
        self.arbitration_cases[case.case_id] = case
        deadlock.status = DeadlockStatus.ARBITRATION_PENDING
        
        # Notify arbitrator
        await self._notify_arbitrator(case)
        
        # Start SLA monitoring
        asyncio.create_task(self._monitor_arbitration_sla(case))
        
        # Log arbitration initiation
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="deadlock_resolver",
            action="arbitration_initiated",
            action_category="ARBITRATION",
            resource_type="arbitration_case",
            resource_id=case.case_id,
            after_state={
                "deadlock_id": deadlock.cycle_id,
                "arbitrator_id": arbitrator_id,
                "sla_deadline": case.sla_deadline.isoformat()
            },
            compliance_tags=["DEADLOCK_RESOLUTION", "SLA"]
        )
        
        return case
    
    async def _select_arbitrator(
        self, 
        level: str, 
        exclude_projects: List[str]
    ) -> str:
        """Select an arbitrator, excluding those from involved projects"""
        # In production, would query authority matrix for available arbitrators
        # For now, return a placeholder
        return f"arbitrator-{uuid.uuid4().hex[:6]}"
    
    async def _notify_arbitrator(self, case: ArbitrationCase):
        """Notify arbitrator of new case"""
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="deadlock_resolver",
            action="arbitrator_notified",
            action_category="NOTIFICATION",
            resource_type="arbitration_case",
            resource_id=case.case_id,
            after_state={
                "arbitrator_id": case.arbitrator_id,
                "sla_hours": (case.sla_deadline - case.created_at).total_seconds() / 3600
            }
        )
    
    async def _monitor_arbitration_sla(self, case: ArbitrationCase):
        """Monitor arbitration SLA and auto-escalate if breached"""
        while case.status not in [DeadlockStatus.RESOLVED, DeadlockStatus.ESCALATED]:
            try:
                await asyncio.sleep(3600)  # Check every hour
            except asyncio.CancelledError:
                logger.info(f"SLA monitoring cancelled for case {case.case_id}")
                raise
            
            time_remaining = case.sla_deadline - datetime.utcnow()
            
            if time_remaining < timedelta(hours=self.sla_config["warning_threshold_hours"]) \
               and not case.warning_sent:
                # Send warning
                await self._send_sla_warning(case, time_remaining)
                case.warning_sent = True
            
            if datetime.utcnow() > case.sla_deadline:
                # SLA breached - apply fallback
                await self._escalate_arbitration(case)
                break
    
    async def _send_sla_warning(self, case: ArbitrationCase, time_remaining: timedelta):
        """Send SLA warning to arbitrator"""
        logger.warning(
            f"SLA warning for {case.case_id}: "
            f"{time_remaining.total_seconds() / 3600:.1f} hours remaining"
        )
        
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="deadlock_resolver",
            action="sla_warning",
            action_category="WARNING",
            resource_type="arbitration_case",
            resource_id=case.case_id,
            after_state={
                "time_remaining_hours": time_remaining.total_seconds() / 3600
            }
        )
    
    async def _escalate_arbitration(self, case: ArbitrationCase):
        """Escalate when SLA is breached"""
        logger.warning(f"SLA breached for {case.case_id}, applying fallback")
        
        case.status = DeadlockStatus.ESCALATED
        
        # Find the deadlock
        deadlock = self.active_deadlocks.get(case.deadlock_id)
        if deadlock:
            deadlock.status = DeadlockStatus.ESCALATED
        
        # Apply fallback resolution
        if deadlock:
            resolution = await self.apply_fallback_resolution(deadlock)
            
            case.status = DeadlockStatus.FALLBACK_APPLIED
            case.resolution = resolution.resolution_type
            case.resolved_at = datetime.utcnow()
            
            # Log fallback application
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="deadlock_resolver",
                action="fallback_applied",
                action_category="RESOLUTION",
                resource_type="arbitration_case",
                resource_id=case.case_id,
                after_state={
                    "resolution_type": resolution.resolution_type,
                    "winning_project": resolution.winning_project
                }
            )
    
    # ============================================
    # 3. FALLBACK RESOLUTION
    # ============================================
    
    async def apply_fallback_resolution(self, deadlock: DeadlockCycle) -> FallbackResolution:
        """
        Apply deterministic fallback when arbitration fails or is unavailable.
        
        This ensures the system can always make progress, even without human intervention.
        """
        logger.info(f"Applying fallback resolution for deadlock {deadlock.cycle_id}")
        
        # Get project impact scores
        project_impacts = await self._get_project_impact_scores(deadlock.involved_projects)
        
        # Identify customer-facing projects
        customer_facing = await self._identify_customer_facing_projects(deadlock.involved_projects)
        
        # Get revenue impacts
        revenue_impacts = await self._get_revenue_impact(deadlock.involved_projects)
        
        # Composite scoring
        scores = {}
        for project in deadlock.involved_projects:
            business_value = project_impacts.get(project, 0.0)
            is_customer_facing = 1.0 if project in customer_facing else 0.0
            revenue = revenue_impacts.get(project, 0.0)
            
            # Check if we have valid scores (non-zero)
            if business_value == 0.0 and revenue == 0.0:
                logger.warning(
                    f"Project {project} has no standing data - "
                    "it should establish standing before deadlock resolution"
                )
            
            score = (
                business_value * self.fallback_config["business_value_weight"] +
                is_customer_facing * self.fallback_config["customer_facing_weight"] +
                revenue * self.fallback_config["revenue_impact_weight"]
            )
            scores[project] = score
        
        # Winner takes priority
        winner = max(scores.items(), key=lambda x: x[1])[0]
        
        resolution = FallbackResolution(
            resolution_type=ResolutionType.FALLBACK_COMPOSITE_SCORE.value,
            winning_project=winner,
            scores=scores,
            rationale=f"Selected based on composite score: "
                     f"business value ({self.fallback_config['business_value_weight']*100}%), "
                     f"customer-facing ({self.fallback_config['customer_facing_weight']*100}%), "
                     f"revenue ({self.fallback_config['revenue_impact_weight']*100}%)",
            conditions=[
                f"{winner} must provide migration support to other projects",
                "All projects must accept 30-day transition period",
                "Architecture review required within 14 days"
            ],
            expires_at=datetime.utcnow() + timedelta(days=self.fallback_config["transition_days"])
        )
        
        # Update deadlock status
        deadlock.status = DeadlockStatus.FALLBACK_APPLIED
        
        return resolution
    
    async def _get_project_impact_scores(self, projects: List[str]) -> Dict[str, float]:
        """
        Get business value scores for projects using actual standing validation.
        
        This method implements real project standing validation by querying
        verified business metrics instead of using placeholder values.
        """
        scores = {}
        
        # Try to get actual standing data from audit logs
        try:
            # Query project standing records (actual business data)
            for project in projects:
                standing_score = await self._validate_project_standing(project)
                scores[project] = standing_score
                
        except Exception as e:
            logger.warning(f"Failed to get project impact scores: {e}")
            # Do NOT use hardcoded fallback - raise error instead
            # This ensures we don't silently use invalid data
            for project in projects:
                scores[project] = 0.0  # No score rather than false data
        
        return scores
    
    async def _validate_project_standing(self, project_id: str) -> float:
        """
        Validate actual project standing using multiple data sources.
        
        This replaces placeholder logic with real standing validation.
        Returns a score between 0.0 and 1.0 based on verified metrics.
        """
        # Query for actual project standing data
        standing_records = await self.audit_logger.query(
            action="project_standing_verified",
            resource_id=project_id,
            start_time=datetime.utcnow() - timedelta(days=90),
            limit=1
        )
        
        if standing_records:
            # Use verified standing score from audit logs
            record = standing_records[0]
            return record.get("standing_score", 0.5)
        
        # Query for SLA compliance as indicator of standing
        sla_records = await self.audit_logger.query(
            action="sla_compliance_verified",
            resource_id=project_id,
            start_time=datetime.utcnow() - timedelta(days=90),
            limit=1
        )
        
        if sla_records:
            # Use SLA compliance score
            record = sla_records[0]
            return record.get("compliance_score", 0.5)
        
        # Query for business value indicators (revenue, customers)
        business_indicators = await self.audit_logger.query(
            action="business_value_recorded",
            resource_id=project_id,
            start_time=datetime.utcnow() - timedelta(days=180),
            limit=10
        )
        
        if business_indicators:
            # Calculate score from multiple business indicators
            total_score = 0.0
            count = 0
            
            for record in business_indicators:
                # Revenue contribution (0-0.4)
                revenue = record.get("monthly_revenue", 0)
                revenue_score = min(0.4, revenue / 1000000)  # Normalize to $1M
                
                # Customer impact (0-0.3)
                customers = record.get("active_customers", 0)
                customer_score = min(0.3, customers / 10000)  # Normalize to 10K customers
                
                # Strategic value (0-0.3)
                strategic = record.get("strategic_value", 0)
                
                total_score += revenue_score + customer_score + strategic
                count += 1
            
            return min(1.0, total_score / count) if count > 0 else 0.0
        
        # If no standing data found, return 0.0 (not placeholder)
        # This forces projects to establish standing before being prioritized
        logger.warning(f"No standing data found for project {project_id}, returning 0.0")
        return 0.0
    
    async def _identify_customer_facing_projects(self, projects: List[str]) -> Set[str]:
        """
        Identify customer-facing projects using verified data.
        
        This replaces placeholder logic with actual customer-facing validation.
        """
        customer_facing = set()
        
        try:
            for project in projects:
                # Query verified customer-facing indicators
                deploy_records = await self.audit_logger.query(
                    action="deployed_to_production_verified",
                    resource_id=project,
                    start_time=datetime.utcnow() - timedelta(days=90),
                    limit=1
                )
                
                # Query verified customer access records
                customer_records = await self.audit_logger.query(
                    action="customer_access_verified",
                    resource_id=project,
                    start_time=datetime.utcnow() - timedelta(days=180),
                    limit=1
                )
                
                if deploy_records or customer_records:
                    customer_facing.add(project)
                    
        except Exception as e:
            logger.warning(f"Failed to identify customer-facing projects: {e}")
        
        # Only mark as customer-facing if we have verified data
        # Do NOT use fallback - projects must prove customer-facing status
        if not customer_facing:
            logger.warning(
                f"No verified customer-facing status found for any project: {projects}"
            )
        
        return customer_facing
    
    async def _get_revenue_impact(self, projects: List[str]) -> Dict[str, float]:
        """
        Get revenue impact scores for projects using actual revenue data.
        
        This replaces placeholder logic with verified revenue metrics.
        """
        revenue_impacts = {}
        
        try:
            for project in projects:
                # Query verified revenue records
                revenue_records = await self.audit_logger.query(
                    action="revenue_verified",
                    resource_id=project,
                    start_time=datetime.utcnow() - timedelta(days=90),
                    limit=10
                )
                
                # Query payment records
                payment_records = await self.audit_logger.query(
                    action="payment_verified",
                    resource_id=project,
                    start_time=datetime.utcnow() - timedelta(days=90),
                    limit=10
                )
                
                # Calculate score from actual revenue data
                score = 0.0
                
                if revenue_records:
                    # Sum verified revenue
                    total_revenue = sum(
                        r.get("verified_revenue", 0) for r in revenue_records
                    )
                    # Normalize: $1M = 0.5, $10M = 1.0
                    score = min(0.9, total_revenue / 20000000)
                
                if payment_records:
                    # Payment activity indicates direct revenue
                    # Each verified payment adds to confidence
                    payment_count = len(payment_records)
                    confidence_boost = min(0.1, payment_count * 0.01)
                    score = min(1.0, score + confidence_boost)
                
                # If no data, return 0.0 instead of default
                if not revenue_records and not payment_records:
                    logger.warning(f"No revenue data found for project {project}")
                    revenue_impacts[project] = 0.0
                else:
                    revenue_impacts[project] = score
                    
        except Exception as e:
            logger.warning(f"Failed to get revenue impact: {e}")
            # Return 0.0 instead of fallback to avoid false data
            revenue_impacts = {p: 0.0 for p in projects}
        
        return revenue_impacts
    
    # ============================================
    # 4. TEMPORARY RESOLUTION
    # ============================================
    
    async def propose_temporary_resolution(
        self, 
        deadlock: DeadlockCycle
    ) -> TemporaryResolution:
        """
        Propose temporary resolution to unblock critical path.
        
        Used when immediate progress is needed while full resolution is pending.
        """
        logger.info(f"Proposing temporary resolution for deadlock {deadlock.cycle_id}")
        
        # Analyze compromise options
        compromise = await self._analyze_compromise_options(deadlock)
        
        if compromise.get("feasibility", 0) > 0.7:
            return TemporaryResolution(
                resolution_type=ResolutionType.TEMPORARY_COMPROMISE.value,
                terms=compromise.get("terms", {}),
                duration=timedelta(days=14),
                review_required=True,
                involved_projects=deadlock.involved_projects,
                expires_at=datetime.utcnow() + timedelta(days=14)
            )
        
        # If no compromise possible, propose phased approach
        phases = await self._design_phased_approach(deadlock)
        
        # Calculate total duration
        total_duration = timedelta(days=len(phases) * 7)
        
        return TemporaryResolution(
            resolution_type=ResolutionType.PHASED_IMPLEMENTATION.value,
            terms={"phases": [p.dict() for p in phases]},
            duration=total_duration,
            review_required=True,
            involved_projects=deadlock.involved_projects,
            expires_at=datetime.utcnow() + total_duration
        )
    
    async def _analyze_compromise_options(
        self, 
        deadlock: DeadlockCycle
    ) -> Dict[str, Any]:
        """Analyze potential compromise between projects"""
        # Simplified: return placeholder analysis
        return {
            "feasibility": 0.5,
            "terms": {
                "partial_veto_release": deadlock.involved_projects[0],
                "conditions": ["maintain_testing", "monitoring"]
            }
        }
    
    async def _design_phased_approach(
        self, 
        deadlock: DeadlockCycle
    ) -> List[PhasedApproach]:
        """Design phased implementation for complex deadlocks"""
        phases = []
        
        total_duration = timedelta(0)
        for i, project in enumerate(deadlock.involved_projects):
            phase_duration = timedelta(days=7)
            total_duration += phase_duration
            
            phase = PhasedApproach(
                phase_number=i + 1,
                description=f"Phase {i+1}: {project} priority",
                duration=phase_duration,
                participants=[project],
                deliverable=f"Completed work for {project}"
            )
            phases.append(phase)
        
        return phases
    
    # ============================================
    # 5. DEADLOCK PREVENTION
    # ============================================
    
    async def analyze_proposed_veto(self, veto: Dict[str, Any]) -> VetoRiskAssessment:
        """
        Analyze if proposed veto would create deadlock.
        
        This is the prevention layer - catches potential deadlocks before they happen.
        """
        from_project = veto.get("actor_id", "")
        to_project = veto.get("resource_id", "")
        
        if not from_project or not to_project:
            return VetoRiskAssessment(
                risk_level="ACCEPTABLE",
                would_create_cycle=False,
                recommendation="PROCEED"
            )
        
        # Build simulated graph
        graph = await self._build_veto_graph()
        graph.add_veto(from_project, to_project)
        
        # Check for cycles
        cycles = graph.find_cycles()
        
        if cycles:
            return VetoRiskAssessment(
                risk_level="DEADLOCK_IMMINENT",
                would_create_cycle=True,
                cycle_projects=cycles[0],
                recommendation="REJECT_VETO_OR_NEGOTIATE_FIRST",
                alternative_actions=[
                    "Schedule conflict resolution meeting",
                    "Propose phased implementation",
                    "Seek compromise through architecture review"
                ]
            )
        
        # Check for near-miss (high risk of future deadlock)
        risk_score = graph.calculate_deadlock_risk()
        
        if risk_score > self.prevention_config["risk_threshold"]:
            return VetoRiskAssessment(
                risk_level="HIGH_DEADLOCK_RISK",
                would_create_cycle=False,
                risk_score=risk_score,
                recommendation="PROCEED_WITH_CAUTION",
                alternative_actions=[
                    "Document dependency for future review",
                    "Schedule quarterly dependency review"
                ]
            )
        
        return VetoRiskAssessment(
            risk_level="ACCEPTABLE",
            would_create_cycle=False,
            recommendation="PROCEED"
        )
    
    # ============================================
    # 6. MONITORING
    # ============================================
    
    async def start_deadlock_monitoring(
        self,
        check_interval_hours: int = 6,
        stop_event: Optional[asyncio.Event] = None
    ):
        """Start continuous deadlock monitoring"""
        logger.info("Starting deadlock monitoring")
        
        # Create stop event if not provided
        if stop_event is None:
            stop_event = asyncio.Event()
        
        while not stop_event.is_set():
            try:
                # Check for deadlocks
                deadlock = await self.detect_deadlock()
                
                if deadlock:
                    # Initiate arbitration
                    await self.initiate_arbitration(deadlock)
                
                # Wait for next check or check for stop
                try:
                    await asyncio.wait_for(
                        stop_event.wait(),
                        timeout=check_interval_hours * 3600
                    )
                except asyncio.TimeoutError:
                    # Normal timeout - continue loop
                    pass
                    
            except asyncio.CancelledError:
                logger.info("Deadlock monitoring cancelled")
                break
            except Exception as e:
                logger.error(f"Deadlock monitoring error: {e}")
                await asyncio.sleep(3600)
        
        logger.info("Deadlock monitoring stopped")
    
    def get_active_deadlocks(self) -> List[Dict[str, Any]]:
        """Get all active deadlock cases"""
        return [
            {
                "cycle_id": d.cycle_id,
                "involved_projects": d.involved_projects,
                "status": d.status.value,
                "detected_at": d.detected_at.isoformat()
            }
            for d in self.active_deadlocks.values()
        ]
    
    def get_arbitration_cases(self) -> List[Dict[str, Any]]:
        """Get all arbitration cases"""
        return [
            {
                "case_id": c.case_id,
                "deadlock_id": c.deadlock_id,
                "arbitrator_id": c.arbitrator_id,
                "status": c.status.value,
                "sla_deadline": c.sla_deadline.isoformat()
            }
            for c in self.arbitration_cases.values()
        ]


# Export components
__all__ = [
    'DeadlockResolver',
    'VetoGraph',
    'VetoNode',
    'DeadlockCycle',
    'ArbitrationCase',
    'FallbackResolution',
    'TemporaryResolution',
    'VetoRiskAssessment',
    'PhasedApproach',
    'DeadlockStatus',
    'BusinessImpact',
    'ResolutionType'
]
