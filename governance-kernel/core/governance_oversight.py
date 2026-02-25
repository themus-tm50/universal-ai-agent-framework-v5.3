"""
Governance Oversight Service
Version: 9.1.0
Author: Surasak Srisa-ard

Features:
- Quarterly authority audits for L4+ decisions
- Override abuse detection with ML-based pattern analysis
- Independent review mechanism with consensus voting
- Governance health metrics monitoring
- Justification quality scoring

This module addresses Challenge 1: "Who Governs the Governors?"
from the v9.1 Governance Challenges document.
"""
import uuid
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field

from pydantic import BaseModel

from .audit_logger import AuditLogger
from .decision_signer import DecisionSigner
from .policy_registry import PolicyRegistry

logger = logging.getLogger("governance_oversight")


class AuthorityLevel(Enum):
    """Authority levels in the governance hierarchy"""
    L1 = 1
    L2 = 2
    L3 = 3
    L4 = 4  # Director
    L5 = 5  # Executive/CTO
    EMERGENCY = 6


class AbuseSeverity(Enum):
    """Severity levels for detected abuse"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ReviewStatus(Enum):
    """Status of independent review cases"""
    PENDING_REVIEW = "PENDING_REVIEW"
    IN_PROGRESS = "IN_PROGRESS"
    CONSENSUS_REACHED = "CONSENSUS_REACHED"
    NO_CONSENSUS = "NO_CONSENSUS"
    ESCALATED = "ESCALATED"
    RESOLVED = "RESOLVED"


# ============================================
# Data Models
# ============================================


class AuthorityAuditFinding(BaseModel):
    """Finding from authority audit"""
    decision_id: str
    actor_id: str
    actor_role: str
    action_type: str
    signature_valid: bool
    anomaly_score: float
    justification_score: float
    risk_level: str
    details: Dict[str, Any] = {}


class AuthorityAuditReport(BaseModel):
    """Comprehensive authority audit report"""
    audit_id: str
    audit_period: str
    quarter: str
    total_decisions: int
    findings: List[AuthorityAuditFinding]
    high_risk_count: int = 0
    medium_risk_count: int = 0
    low_risk_count: int = 0
    recommendations: List[str] = []
    created_at: datetime


class AbuseAlert(BaseModel):
    """Alert for detected abuse pattern"""
    alert_id: str
    alert_type: str
    severity: AbuseSeverity
    actor_id: str
    description: str
    evidence: Dict[str, Any]
    recommended_action: str
    detected_at: datetime
    status: str = "ACTIVE"


class ActorHistory(BaseModel):
    """Historical behavior data for an actor"""
    actor_id: str
    avg_overrides_per_month: float = 0.0
    avg_vetoes_per_month: float = 0.0
    avg_emergencies_per_month: float = 0.0
    total_decisions: int = 0
    last_audit_date: Optional[datetime] = None


class ReviewCase(BaseModel):
    """Independent review case"""
    case_id: str
    original_decision_id: str
    requester_id: str
    concern_type: str
    evidence: Dict[str, Any]
    status: ReviewStatus
    assigned_reviewers: List[str] = []
    reviewer_findings: List[Dict[str, Any]] = []
    created_at: datetime
    review_deadline: datetime
    completed_at: Optional[datetime] = None
    final_recommendation: Optional[str] = None


class ReviewResult(BaseModel):
    """Result of independent review"""
    status: str
    final_recommendation: str
    confidence: float
    actions: List[str]
    case_id: str
    decided_at: datetime


@dataclass
class GovernanceHealthMetrics:
    """Real-time governance health indicators"""
    # Override Metrics
    override_velocity_30d: float = 0.0
    override_approval_rate: float = 0.0
    override_justification_quality: float = 0.0
    
    # Authority Metrics
    l4_decision_count_30d: int = 0
    l5_decision_count_30d: int = 0
    emergency_declaration_count_30d: int = 0
    
    # Anomaly Metrics
    anomaly_alert_count: int = 0
    high_risk_decision_count: int = 0
    circumvention_attempts_detected: int = 0
    
    # Review Metrics
    pending_independent_reviews: int = 0
    avg_review_resolution_time_days: float = 0.0
    review_finding_accuracy: float = 0.0
    
    # Composite Score
    overall_health_score: float = 0.0


# ============================================
# Governance Oversight Board
# ============================================


class GovernanceOversightBoard:
    """
    Independent oversight layer for governance health monitoring.
    
    Addresses Challenge 1: "Who Governs the Governors?"
    - Quarterly authority audits
    - Override abuse detection
    - Independent review mechanism
    """
    
    def __init__(self,
                 audit_logger: AuditLogger,
                 decision_signer: DecisionSigner,
                 policy_registry: PolicyRegistry):
        self.audit_logger = audit_logger
        self.decision_signer = decision_signer
        self.policy_registry = policy_registry
        
        # Board members (elected, not appointed)
        self.board_members: List[str] = []
        
        # Active review cases
        self.review_cases: Dict[str, ReviewCase] = {}
        
        # Actor history cache
        self.actor_histories: Dict[str, ActorHistory] = {}
        
        # Active abuse alerts
        self.active_alerts: Dict[str, AbuseAlert] = {}
        
        # ML analyzer (lazy loaded)
        self._ml_analyzer = None
        
        # Load configuration
        self._load_config()
    
    def _load_config(self):
        """Load governance oversight configuration"""
        config = self.policy_registry.get_policy("governance_oversight", {})
        
        self.audit_config = config.get("audit", {
            "quarterly_audit_enabled": True,
            "lookback_days": 90,
            "min_actor_decisions": 5
        })
        
        self.abuse_config = config.get("abuse_detection", {
            "velocity_threshold": 10,  # overrides per 30 days
            "velocity_multiplier": 3.0,  # 3x baseline triggers alert
            "clustering_window_hours": 24,
            "circumvention_emergency_threshold": 2
        })
        
        self.review_config = config.get("review", {
            "min_reviewers": 3,
            "consensus_threshold": 0.66,  # 2/3 agreement
            "review_deadline_days": 14
        })
    
    @property
    def ml_analyzer(self):
        """Lazy-load ML analyzer"""
        if self._ml_analyzer is None:
            self._ml_analyzer = GovernanceMLAnalyzer(
                self.audit_logger,
                self.actor_histories
            )
        return self._ml_analyzer
    
    # ============================================
    # 1. QUARTERLY AUTHORITY AUDIT
    # ============================================
    
    async def quarterly_authority_audit(self) -> AuthorityAuditReport:
        """
        Comprehensive audit of all L4+ decisions in past quarter.
        
        This is the core of Challenge 1 solution: independent oversight
        that checks those in power.
        """
        logger.info("Starting quarterly authority audit")
        
        # Determine quarter
        now = datetime.utcnow()
        quarter = (now.month - 1) // 3 + 1
        quarter_str = f"Q{quarter} {now.year}"
        
        # Calculate lookback period
        quarter_start = now - timedelta(days=self.audit_config["lookback_days"])
        
        # Collect all high-authority decisions
        l4_decisions = await self._query_high_authority_decisions(quarter_start)
        
        logger.info(f"Found {len(l4_decisions)} high-authority decisions to audit")
        
        audit_findings = []
        
        for decision in l4_decisions:
            # Verify decision signature
            signature_valid = await self._verify_decision_signature(decision)
            
            # Check for pattern anomalies using ML
            anomaly_score = await self.ml_analyzer.analyze_decision_pattern(decision)
            
            # Validate justification quality
            justification_score = self._score_justification(
                decision.get("justification", "")
            )
            
            # Calculate risk level
            risk_level = self._calculate_risk(
                anomaly_score, 
                justification_score,
                signature_valid
            )
            
            finding = AuthorityAuditFinding(
                decision_id=decision.get("decision_id", ""),
                actor_id=decision.get("actor_id", ""),
                actor_role=decision.get("actor_role", ""),
                action_type=decision.get("action", ""),
                signature_valid=signature_valid,
                anomaly_score=anomaly_score,
                justification_score=justification_score,
                risk_level=risk_level,
                details={
                    "resource_id": decision.get("resource_id", ""),
                    "timestamp": decision.get("timestamp", ""),
                    "overridden_veto": decision.get("overridden_veto", False)
                }
            )
            
            audit_findings.append(finding)
        
        # Count risk levels
        high_risk = sum(1 for f in audit_findings if f.risk_level == "HIGH")
        medium_risk = sum(1 for f in audit_findings if f.risk_level == "MEDIUM")
        low_risk = sum(1 for f in audit_findings if f.risk_level == "LOW")
        
        # Generate recommendations
        recommendations = self._generate_audit_recommendations(
            len(l4_decisions),
            high_risk,
            medium_risk,
            audit_findings
        )
        
        report = AuthorityAuditReport(
            audit_id=f"AUDIT-{now.strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}",
            audit_period=f"{quarter_start.isoformat()} to {now.isoformat()}",
            quarter=quarter_str,
            total_decisions=len(l4_decisions),
            findings=audit_findings,
            high_risk_count=high_risk,
            medium_risk_count=medium_risk,
            low_risk_count=low_risk,
            recommendations=recommendations,
            created_at=now
        )
        
        # Log audit completion
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="governance_oversight",
            action="quarterly_audit_completed",
            action_category="AUDIT",
            resource_type="authority_audit",
            resource_id=report.audit_id,
            after_state={
                "total_decisions": report.total_decisions,
                "high_risk_count": report.high_risk_count,
                "quarter": report.quarter
            },
            compliance_tags=["GOVERNANCE_OVERSIGHT", "QUARTERLY_AUDIT"]
        )
        
        logger.info(f"Quarterly audit completed: {high_risk} high-risk, {medium_risk} medium-risk findings")
        
        return report
    
    async def _query_high_authority_decisions(
        self, 
        since: datetime
    ) -> List[Dict[str, Any]]:
        """Query audit logs for high-authority decisions"""
        # In production, this would query the actual audit database
        # For now, we'll use the audit_logger's query interface
        
        high_authority_actions = [
            "override_approved",
            "veto_overridden", 
            "emergency_activated",
            "l4_decision",
            "l5_decision"
        ]
        
        decisions = []
        
        # Query audit logger for each action type
        for action in high_authority_actions:
            try:
                results = await self.audit_logger.query(
                    action=action,
                    start_time=since,
                    limit=1000
                )
                decisions.extend(results)
            except Exception as e:
                logger.warning(f"Failed to query {action}: {e}")
        
        return decisions
    
    async def _verify_decision_signature(
        self, 
        decision: Dict[str, Any]
    ) -> bool:
        """Verify cryptographic signature of a decision"""
        decision_id = decision.get("decision_id")
        signature = decision.get("signature")
        
        if not decision_id or not signature:
            return False
        
        try:
            # DecisionSigner.verify_signature expects decision_data as dict
            decision_data = {
                "timestamp": decision.get("timestamp", ""),
                "data": decision.get("after_state", {})
            }
            return self.decision_signer.verify_signature(
                decision_id=decision_id,
                decision_data=decision_data,
                signature=signature
            )
        except Exception as e:
            logger.warning(f"Signature verification failed for {decision_id}: {e}")
            return False
    
    def _score_justification(self, justification: str) -> float:
        """
        AI-powered justification quality scoring.
        
        Rewards specific details and penalizes generic language.
        """
        if not justification or len(justification) < 20:
            return 0.0
        
        score = 1.0
        
        # Penalize generic patterns
        generic_patterns = [
            "business critical",
            "urgent need",
            "executive decision",
            "time sensitive",
            "immediate action required",
            "operational necessity"
        ]
        
        justification_lower = justification.lower()
        for pattern in generic_patterns:
            if pattern in justification_lower:
                score -= 0.2
        
        # Reward specific details
        if any(char.isdigit() for char in justification):
            score += 0.1  # Has numbers (dates, metrics)
        
        if len(justification) > 100:
            score += 0.1  # Detailed explanation
        
        if any(word in justification for word in ["because", "therefore", "resulted in"]):
            score += 0.1  # Has reasoning
        
        # Check for specific data references
        if any(ref in justification_lower for ref in ["ticket-", "JIRA-", "incident-"]):
            score += 0.15  # References specific tickets
        
        return min(1.0, max(0.0, score))
    
    def _calculate_risk(
        self,
        anomaly_score: float,
        justification_score: float,
        signature_valid: bool
    ) -> str:
        """Calculate risk level based on multiple factors"""
        risk_score = 0.0
        
        # Anomaly score contributes 40%
        risk_score += anomaly_score * 0.4
        
        # Justification score contributes 40% (inverse - low score = high risk)
        risk_score += (1.0 - justification_score) * 0.4
        
        # Invalid signature contributes 20%
        if not signature_valid:
            risk_score += 0.2
        
        # Map to risk level
        if risk_score >= 0.7:
            return "HIGH"
        elif risk_score >= 0.4:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_audit_recommendations(
        self,
        total_decisions: int,
        high_risk: int,
        medium_risk: int,
        findings: List[AuthorityAuditFinding]
    ) -> List[str]:
        """Generate actionable recommendations from audit findings"""
        recommendations = []
        
        if high_risk > 0:
            recommendations.append(
                f"CRITICAL: {high_risk} high-risk decisions require immediate investigation"
            )
        
        if medium_risk > total_decisions * 0.2:
            recommendations.append(
                "Review justification quality standards for L4+ decision makers"
            )
        
        # Check for specific patterns
        actors_high_risk = set(f.actor_id for f in findings if f.risk_level == "HIGH")
        if len(actors_high_risk) > 0:
            recommendations.append(
                f"Consider additional oversight for {len(actors_high_risk)} high-risk actors"
            )
        
        # Check for signature issues
        invalid_signatures = sum(1 for f in findings if not f.signature_valid)
        if invalid_signatures > 0:
            recommendations.append(
                f"Address {invalid_signatures} decisions with invalid signatures"
            )
        
        # General recommendations
        if not recommendations:
            recommendations.append("Continue quarterly audit cadence")
            recommendations.append("Maintain current oversight standards")
        
        return recommendations
    
    # ============================================
    # 2. OVERRIDE ABUSE DETECTION
    # ============================================
    
    async def detect_override_abuse(self) -> List[AbuseAlert]:
        """
        ML-based detection of override abuse patterns.
        
        Detects:
        - Override velocity anomalies (too many overrides too fast)
        - Override clustering (multiple overrides in short window)
        - Circumvention patterns (emergency after override rejection)
        - Justification reuse (same justification for multiple overrides)
        """
        logger.info("Running override abuse detection")
        
        alerts = []
        
        # Pattern 1: Override Velocity
        velocity_alerts = await self._detect_velocity_abuse()
        alerts.extend(velocity_alerts)
        
        # Pattern 2: Override Clustering
        cluster_alerts = await self._detect_clustering_abuse()
        alerts.extend(cluster_alerts)
        
        # Pattern 3: Circumvention Patterns
        circumvention_alerts = await self._detect_circumvention()
        alerts.extend(circumvention_alerts)
        
        # Pattern 4: Justification Reuse
        reuse_alerts = await self._detect_justification_reuse()
        alerts.extend(reuse_alerts)
        
        # Update active alerts
        for alert in alerts:
            self.active_alerts[alert.alert_id] = alert
        
        # Log abuse detection run
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="governance_oversight",
            action="abuse_detection_completed",
            action_category="MONITORING",
            resource_type="abuse_detection",
            resource_id=f"RUN-{datetime.utcnow().strftime('%Y%m%d')}",
            after_state={
                "alerts_generated": len(alerts),
                "velocity_alerts": len(velocity_alerts),
                "clustering_alerts": len(cluster_alerts),
                "circumvention_alerts": len(circumvention_alerts),
                "reuse_alerts": len(reuse_alerts)
            },
            compliance_tags=["GOVERNANCE_OVERSIGHT", "ABUSE_DETECTION"]
        )
        
        logger.info(f"Abuse detection completed: {len(alerts)} alerts generated")
        
        return alerts
    
    async def _detect_velocity_abuse(self) -> List[AbuseAlert]:
        """
        Detect actors approving too many overrides in short time.
        
        Anomaly: Actor has 3x their normal override rate
        """
        alerts = []
        
        # Get override counts per actor in last 30 days
        override_counts = await self._aggregate_overrides_by_actor(
            timedelta(days=30)
        )
        
        for actor_id, count in override_counts.items():
            # Get actor's historical baseline
            baseline = await self._get_actor_baseline(actor_id)
            
            if baseline <= 0:
                continue
            
            # Check for velocity anomaly
            threshold = self.abuse_config["velocity_threshold"]
            multiplier = self.abuse_config["velocity_multiplier"]
            
            if count > threshold and count > baseline * multiplier:
                alert = AbuseAlert(
                    alert_id=f"VEL-{uuid.uuid4().hex[:8].upper()}",
                    alert_type="OVERRIDE_VELOCITY_ANOMALY",
                    severity=AbuseSeverity.HIGH,
                    actor_id=actor_id,
                    description=f"Actor approved {count} overrides in 30 days "
                              f"(baseline: {baseline:.1f}, {count/baseline:.1f}x increase)",
                    evidence={
                        "override_count": count,
                        "baseline": baseline,
                        "multiplier": count / baseline,
                        "threshold": threshold
                    },
                    recommended_action="REVIEW_ALL_RECENT_OVERRIDES",
                    detected_at=datetime.utcnow()
                )
                alerts.append(alert)
                logger.warning(f"Velocity abuse detected for actor {actor_id}: {count} overrides")
        
        return alerts
    
    async def _detect_clustering_abuse(self) -> List[AbuseAlert]:
        """
        Detect multiple overrides approved within short time window.
        
        Anomaly: More than 3 overrides within 4 hours
        """
        alerts = []
        
        # Query for recent overrides
        recent_overrides = await self._query_recent_overrides(
            timedelta(hours=self.abuse_config["clustering_window_hours"])
        )
        
        # Group by actor
        actor_overrides: Dict[str, List[datetime]] = {}
        for override in recent_overrides:
            actor_id = override.get("actor_id")
            timestamp = override.get("timestamp")
            
            if actor_id and timestamp:
                if actor_id not in actor_overrides:
                    actor_overrides[actor_id] = []
                actor_overrides[actor_id].append(timestamp)
        
        # Check for clustering
        clustering_threshold = 3
        for actor_id, timestamps in actor_overrides.items():
            if len(timestamps) >= clustering_threshold:
                # Check if clustered (within window)
                time_span = (max(timestamps) - min(timestamps)).total_seconds() / 3600
                
                if time_span <= self.abuse_config["clustering_window_hours"]:
                    alert = AbuseAlert(
                        alert_id=f"CLUSTER-{uuid.uuid4().hex[:8].upper()}",
                        alert_type="OVERRIDE_CLUSTERING",
                        severity=AbuseSeverity.MEDIUM,
                        actor_id=actor_id,
                        description=f"Actor approved {len(timestamps)} overrides "
                                  f"within {time_span:.1f} hours",
                        evidence={
                            "override_count": len(timestamps),
                            "time_window_hours": time_span,
                            "timestamps": [t.isoformat() for t in timestamps]
                        },
                        recommended_action="INVESTIGATE_CLUSTER_PATTERN",
                        detected_at=datetime.utcnow()
                    )
                    alerts.append(alert)
        
        return alerts
    
    async def _detect_circumvention(self) -> List[AbuseAlert]:
        """
        Detect attempts to circumvent governance through multiple paths.
        
        Anomaly: Emergency declared after override rejection
        """
        alerts = []
        
        # Query for emergency declarations after override rejections
        # Since raw_query is not available, we'll do a two-step query
        try:
            # First get recent override rejections
            rejections = await self.audit_logger.query(
                action="override_rejected",
                start_time=datetime.utcnow() - timedelta(days=7),
                limit=1000
            )
            rejecting_actors = set(r.get("actor_id") for r in rejections if r.get("actor_id"))
            
            # Then check for emergencies from same actors
            for actor_id in rejecting_actors:
                emergencies = await self.audit_logger.query(
                    actor_id=actor_id,
                    action="emergency_declared",
                    start_time=datetime.utcnow() - timedelta(days=30),
                    limit=100
                )
                
                if len(emergencies) > self.abuse_config["circumvention_emergency_threshold"]:
                    alert = AbuseAlert(
                        alert_id=f"CIRCUM-{uuid.uuid4().hex[:8].upper()}",
                        alert_type="GOVERNANCE_CIRCUMVENTION",
                        severity=AbuseSeverity.CRITICAL,
                        actor_id=str(actor_id),
                        description=f"Actor declared {len(emergencies)} emergencies "
                                  f"after override rejections - possible governance circumvention",
                        evidence={
                            "emergency_count": len(emergencies),
                            "pattern": "emergency_after_rejection",
                            "time_window_days": 30
                        },
                        recommended_action="INVESTIGATE_AND_POSSIBLE_SANCTION",
                        detected_at=datetime.utcnow()
                    )
                    alerts.append(alert)
                    logger.critical(f"Circumvention detected for actor {actor_id}")
        
        except Exception as e:
            logger.warning(f"Circumvention detection query failed: {e}")
        
        return alerts
    
    async def _detect_justification_reuse(self) -> List[AbuseAlert]:
        """
        Detect same justification used for multiple overrides.
        
        Anomaly: Same justification text used more than 3 times
        """
        alerts = []
        
        # Query for overrides in last 30 days
        recent_overrides = await self._query_recent_overrides(timedelta(days=30))
        
        # Group by justification
        justification_counts: Dict[str, List[str]] = {}
        
        for override in recent_overrides:
            justification = override.get("justification", "").strip().lower()
            actor_id = override.get("actor_id", "")
            
            if justification and len(justification) > 20:
                if justification not in justification_counts:
                    justification_counts[justification] = []
                justification_counts[justification].append(actor_id)
        
        # Find reuse patterns
        reuse_threshold = 3
        for justification, actors in justification_counts.items():
            if len(actors) >= reuse_threshold:
                unique_actors = set(actors)
                
                alert = AbuseAlert(
                    alert_id=f"REUSE-{uuid.uuid4().hex[:8].upper()}",
                    alert_type="JUSTIFICATION_REUSE",
                    severity=AbuseSeverity.MEDIUM,
                    actor_id=list(unique_actors)[0],
                    description=f"Identical justification used {len(actors)} times "
                              f"by {len(unique_actors)} different actors",
                    evidence={
                        "justification": justification[:100] + "...",
                        "usage_count": len(actors),
                        "unique_actors": len(unique_actors),
                        "actors": list(unique_actors)
                    },
                    recommended_action="REVIEW_JUSTIFICATION_AUTHENTICITY",
                    detected_at=datetime.utcnow()
                )
                alerts.append(alert)
        
        return alerts
    
    async def _aggregate_overrides_by_actor(
        self, 
        time_window: timedelta
    ) -> Dict[str, int]:
        """Aggregate override counts by actor for time window"""
        since = datetime.utcnow() - time_window
        
        try:
            results = await self.audit_logger.query(
                action="override_approved",
                start_time=since,
                limit=5000
            )
            
            # Aggregate by actor
            actor_counts: Dict[str, int] = {}
            for entry in results:
                actor_id = entry.get("actor_id", "unknown")
                actor_counts[actor_id] = actor_counts.get(actor_id, 0) + 1
            
            return actor_counts
        except Exception as e:
            logger.warning(f"Failed to aggregate overrides: {e}")
            return {}
    
    async def _get_actor_baseline(self, actor_id: str) -> float:
        """Get actor's historical baseline override rate"""
        if actor_id in self.actor_histories:
            return self.actor_histories[actor_id].avg_overrides_per_month
        
        # Calculate from audit logs (last 90 days baseline)
        try:
            overrides = await self.audit_logger.query(
                actor_id=actor_id,
                action="override_approved",
                start_time=datetime.utcnow() - timedelta(days=90),
                limit=1000
            )
            
            # Estimate monthly average
            monthly_rate = len(overrides) / 3.0  # 90 days = 3 months
            
            self.actor_histories[actor_id] = ActorHistory(
                actor_id=actor_id,
                avg_overrides_per_month=monthly_rate,
                total_decisions=len(overrides)
            )
            
            return monthly_rate
        except Exception:
            return 0.0
    
    async def _query_recent_overrides(
        self, 
        time_window: timedelta
    ) -> List[Dict[str, Any]]:
        """Query recent override decisions"""
        try:
            return await self.audit_logger.query(
                action="override_approved",
                start_time=datetime.utcnow() - time_window,
                limit=1000
            )
        except Exception as e:
            logger.warning(f"Failed to query recent overrides: {e}")
            return []
    
    # ============================================
    # 3. INDEPENDENT REVIEW MECHANISM
    # ============================================
    
    async def request_independent_review(
        self,
        decision_id: str,
        requester_id: str,
        concern_type: str,
        evidence: Dict[str, Any]
    ) -> ReviewCase:
        """
        Request independent review of high-authority decision.
        
        This allows anyone with "standing" to request review of
        decisions they believe may be problematic.
        """
        logger.info(f"Independent review requested for decision {decision_id}")
        
        # Validate requester has standing
        if not await self._validate_standing(requester_id):
            raise PermissionError(
                "Requester lacks standing for independent review. "
                "Must be L3+ or have been affected by the decision."
            )
        
        # Create review case
        case_id = f"REV-{uuid.uuid4().hex[:8].upper()}"
        
        review_case = ReviewCase(
            case_id=case_id,
            original_decision_id=decision_id,
            requester_id=requester_id,
            concern_type=concern_type,
            evidence=evidence,
            status=ReviewStatus.PENDING_REVIEW,
            assigned_reviewers=await self._select_reviewers(decision_id),
            created_at=datetime.utcnow(),
            review_deadline=datetime.utcnow() + timedelta(
                days=self.review_config["review_deadline_days"]
            )
        )
        
        self.review_cases[case_id] = review_case
        
        # Log review request
        await self.audit_logger.log(
            actor_type="HUMAN",
            actor_id=requester_id,
            action="independent_review_requested",
            action_category="REQUEST",
            resource_type="review_case",
            resource_id=case_id,
            after_state={
                "decision_id": decision_id,
                "concern_type": concern_type,
                "assigned_reviewers": review_case.assigned_reviewers
            },
            compliance_tags=["GOVERNANCE_OVERSIGHT", "INDEPENDENT_REVIEW"]
        )
        
        # Notify reviewers
        await self._notify_reviewers(review_case)
        
        return review_case
    
    async def _validate_standing(self, requester_id: str) -> bool:
        """
        Validate that requester has standing to request review.
        
        Standing requires:
        - L3+ authority level, OR
        - Directly affected by the decision (has audit trail showing impact)
        """
        # Query audit logs to verify requester's authority level
        try:
            # Check if user has high authority role
            authority_records = await self.audit_logger.query(
                actor_id=requester_id,
                action="authority_assigned",
                start_time=datetime.utcnow() - timedelta(days=365),
                limit=10
            )
            
            # Check for L3+ authority level
            high_authority_roles = ["L3_MANAGER", "L4_DIRECTOR", "L5_EXECUTIVE"]
            
            for record in authority_records:
                role = record.get("role", "")
                if role in high_authority_roles:
                    return True
            
            # Also check recent decisions where user was the decision target
            affected_records = await self.audit_logger.query(
                action="decision_made",
                start_time=datetime.utcnow() - timedelta(days=90),
                limit=100
            )
            
            # Check if requester was affected by any recent decision
            for record in affected_records:
                affected_parties = record.get("affected_parties", [])
                if requester_id in affected_parties:
                    return True
            
            return False
            
        except Exception as e:
            logger.warning(f"Standing validation failed: {e}")
            # Deny by default on error for security
            return False
    
    async def _select_reviewers(
        self, 
        decision_id: str
    ) -> List[str]:
        """
        Select independent reviewers for the case.
        
        Selection criteria:
        - Not involved in the original decision
        - Not in same chain of command
        - Available (not already overloaded)
        """
        min_reviewers = self.review_config["min_reviewers"]
        
        # In production, would query governance state to find eligible reviewers
        # For now, return placeholder reviewer IDs
        reviewers = [
            f"reviewer-{uuid.uuid4().hex[:6]}"
            for _ in range(min_reviewers)
        ]
        
        return reviewers
    
    async def _notify_reviewers(self, review_case: ReviewCase):
        """Notify assigned reviewers of new review case"""
        for reviewer_id in review_case.assigned_reviewers:
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="governance_oversight",
                action="reviewer_assigned",
                action_category="NOTIFICATION",
                resource_type="review_case",
                resource_id=review_case.case_id,
                after_state={
                    "reviewer_id": reviewer_id,
                    "deadline": review_case.review_deadline.isoformat()
                }
            )
    
    async def submit_review_findings(
        self,
        case_id: str,
        reviewer_id: str,
        findings: str,
        recommendation: str,
        confidence_score: float
    ) -> ReviewResult:
        """
        Submit findings from independent review.
        
        Requires consensus from multiple reviewers (2/3 majority).
        """
        if case_id not in self.review_cases:
            raise ValueError(f"Review case {case_id} not found")
        
        case = self.review_cases[case_id]
        
        # Add reviewer findings
        case.reviewer_findings.append({
            "reviewer_id": reviewer_id,
            "findings": findings,
            "recommendation": recommendation,
            "confidence": confidence_score,
            "submitted_at": datetime.utcnow().isoformat()
        })
        
        # Check if we have enough reviewers
        min_reviewers = self.review_config["min_reviewers"]
        
        if len(case.reviewer_findings) < min_reviewers:
            case.status = ReviewStatus.IN_PROGRESS
            return ReviewResult(
                status="PENDING_MORE_REVIEWS",
                final_recommendation="",
                confidence=0.0,
                actions=[],
                case_id=case_id,
                decided_at=datetime.utcnow()
            )
        
        # Analyze consensus
        recommendations = [f["recommendation"] for f in case.reviewer_findings]
        consensus = self._calculate_consensus(recommendations)
        
        consensus_threshold = self.review_config["consensus_threshold"]
        
        if consensus["agreement"] >= consensus_threshold:
            case.status = ReviewStatus.CONSENSUS_REACHED
            case.final_recommendation = consensus["majority_view"]
            
            result = ReviewResult(
                status="CONSENSUS_REACHED",
                final_recommendation=consensus["majority_view"],
                confidence=consensus["agreement"],
                actions=self._determine_actions(consensus["majority_view"]),
                case_id=case_id,
                decided_at=datetime.utcnow()
            )
        else:
            case.status = ReviewStatus.NO_CONSENSUS
            case.final_recommendation = "ESCALATE_TO_FULL_BOARD"
            
            result = ReviewResult(
                status="NO_CONSENSUS",
                final_recommendation="ESCALATE_TO_FULL_BOARD",
                confidence=consensus["agreement"],
                actions=["SCHEDULE_BOARD_HEARING"],
                case_id=case_id,
                decided_at=datetime.utcnow()
            )
        
        # Execute actions
        await self._execute_review_actions(result.actions, case)
        
        # Log completion
        await self.audit_logger.log(
            actor_type="SYSTEM",
            actor_id="governance_oversight",
            action="review_completed",
            action_category="COMPLETE",
            resource_type="review_case",
            resource_id=case_id,
            after_state={
                "status": result.status,
                "recommendation": result.final_recommendation,
                "confidence": result.confidence
            }
        )
        
        return result
    
    def _calculate_consensus(self, recommendations: List[str]) -> Dict[str, Any]:
        """Calculate consensus from multiple recommendations"""
        if not recommendations:
            return {"agreement": 0.0, "majority_view": "NO_RECOMMENDATIONS"}
        
        # Count occurrences
        from collections import Counter
        counts = Counter(recommendations)
        
        total = len(recommendations)
        majority = counts.most_common(1)[0]
        
        return {
            "agreement": majority[1] / total,
            "majority_view": majority[0],
            "all_recommendations": dict(counts)
        }
    
    def _determine_actions(self, recommendation: str) -> List[str]:
        """Determine actions based on review recommendation"""
        action_map = {
            "APPROVE": ["CLOSE_CASE"],
            "OVERRIDE_AUTHORITY": ["NOTIFY_HR", "REVOKE_AUTHORITY"],
            "SUSPEND": ["SUSPEND_PENDING_INVESTIGATION"],
            "NO_ACTION": ["CLOSE_CASE"],
            "FURTHER_INVESTIGATION": ["ASSIGN_INVESTIGATOR", "EXTEND_DEADLINE"]
        }
        
        return action_map.get(recommendation, ["SCHEDULE_BOARD_HEARING"])
    
    async def _execute_review_actions(
        self, 
        actions: List[str], 
        case: ReviewCase
    ):
        """Execute actions determined by review"""
        for action in actions:
            await self.audit_logger.log(
                actor_type="SYSTEM",
                actor_id="governance_oversight",
                action=f"review_action_{action.lower()}",
                action_category="ACTION",
                resource_type="review_case",
                resource_id=case.case_id,
                after_state={
                    "action": action,
                    "original_decision_id": case.original_decision_id
                }
            )
        
        if "CLOSE_CASE" in actions:
            case.status = ReviewStatus.RESOLVED
            case.completed_at = datetime.utcnow()
    
    # ============================================
    # 4. GOVERNANCE HEALTH METRICS
    # ============================================
    
    async def get_governance_health_metrics(self) -> GovernanceHealthMetrics:
        """Calculate current governance health metrics"""
        metrics = GovernanceHealthMetrics()
        
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        
        # Query metrics from audit
        try:
            # Override metrics
            override_count = await self._count_actions_since(
                "override_approved", thirty_days_ago
            )
            metrics.override_velocity_30d = override_count / 30.0
            
            override_approved = await self._count_actions_since(
                "override_approved", thirty_days_ago
            )
            override_rejected = await self._count_actions_since(
                "override_rejected", thirty_days_ago
            )
            total_overrides = override_approved + override_rejected
            metrics.override_approval_rate = (
                override_approved / total_overrides if total_overrides > 0 else 0.0
            )
            
            # Authority metrics
            metrics.l4_decision_count_30d = await self._count_actions_since(
                "l4_decision", thirty_days_ago
            )
            metrics.l5_decision_count_30d = await self._count_actions_since(
                "l5_decision", thirty_days_ago
            )
            metrics.emergency_declaration_count_30d = await self._count_actions_since(
                "emergency_activated", thirty_days_ago
            )
            
            # Anomaly metrics
            metrics.anomaly_alert_count = len(
                [a for a in self.active_alerts.values() 
                 if a.detected_at > thirty_days_ago]
            )
            
            # Review metrics
            metrics.pending_independent_reviews = sum(
                1 for c in self.review_cases.values()
                if c.status in [ReviewStatus.PENDING_REVIEW, ReviewStatus.IN_PROGRESS]
            )
            
            # Calculate overall health score
            metrics.overall_health_score = self._calculate_health_score(metrics)
            
        except Exception as e:
            logger.error(f"Failed to calculate governance metrics: {e}")
        
        return metrics
    
    async def _count_actions_since(
        self, 
        action: str, 
        since: datetime
    ) -> int:
        """Count actions since a given time"""
        try:
            results = await self.audit_logger.query(
                action=action,
                start_time=since,
                limit=10000
            )
            return len(results)
        except Exception:
            return 0
    
    def _calculate_health_score(
        self, 
        metrics: GovernanceHealthMetrics
    ) -> float:
        """Calculate composite governance health score (0-1)"""
        score = 1.0
        
        # Penalize for anomalies
        if metrics.anomaly_alert_count > 5:
            score -= 0.2
        elif metrics.anomaly_alert_count > 0:
            score -= 0.1
        
        # Penalize for high override velocity
        if metrics.override_velocity_30d > 0.5:  # More than 15 per month
            score -= 0.15
        
        # Penalize for pending reviews
        if metrics.pending_independent_reviews > 3:
            score -= 0.1
        
        # Penalize for emergency declarations
        if metrics.emergency_declaration_count_30d > 10:
            score -= 0.15
        
        # Bonus for high approval rate (transparency)
        if metrics.override_approval_rate > 0.8:
            score += 0.05
        
        return max(0.0, min(1.0, score))
    
    # ============================================
    # 5. START OVERSIGHT SERVICES
    # ============================================
    
    async def start_continuous_monitoring(
        self,
        abuse_check_interval_hours: int = 24,
        stop_event: Optional[asyncio.Event] = None
    ):
        """Start continuous oversight monitoring"""
        logger.info("Starting governance oversight continuous monitoring")
        
        # Create stop event if not provided
        if stop_event is None:
            stop_event = asyncio.Event()
        
        while not stop_event.is_set():
            try:
                # Run abuse detection
                await self.detect_override_abuse()
                
                # Check for pending reviews deadline
                await self._check_review_deadlines()
                
                # Wait for next interval or check for stop
                try:
                    await asyncio.wait_for(
                        stop_event.wait(),
                        timeout=abuse_check_interval_hours * 3600
                    )
                except asyncio.TimeoutError:
                    # Normal timeout - continue loop
                    pass
                    
            except asyncio.CancelledError:
                logger.info("Continuous monitoring cancelled")
                break
            except Exception as e:
                logger.error(f"Continuous monitoring error: {e}")
                await asyncio.sleep(3600)  # Retry in 1 hour
        
        logger.info("Governance oversight monitoring stopped")
    
    async def _check_review_deadlines(self):
        """Check and handle overdue reviews"""
        now = datetime.utcnow()
        
        for case_id, case in self.review_cases.items():
            if case.status in [ReviewStatus.PENDING_REVIEW, ReviewStatus.IN_PROGRESS]:
                if now > case.review_deadline:
                    # Escalate overdue review
                    case.status = ReviewStatus.ESCALATED
                    
                    await self.audit_logger.log(
                        actor_type="SYSTEM",
                        actor_id="governance_oversight",
                        action="review_deadline_escalated",
                        action_category="ESCALATE",
                        resource_type="review_case",
                        resource_id=case_id,
                        after_state={
                            "original_deadline": case.review_deadline.isoformat(),
                            "escalated_at": now.isoformat()
                        }
                    )


# ============================================
# ML Analyzer for Governance Patterns
# ============================================


class GovernanceMLAnalyzer:
    """
    Machine learning model for detecting governance anomalies.
    
    Note: This is a simplified implementation. In production,
    would use trained ML models (e.g., scikit-learn, TensorFlow).
    """
    
    def __init__(
        self, 
        audit_logger: AuditLogger,
        actor_histories: Dict[str, ActorHistory]
    ):
        self.audit_logger = audit_logger
        self.actor_histories = actor_histories
        
        # Feature weights (would be learned in production)
        self.weights = {
            "time_of_day": 0.1,
            "day_of_week": 0.1,
            "decision_frequency": 0.2,
            "justification_length": 0.15,
            "resource_scope": 0.15,
            "actor_history": 0.3
        }
    
    async def analyze_decision_pattern(
        self, 
        decision: Dict[str, Any]
    ) -> float:
        """
        Return anomaly score 0.0-1.0 (higher = more anomalous)
        
        Analyzes decision patterns to detect unusual behavior.
        """
        features = self._extract_features(decision)
        
        # Calculate anomaly score
        anomaly_score = self._calculate_anomaly_score(features)
        
        return float(anomaly_score)
    
    def _extract_features(self, decision: Dict[str, Any]) -> Dict[str, float]:
        """Extract features from decision for analysis"""
        features = {}
        
        # Time features
        timestamp = decision.get("timestamp")
        if timestamp:
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            
            features["time_of_day"] = timestamp.hour / 24.0
            features["day_of_week"] = timestamp.weekday() / 7.0
            
            # Is it unusual hour? (11pm - 5am = anomalous)
            features["unusual_hour"] = 1.0 if (
                timestamp.hour >= 23 or timestamp.hour <= 5
            ) else 0.0
        
        # Decision frequency
        actor_id = decision.get("actor_id", "")
        if actor_id in self.actor_histories:
            history = self.actor_histories[actor_id]
            features["decision_frequency"] = min(
                history.avg_overrides_per_month / 10.0, 1.0
            )
        else:
            features["decision_frequency"] = 0.1
        
        # Justification length
        justification = decision.get("justification", "")
        features["justification_length"] = min(len(justification) / 500.0, 1.0)
        
        # Resource scope
        resource_id = decision.get("resource_id", "")
        features["resource_scope"] = 1.0 if "*" in resource_id else 0.3
        
        return features
    
    def _calculate_anomaly_score(self, features: Dict[str, float]) -> float:
        """Calculate weighted anomaly score from features"""
        score = 0.0
        
        # Unusual hour contributes significantly
        if features.get("unusual_hour", 0) > 0:
            score += 0.3
        
        # High decision frequency
        if features.get("decision_frequency", 0) > 0.7:
            score += 0.25
        
        # Short justification
        if features.get("justification_length", 1) < 0.2:
            score += 0.25
        
        # Broad resource scope
        if features.get("resource_scope", 0) > 0.5:
            score += 0.2
        
        return min(1.0, score)


# Export components
__all__ = [
    'GovernanceOversightBoard',
    'GovernanceMLAnalyzer',
    'AuthorityAuditReport',
    'AuthorityAuditFinding',
    'AbuseAlert',
    'ReviewCase',
    'ReviewResult',
    'GovernanceHealthMetrics',
    'AuthorityLevel',
    'AbuseSeverity',
    'ReviewStatus'
]
