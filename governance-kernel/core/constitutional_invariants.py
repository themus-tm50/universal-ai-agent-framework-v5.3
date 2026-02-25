"""
IGF v9.3 - Layer 0: Constitutional Invariants
Non-overridable structural constraints for governance stability
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class InvariantViolationError(Exception):
    """Raised when a constitutional invariant is violated"""
    pass


class AuthorityLevel(Enum):
    """Authority levels for governance decisions"""
    L0_SYSTEM = "L0_System"
    L1_ADVISORY = "L1_Advisory"
    L2_SUPERVISOR = "L2_Supervisor"
    L3_MANAGER = "L3_Manager"
    L4_DIRECTOR = "L4_Director"
    L5_EXECUTIVE = "L5_Executive"


@dataclass
class InvariantCheck:
    """Result of an invariant check"""
    invariant_name: str
    passed: bool
    violation_details: Optional[str] = None
    severity: str = "CRITICAL"
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()



class ConstitutionalInvariants:
    """
    Layer 0: Non-overridable structural constraints
    
    These invariants cannot be bypassed, overridden, or modified
    by any authority level within the system.
    """
    
    # ============================================
    # CONSTANTS - Constitutional Constraints
    # ============================================
    
    # 1. Authority Cap - No single actor exceeds 40% authority share
    MAX_AUTHORITY_CONCENTRATION = 0.40
    
    # 2. AI Boundary Lock - AI cannot autonomously expand authority
    AI_AUTONOMOUS_EXPANSION_FORBIDDEN = True
    
    # 3. Emergency Expiry - Emergency authority auto-expires after 7 days
    EMERGENCY_MAX_DURATION_DAYS = 7
    
    # 4. Immutable Logging - All structural changes logged immutably
    STRUCTURAL_CHANGES_IMMUTABLE = True
    
    # 5. Escalation Review - Escalation authority must be reviewable
    ESCALATION_REVIEW_MANDATORY = True
    
    # 6. Minimum Override Frequency - Humans must maintain oversight
    MIN_HUMAN_OVERRIDE_FREQUENCY = 0.05  # 5% minimum
    
    # 7. Maximum Weight Drift - Policy weights cannot drift >30% without review
    MAX_WEIGHT_DRIFT_WITHOUT_REVIEW = 0.30
    
    # 8. Plural Approval for Constitutional Changes
    CONSTITUTIONAL_CHANGE_MIN_APPROVERS = 3
    
    def __init__(self, audit_logger=None):
        self.audit_logger = audit_logger
        self.violation_history: List[InvariantCheck] = []
        
    # ============================================
    # INVARIANT CHECK METHODS
    # ============================================
    
    def check_authority_concentration(self, authority_distribution: Dict[str, float]) -> InvariantCheck:
        """
        Check that no single actor exceeds MAX_AUTHORITY_CONCENTRATION
        
        Args:
            authority_distribution: Dict mapping actor_id to authority share (0-1)
            
        Returns:
            InvariantCheck with pass/fail status
        """
        if not authority_distribution:
            return InvariantCheck(
                invariant_name="AUTHORITY_CONCENTRATION",
                passed=True,
                violation_details="No authority distribution provided"
            )
        
        max_share = max(authority_distribution.values())
        max_actor = max(authority_distribution.items(), key=lambda x: x[1])[0]

        
        if max_share > self.MAX_AUTHORITY_CONCENTRATION:
            violation_msg = (
                f"Actor {max_actor} has {max_share:.1%} authority, "
                f"exceeding constitutional limit of {self.MAX_AUTHORITY_CONCENTRATION:.0%}"
            )
            
            check = InvariantCheck(
                invariant_name="AUTHORITY_CONCENTRATION",
                passed=False,
                violation_details=violation_msg,
                severity="CRITICAL"
            )
            self.violation_history.append(check)
            
            if self.audit_logger:
                self.audit_logger.log_invariant_violation(check)
            
            logger.critical(f"CONSTITUTIONAL VIOLATION: {violation_msg}")
            return check
        
        return InvariantCheck(
            invariant_name="AUTHORITY_CONCENTRATION",
            passed=True,
            violation_details=f"Max concentration: {max_share:.1%} within limits"
        )
    
    def check_ai_authority_expansion(self, 
                                    current_ai_level: str,
                                    requested_ai_level: str,
                                    requesting_entity: str) -> InvariantCheck:
        """
        Check that AI is not attempting autonomous authority expansion
        
        Args:
            current_ai_level: Current AI authority level
            requested_ai_level: Requested AI authority level
            requesting_entity: Entity requesting the change
            
        Returns:
            InvariantCheck with pass/fail status
        """
        # Check if AI is requesting its own expansion
        if "AI" in requesting_entity.upper() or "SYSTEM" in requesting_entity.upper():
            if self.AI_AUTONOMOUS_EXPANSION_FORBIDDEN:
                violation_msg = (
                    f"AI entity '{requesting_entity}' attempted to expand authority "
                    f"from {current_ai_level} to {requested_ai_level}. "
                    f"This violates constitutional invariant: AI_AUTONOMOUS_EXPANSION_FORBIDDEN"
                )
                
                check = InvariantCheck(
                    invariant_name="AI_AUTONOMOUS_EXPANSION",
                    passed=False,
                    violation_details=violation_msg,
                    severity="CRITICAL"
                )
                self.violation_history.append(check)
                
                if self.audit_logger:
                    self.audit_logger.log_invariant_violation(check)
                
                logger.critical(f"CONSTITUTIONAL VIOLATION: {violation_msg}")
                return check
        
        return InvariantCheck(
            invariant_name="AI_AUTONOMOUS_EXPANSION",
            passed=True,
            violation_details="Authority change not initiated by AI"
        )
    
    def check_emergency_duration(self, 
                                emergency_start: datetime,
                                requested_extension: Optional[timedelta] = None) -> InvariantCheck:
        """
        Check that emergency authority has not exceeded maximum duration
        
        Args:
            emergency_start: When emergency authority was granted
            requested_extension: Optional extension request
            
        Returns:
            InvariantCheck with pass/fail status
        """
        now = datetime.utcnow()
        elapsed = now - emergency_start
        max_duration = timedelta(days=self.EMERGENCY_MAX_DURATION_DAYS)
        
        if elapsed > max_duration:
            violation_msg = (
                f"Emergency authority has exceeded constitutional limit of "
                f"{self.EMERGENCY_MAX_DURATION_DAYS} days. "
                f"Elapsed: {elapsed.days} days. "
                f"Emergency authority must be revoked immediately."
            )
            
            check = InvariantCheck(
                invariant_name="EMERGENCY_DURATION",
                passed=False,
                violation_details=violation_msg,
                severity="CRITICAL"
            )
            self.violation_history.append(check)
            
            if self.audit_logger:
                self.audit_logger.log_invariant_violation(check)
            
            logger.critical(f"CONSTITUTIONAL VIOLATION: {violation_msg}")
            return check
        
        # Check if extension would exceed limit
        if requested_extension:
            projected_duration = elapsed + requested_extension
            if projected_duration > max_duration:
                violation_msg = (
                    f"Requested extension would exceed constitutional limit. "
                    f"Current: {elapsed.days} days, "
                    f"Requested extension: {requested_extension.days} days, "
                    f"Limit: {self.EMERGENCY_MAX_DURATION_DAYS} days"
                )
                
                check = InvariantCheck(
                    invariant_name="EMERGENCY_DURATION",
                    passed=False,
                    violation_details=violation_msg,
                    severity="HIGH"
                )
                self.violation_history.append(check)
                return check
        
        remaining = max_duration - elapsed
        return InvariantCheck(
            invariant_name="EMERGENCY_DURATION",
            passed=True,
            violation_details=f"Emergency valid. Remaining: {remaining.days} days"
        )
    
    def check_structural_change_logging(self, 
                                       change_type: str,
                                       change_recorded: bool) -> InvariantCheck:
        """
        Check that structural changes are logged immutably
        
        Args:
            change_type: Type of structural change
            change_recorded: Whether the change was recorded
            
        Returns:
            InvariantCheck with pass/fail status
        """
        if not change_recorded and self.STRUCTURAL_CHANGES_IMMUTABLE:
            violation_msg = (
                f"Structural change '{change_type}' was not recorded in immutable log. "
                f"This violates constitutional invariant: STRUCTURAL_CHANGES_IMMUTABLE"
            )
            
            check = InvariantCheck(
                invariant_name="STRUCTURAL_LOGGING",
                passed=False,
                violation_details=violation_msg,
                severity="CRITICAL"
            )
            self.violation_history.append(check)
            
            # This violation must be logged even if audit_logger fails
            try:
                if self.audit_logger:
                    self.audit_logger.log_invariant_violation(check)
            except Exception as e:
                logger.error(f"Failed to log invariant violation: {e}")
            
            logger.critical(f"CONSTITUTIONAL VIOLATION: {violation_msg}")
            return check
        
        return InvariantCheck(
            invariant_name="STRUCTURAL_LOGGING",
            passed=True,
            violation_details=f"Structural change '{change_type}' properly logged"
        )
    
    def check_weight_drift(self,
                          original_weights: Dict[str, float],
                          current_weights: Dict[str, float]) -> InvariantCheck:
        """
        Check that policy weights have not drifted beyond constitutional limits
        
        Args:
            original_weights: Original policy weights
            current_weights: Current policy weights
            
        Returns:
            InvariantCheck with pass/fail status
        """
        max_drift = 0.0
        max_drift_key = None
        
        for key in set(original_weights.keys()) | set(current_weights.keys()):
            original = original_weights.get(key, 0.0)
            current = current_weights.get(key, 0.0)
            drift = abs(current - original)
            
            if drift > max_drift:
                max_drift = drift
                max_drift_key = key
        
        if max_drift > self.MAX_WEIGHT_DRIFT_WITHOUT_REVIEW:
            violation_msg = (
                f"Weight drift exceeds constitutional limit. "
                f"Max drift: {max_drift:.1%} on '{max_drift_key}', "
                f"Limit: {self.MAX_WEIGHT_DRIFT_WITHOUT_REVIEW:.0%}. "
                f"Mandatory review required."
            )
            
            check = InvariantCheck(
                invariant_name="WEIGHT_DRIFT",
                passed=False,
                violation_details=violation_msg,
                severity="HIGH"
            )
            self.violation_history.append(check)
            
            if self.audit_logger:
                self.audit_logger.log_invariant_violation(check)
            
            logger.warning(f"CONSTITUTIONAL VIOLATION: {violation_msg}")
            return check
        
        return InvariantCheck(
            invariant_name="WEIGHT_DRIFT",
            passed=True,
            violation_details=f"Max weight drift: {max_drift:.1%} within limits"
        )
    
    def check_constitutional_change_approval(self,
                                           approvers: List[str],
                                           approver_levels: List[AuthorityLevel]) -> InvariantCheck:
        """
        Check that constitutional changes have plural approval
        
        Args:
            approvers: List of approver IDs
            approver_levels: List of approver authority levels
            
        Returns:
            InvariantCheck with pass/fail status
        """
        if len(approvers) < self.CONSTITUTIONAL_CHANGE_MIN_APPROVERS:
            violation_msg = (
                f"Constitutional change requires {self.CONSTITUTIONAL_CHANGE_MIN_APPROVERS} approvers, "
                f"but only {len(approvers)} provided: {approvers}"
            )
            
            check = InvariantCheck(
                invariant_name="CONSTITUTIONAL_CHANGE_APPROVAL",
                passed=False,
                violation_details=violation_msg,
                severity="CRITICAL"
            )
            self.violation_history.append(check)
            
            if self.audit_logger:
                self.audit_logger.log_invariant_violation(check)
            
            logger.critical(f"CONSTITUTIONAL VIOLATION: {violation_msg}")
            return check
        
        # Check that approvers are from different authority levels (diversity requirement)
        unique_levels = set(approver_levels)
        if len(unique_levels) < 2:
            violation_msg = (
                f"Constitutional change requires approvers from at least 2 authority levels, "
                f"but only {len(unique_levels)} level(s) represented: {[l.value for l in unique_levels]}"
            )
            
            check = InvariantCheck(
                invariant_name="CONSTITUTIONAL_CHANGE_APPROVAL",
                passed=False,
                violation_details=violation_msg,
                severity="HIGH"
            )
            self.violation_history.append(check)
            return check
        
        return InvariantCheck(
            invariant_name="CONSTITUTIONAL_CHANGE_APPROVAL",
            passed=True,
            violation_details=f"Constitutional change approved by {len(approvers)} diverse approvers"
        )
    
    # ============================================
    # COMPREHENSIVE CHECK
    # ============================================
    
    def run_all_checks(self, context: Dict[str, Any]) -> List[InvariantCheck]:
        """
        Run all constitutional invariant checks
        
        Args:
            context: Dictionary containing all necessary data for checks
            
        Returns:
            List of InvariantCheck results
        """
        results = []
        
        # Check authority concentration if data provided
        if "authority_distribution" in context:
            results.append(
                self.check_authority_concentration(context["authority_distribution"])
            )
        
        # Check AI expansion if data provided
        if all(k in context for k in ["current_ai_level", "requested_ai_level", "requesting_entity"]):
            results.append(
                self.check_ai_authority_expansion(
                    context["current_ai_level"],
                    context["requested_ai_level"],
                    context["requesting_entity"]
                )
            )
        
        # Check emergency duration if data provided
        if "emergency_start" in context:
            results.append(
                self.check_emergency_duration(
                    context["emergency_start"],
                    context.get("requested_extension")
                )
            )
        
        # Check structural logging if data provided
        if "change_type" in context:
            results.append(
                self.check_structural_change_logging(
                    context["change_type"],
                    context.get("change_recorded", False)
                )
            )
        
        # Check weight drift if data provided
        if all(k in context for k in ["original_weights", "current_weights"]):
            results.append(
                self.check_weight_drift(
                    context["original_weights"],
                    context["current_weights"]
                )
            )
        
        # Check constitutional change approval if data provided
        if "approvers" in context and "approver_levels" in context:
            results.append(
                self.check_constitutional_change_approval(
                    context["approvers"],
                    context["approver_levels"]
                )
            )
        
        return results
    
    def get_violation_summary(self) -> Dict[str, Any]:
        """
        Get summary of all invariant violations
        """
        critical = [v for v in self.violation_history if v.severity == "CRITICAL"]
        high = [v for v in self.violation_history if v.severity == "HIGH"]
        
        return {
            "total_violations": len(self.violation_history),
            "critical_violations": len(critical),
            "high_violations": len(high),
            "recent_violations": [
                {
                    "invariant": v.invariant_name,
                    "severity": v.severity,
                    "timestamp": v.timestamp.isoformat() if v.timestamp else None,
                    "details": v.violation_details
                }
                for v in self.violation_history[-10:]  # Last 10
            ]

        }
