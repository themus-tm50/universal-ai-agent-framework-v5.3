"""
IGF v9.3 - Layer 6: Governance Resilience Index
Composite scoring: structural stability, not normative judgment
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
import math
import logging

logger = logging.getLogger(__name__)


class ResilienceDimension(Enum):
    """Dimensions of governance resilience"""
    STRUCTURAL_STABILITY = "structural_stability"
    ADAPTIVE_CAPACITY = "adaptive_capacity"
    DEFENSE_EFFECTIVENESS = "defense_effectiveness"
    RECOVERY_CAPABILITY = "recovery_capability"


@dataclass
class DimensionScore:
    """Score for a single resilience dimension"""
    dimension: ResilienceDimension
    score: float  # 0-1
    weight: float
    confidence: float
    contributing_factors: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "dimension": self.dimension.value,
            "score": self.score,
            "weight": self.weight,
            "confidence": self.confidence,
            "contributing_factors": self.contributing_factors
        }


@dataclass
class ResilienceIndex:
    """Complete governance resilience index"""
    overall_score: float  # 0-1
    dimensions: List[DimensionScore]
    trend: str  # improving, stable, deteriorating
    confidence: float
    timestamp: datetime
    assessment_period_days: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_score": self.overall_score,
            "dimensions": [d.to_dict() for d in self.dimensions],
            "trend": self.trend,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat(),
            "assessment_period_days": self.assessment_period_days
        }


class GovernanceResilienceIndex:
    """
    Layer 6: Governance Resilience Index
    
    Composite scoring system that measures structural stability,
    not normative judgment. Combines all previous layers into a
    single resilience metric.
    
    Key principle: Non-normative - measures structural integrity,
    not whether governance is "good" or "bad" by cultural standards.
    """
    
    # Default dimension weights
    DEFAULT_WEIGHTS = {
        ResilienceDimension.STRUCTURAL_STABILITY: 0.30,
        ResilienceDimension.ADAPTIVE_CAPACITY: 0.25,
        ResilienceDimension.DEFENSE_EFFECTIVENESS: 0.25,
        ResilienceDimension.RECOVERY_CAPABILITY: 0.20
    }
    
    # Score thresholds for classification
    SCORE_THRESHOLDS = {
        "excellent": 0.85,
        "good": 0.70,
        "adequate": 0.55,
        "concern": 0.40,
        "critical": 0.25
    }
    
    def __init__(self,
                 dimension_weights: Optional[Dict[ResilienceDimension, float]] = None,
                 history_window_days: int = 90):
        """
        Initialize resilience index calculator
        
        Args:
            dimension_weights: Custom weights for dimensions
            history_window_days: Window for trend analysis
        """
        self.dimension_weights = dimension_weights or self.DEFAULT_WEIGHTS.copy()
        self.history_window_days = history_window_days
        self.index_history: List[ResilienceIndex] = []
        
        # Validate weights sum to 1.0
        total = sum(self.dimension_weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(f"Dimension weights sum to {total}, normalizing")
            self.dimension_weights = {
                k: v / total for k, v in self.dimension_weights.items()
            }
    
    # ============================================
    # DIMENSION CALCULATIONS
    # ============================================
    
    def calculate_structural_stability(self,
                                       constitutional_violations: int,
                                       invariant_checks: List[Dict],
                                       authority_distribution: Dict[str, float]) -> DimensionScore:
        """
        Calculate structural stability dimension
        
        Measures constitutional integrity and authority distribution health.
        """
        factors = []
        
        # Base score starts at 1.0
        score = 1.0
        
        # Deduct for constitutional violations
        if constitutional_violations > 0:
            violation_penalty = min(0.5, constitutional_violations * 0.1)
            score -= violation_penalty
            factors.append(f"{constitutional_violations} constitutional violations")
        
        # Check invariant health
        failed_invariants = [c for c in invariant_checks if not c.get("passed", True)]
        if failed_invariants:
            invariant_penalty = min(0.3, len(failed_invariants) * 0.05)
            score -= invariant_penalty
            factors.append(f"{len(failed_invariants)} failed invariant checks")
        
        # Check authority concentration
        if authority_distribution:
            max_share = max(authority_distribution.values())
            if max_share > 0.5:
                concentration_penalty = (max_share - 0.5) * 0.5
                score -= concentration_penalty
                factors.append(f"High authority concentration: {max_share:.1%}")
        
        # Ensure score stays in valid range
        score = max(0.0, min(1.0, score))
        
        # Calculate confidence based on data quality
        confidence = 0.9 if invariant_checks else 0.6
        
        return DimensionScore(
            dimension=ResilienceDimension.STRUCTURAL_STABILITY,
            score=round(score, 2),
            weight=self.dimension_weights[ResilienceDimension.STRUCTURAL_STABILITY],
            confidence=confidence,
            contributing_factors=factors if factors else ["No structural issues detected"]
        )
    
    def calculate_adaptive_capacity(self,
                                     baseline_established: bool,
                                     z_score_variance: float,
                                     trend_stability: float) -> DimensionScore:
        """
        Calculate adaptive capacity dimension
        
        Measures ability to learn from institutional history and adapt.
        """
        factors = []
        
        # Base score
        score = 0.7  # Start with moderate score
        
        # Bonus for established baseline
        if baseline_established:
            score += 0.15
            factors.append("Baseline established from institutional history")
        else:
            score -= 0.2
            factors.append("Baseline not yet established")
        
        # Penalty for high z-score variance (unstable adaptation)
        if z_score_variance > 2.0:
            variance_penalty = min(0.2, (z_score_variance - 2.0) * 0.05)
            score -= variance_penalty
            factors.append(f"High metric variance: {z_score_variance:.2f}")
        else:
            factors.append("Metric variance within normal range")
        
        # Bonus for trend stability
        if trend_stability > 0.8:
            score += 0.1
            factors.append("Stable trend patterns")
        elif trend_stability < 0.5:
            score -= 0.1
            factors.append("Unstable trend patterns")
        
        score = max(0.0, min(1.0, score))
        
        confidence = 0.85 if baseline_established else 0.5
        
        return DimensionScore(
            dimension=ResilienceDimension.ADAPTIVE_CAPACITY,
            score=round(score, 2),
            weight=self.dimension_weights[ResilienceDimension.ADAPTIVE_CAPACITY],
            confidence=confidence,
            contributing_factors=factors
        )
    
    def calculate_defense_effectiveness(self,
                                         detection_rate: float,
                                         false_positive_rate: float,
                                         response_time_hours: float,
                                         defenses_available: int,
                                         defenses_triggered: int) -> DimensionScore:
        """
        Calculate defense effectiveness dimension
        
        Measures ability to detect and respond to threats.
        """
        factors = []
        
        # Base score from detection rate
        score = detection_rate * 0.4  # 40% weight on detection
        
        # Penalty for false positives
        if false_positive_rate > 0.1:
            fp_penalty = min(0.15, (false_positive_rate - 0.1) * 0.5)
            score -= fp_penalty
            factors.append(f"High false positive rate: {false_positive_rate:.1%}")
        else:
            factors.append(f"Acceptable false positive rate: {false_positive_rate:.1%}")
        
        # Response time scoring
        if response_time_hours < 1:
            score += 0.3  # Excellent response
            factors.append("Sub-hour response time")
        elif response_time_hours < 4:
            score += 0.2  # Good response
            factors.append("4-hour response time")
        elif response_time_hours < 24:
            score += 0.1  # Adequate response
            factors.append("24-hour response time")
        else:
            score -= 0.1  # Slow response
            factors.append(f"Slow response: {response_time_hours:.0f} hours")
        
        # Defense activation ratio
        if defenses_available > 0:
            activation_ratio = defenses_triggered / defenses_available
            score += activation_ratio * 0.2  # Up to 0.2 for full activation
            factors.append(f"{defenses_triggered}/{defenses_available} defenses activated")
        
        score = max(0.0, min(1.0, score))
        
        confidence = 0.8 if detection_rate > 0.5 else 0.6
        
        return DimensionScore(
            dimension=ResilienceDimension.DEFENSE_EFFECTIVENESS,
            score=round(score, 2),
            weight=self.dimension_weights[ResilienceDimension.DEFENSE_EFFECTIVENESS],
            confidence=confidence,
            contributing_factors=factors
        )
    
    def calculate_recovery_capability(self,
                                      mean_time_to_recovery: float,  # hours
                                      recovery_success_rate: float,
                                      backup_systems_available: bool,
                                      incident_post_mortems_completed: int,
                                      total_incidents: int) -> DimensionScore:
        """
        Calculate recovery capability dimension
        
        Measures ability to recover from governance failures.
        """
        factors = []
        
        # Base score
        score = 0.5
        
        # MTTR scoring (lower is better)
        if mean_time_to_recovery < 4:
            score += 0.25
            factors.append("Excellent MTTR: <4 hours")
        elif mean_time_to_recovery < 24:
            score += 0.15
            factors.append("Good MTTR: <24 hours")
        elif mean_time_to_recovery < 72:
            score += 0.05
            factors.append("Adequate MTTR: <72 hours")
        else:
            score -= 0.1
            factors.append(f"Poor MTTR: {mean_time_to_recovery:.0f} hours")
        
        # Recovery success rate
        score += recovery_success_rate * 0.2  # Up to 0.2 for 100% success
        factors.append(f"{recovery_success_rate:.0%} recovery success rate")
        
        # Backup systems
        if backup_systems_available:
            score += 0.1
            factors.append("Backup systems available")
        else:
            score -= 0.1
            factors.append("No backup systems")
        
        # Learning from incidents
        if total_incidents > 0:
            learning_ratio = incident_post_mortems_completed / total_incidents
            score += learning_ratio * 0.1  # Up to 0.1 for full learning
            factors.append(f"{incident_post_mortems_completed}/{total_incidents} post-mortems completed")
        
        score = max(0.0, min(1.0, score))
        
        confidence = 0.75 if total_incidents > 0 else 0.5
        
        return DimensionScore(
            dimension=ResilienceDimension.RECOVERY_CAPABILITY,
            score=round(score, 2),
            weight=self.dimension_weights[ResilienceDimension.RECOVERY_CAPABILITY],
            confidence=confidence,
            contributing_factors=factors
        )
    
    # ============================================
    # COMPOSITE INDEX CALCULATION
    # ============================================
    
    def calculate_resilience_index(self,
                                   # Structural stability inputs
                                   constitutional_violations: int = 0,
                                   invariant_checks: Optional[List[Dict]] = None,
                                   authority_distribution: Optional[Dict[str, float]] = None,
                                   # Adaptive capacity inputs
                                   baseline_established: bool = False,
                                   z_score_variance: float = 1.0,
                                   trend_stability: float = 0.7,
                                   # Defense effectiveness inputs
                                   detection_rate: float = 0.0,
                                   false_positive_rate: float = 0.0,
                                   response_time_hours: float = 48.0,
                                   defenses_available: int = 0,
                                   defenses_triggered: int = 0,
                                   # Recovery capability inputs
                                   mean_time_to_recovery: float = 48.0,
                                   recovery_success_rate: float = 0.0,
                                   backup_systems_available: bool = False,
                                   incident_post_mortems_completed: int = 0,
                                   total_incidents: int = 0) -> ResilienceIndex:
        """
        Calculate complete governance resilience index
        
        Combines all four dimensions into a single composite score.
        
        Returns:
            ResilienceIndex with overall score and dimension breakdown
        """
        # Calculate individual dimensions
        structural = self.calculate_structural_stability(
            constitutional_violations,
            invariant_checks or [],
            authority_distribution or {}
        )
        
        adaptive = self.calculate_adaptive_capacity(
            baseline_established,
            z_score_variance,
            trend_stability
        )
        
        defense = self.calculate_defense_effectiveness(
            detection_rate,
            false_positive_rate,
            response_time_hours,
            defenses_available,
            defenses_triggered
        )
        
        recovery = self.calculate_recovery_capability(
            mean_time_to_recovery,
            recovery_success_rate,
            backup_systems_available,
            incident_post_mortems_completed,
            total_incidents
        )
        
        dimensions = [structural, adaptive, defense, recovery]
        
        # Calculate weighted composite score
        overall_score = sum(d.score * d.weight for d in dimensions)
        
        # Calculate overall confidence
        overall_confidence = sum(d.confidence * d.weight for d in dimensions)
        
        # Determine trend
        trend = self._calculate_trend(overall_score)
        
        index = ResilienceIndex(
            overall_score=round(overall_score, 2),
            dimensions=dimensions,
            trend=trend,
            confidence=round(overall_confidence, 2),
            timestamp=datetime.utcnow(),
            assessment_period_days=self.history_window_days
        )
        
        # Store in history
        self.index_history.append(index)
        
        # Trim history to window
        cutoff = datetime.utcnow() - timedelta(days=self.history_window_days)
        self.index_history = [h for h in self.index_history if h.timestamp > cutoff]
        
        return index
    
    def _calculate_trend(self, current_score: float) -> str:
        """
        Calculate trend based on historical scores
        """
        if len(self.index_history) < 3:
            return "insufficient_data"
        
        # Get recent scores
        recent_scores = [h.overall_score for h in self.index_history[-5:]]
        
        if len(recent_scores) < 2:
            return "stable"
        
        # Calculate slope
        n = len(recent_scores)
        x_mean = (n - 1) / 2
        y_mean = sum(recent_scores) / n
        
        numerator = sum((i - x_mean) * (score - y_mean) for i, score in enumerate(recent_scores))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator
        
        # Classify trend
        if slope > 0.02:
            return "improving"
        elif slope < -0.02:
            return "deteriorating"
        else:
            return "stable"
    
    # ============================================
    # CLASSIFICATION & INTERPRETATION
    # ============================================
    
    def classify_resilience(self, score: float) -> str:
        """
        Classify resilience score into category
        
        Non-normative: These are structural stability levels,
        not value judgments about governance quality.
        """
        if score >= self.SCORE_THRESHOLDS["excellent"]:
            return "excellent"
        elif score >= self.SCORE_THRESHOLDS["good"]:
            return "good"
        elif score >= self.SCORE_THRESHOLDS["adequate"]:
            return "adequate"
        elif score >= self.SCORE_THRESHOLDS["concern"]:
            return "concern"
        elif score >= self.SCORE_THRESHOLDS["critical"]:
            return "warning"
        else:
            return "critical"
    
    def get_resilience_assessment(self, index: ResilienceIndex) -> Dict[str, Any]:
        """
        Get comprehensive resilience assessment
        
        Non-normative assessment focused on structural stability.
        """
        classification = self.classify_resilience(index.overall_score)
        
        # Identify weakest dimension
        weakest = min(index.dimensions, key=lambda d: d.score)
        
        # Identify strongest dimension
        strongest = max(index.dimensions, key=lambda d: d.score)
        
        # Generate recommendations based on structural analysis
        recommendations = self._generate_structural_recommendations(index, weakest)
        
        return {
            "classification": classification,
            "overall_score": index.overall_score,
            "trend": index.trend,
            "confidence": index.confidence,
            "weakest_dimension": {
                "name": weakest.dimension.value,
                "score": weakest.score,
                "factors": weakest.contributing_factors
            },
            "strongest_dimension": {
                "name": strongest.dimension.value,
                "score": strongest.score
            },
            "all_dimensions": [d.to_dict() for d in index.dimensions],
            "recommendations": recommendations,
            "assessment_timestamp": index.timestamp.isoformat()
        }
    
    def _generate_structural_recommendations(self, 
                                             index: ResilienceIndex,
                                             weakest: DimensionScore) -> List[str]:
        """
        Generate structural improvement recommendations
        
        Focuses on structural stability, not cultural norms.
        """
        recommendations = []
        
        # Overall score recommendations
        if index.overall_score < 0.4:
            recommendations.append(
                "CRITICAL: Structural stability severely compromised. "
                "Immediate comprehensive audit required."
            )
        elif index.overall_score < 0.6:
            recommendations.append(
                "Structural stability below threshold. Prioritize weakest dimension: "
                f"{weakest.dimension.value}"
            )
        
        # Dimension-specific recommendations
        if weakest.dimension == ResilienceDimension.STRUCTURAL_STABILITY:
            recommendations.extend([
                "Review constitutional invariant enforcement",
                "Audit authority distribution for concentration risk",
                "Verify all structural changes are immutably logged"
            ])
        
        elif weakest.dimension == ResilienceDimension.ADAPTIVE_CAPACITY:
            recommendations.extend([
                "Extend baseline learning period",
                "Review z-score threshold calibration",
                "Implement more granular metric collection"
            ])
        
        elif weakest.dimension == ResilienceDimension.DEFENSE_EFFECTIVENESS:
            recommendations.extend([
                "Enhance detection algorithm sensitivity",
                "Review false positive mitigation strategies",
                "Improve incident response automation"
            ])
        
        elif weakest.dimension == ResilienceDimension.RECOVERY_CAPABILITY:
            recommendations.extend([
                "Test backup governance procedures",
                "Conduct recovery drill exercises",
                "Document and practice incident response playbooks"
            ])
        
        # Trend-based recommendations
        if index.trend == "deteriorating":
            recommendations.append(
                "URGENT: Resilience trend is negative. "
                "Investigate root causes immediately."
            )
        elif index.trend == "improving" and index.overall_score < 0.7:
            recommendations.append(
                "Positive trend detected but score still below target. "
                "Continue improvement efforts."
            )
        
        return recommendations
    
    # ============================================
    # HISTORICAL ANALYSIS
    # ============================================
    
    def get_historical_trend(self, days: int = 30) -> Dict[str, Any]:
        """
        Analyze resilience trend over time
        """
        cutoff = datetime.utcnow() - timedelta(days=days)
        recent_history = [h for h in self.index_history if h.timestamp > cutoff]
        
        if not recent_history:
            return {"error": "No historical data available"}
        
        scores = [h.overall_score for h in recent_history]
        
        return {
            "period_days": days,
            "samples": len(scores),
            "average_score": round(sum(scores) / len(scores), 2),
            "min_score": round(min(scores), 2),
            "max_score": round(max(scores), 2),
            "current_trend": recent_history[-1].trend if recent_history else "unknown",
            "score_history": [
                {"timestamp": h.timestamp.isoformat(), "score": h.overall_score}
                for h in recent_history
            ]
        }
    
    def compare_to_baseline(self, baseline_score: float) -> Dict[str, Any]:
        """
        Compare current resilience to baseline
        """
        if not self.index_history:
            return {"error": "No current data available"}
        
        current = self.index_history[-1].overall_score
        difference = current - baseline_score
        percent_change = (difference / baseline_score * 100) if baseline_score > 0 else 0
        
        return {
            "baseline_score": baseline_score,
            "current_score": current,
            "absolute_difference": round(difference, 2),
            "percent_change": round(percent_change, 1),
            "assessment": "improved" if difference > 0.05 else "degraded" if difference < -0.05 else "stable"
        }
