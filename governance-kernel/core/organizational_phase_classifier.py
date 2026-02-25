"""
IGF v9.3 - Layer 4: Organizational Phase Classifier
Adjusts sensitivity by phase (STABLE/GROWTH/CRISIS/TRANSITION/EXTERNAL_SHOCK)
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class OrganizationalPhase(Enum):
    """Organizational phases for governance sensitivity adjustment"""
    STABLE = "STABLE"
    GROWTH = "GROWTH"
    CRISIS = "CRISIS"
    TRANSITION = "TRANSITION"
    EXTERNAL_SHOCK = "EXTERNAL_SHOCK"


@dataclass
class PhaseIndicators:
    """Indicators used for phase classification"""
    override_rate: float
    decision_velocity: float
    emergency_frequency: float
    external_indicators: List[str]
    market_volatility: Optional[float] = None
    organizational_changes: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "override_rate": self.override_rate,
            "decision_velocity": self.decision_velocity,
            "emergency_frequency": self.emergency_frequency,
            "external_indicators": self.external_indicators,
            "market_volatility": self.market_volatility,
            "organizational_changes": self.organizational_changes
        }


@dataclass
class PhaseClassification:
    """Result of phase classification"""
    current_phase: OrganizationalPhase
    confidence: float
    indicators: PhaseIndicators
    recommended_sensitivity_modifier: float
    phase_duration_estimate: Optional[timedelta] = None
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "current_phase": self.current_phase.value,
            "confidence": self.confidence,
            "indicators": self.indicators.to_dict(),
            "recommended_sensitivity_modifier": self.recommended_sensitivity_modifier,
            "phase_duration_estimate_days": (
                self.phase_duration_estimate.days if self.phase_duration_estimate else None
            ),
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


class OrganizationalPhaseClassifier:
    """
    Layer 4: Organizational Phase Classifier
    
    Detects organizational phase and adjusts governance sensitivity accordingly.
    Different phases require different tolerance levels for governance deviations.
    
    Phase sensitivity modifiers:
    - STABLE: Normal sensitivity (1.0x)
    - GROWTH: Increased tolerance for rapid decisions (1.2x)
    - CRISIS: High tolerance for emergency measures (1.5x)
    - TRANSITION: Reduced tolerance during change (0.8x)
    - EXTERNAL_SHOCK: Moderate increase for external events (1.3x)
    """
    
    # Phase detection thresholds
    THRESHOLDS = {
        "override_rate": {
            "crisis": 0.5,      # >50% overrides = crisis
            "elevated": 0.3,    # >30% overrides = elevated
            "normal": 0.15      # <15% overrides = normal
        },
        "decision_velocity": {
            "high": 2.0,        # 2x normal speed = high velocity
            "low": 0.5          # 0.5x normal speed = low velocity
        },
        "emergency_frequency": {
            "high": 0.1,        # >10% emergency decisions
            "elevated": 0.05    # >5% emergency decisions
        }
    }
    
    # Sensitivity modifiers by phase
    SENSITIVITY_MODIFIERS = {
        OrganizationalPhase.STABLE: 1.0,
        OrganizationalPhase.GROWTH: 1.2,
        OrganizationalPhase.CRISIS: 1.5,
        OrganizationalPhase.TRANSITION: 0.8,
        OrganizationalPhase.EXTERNAL_SHOCK: 1.3
    }
    
    def __init__(self, 
                 baseline_velocity: float = 1.0,
                 history_window_days: int = 30):
        """
        Initialize phase classifier
        
        Args:
            baseline_velocity: Baseline decision velocity (decisions per day)
            history_window_days: Window for historical comparison
        """
        self.baseline_velocity = baseline_velocity
        self.history_window_days = history_window_days
        self.phase_history: List[PhaseClassification] = []
        
    # ============================================
    # PHASE CLASSIFICATION
    # ============================================
    
    def classify_phase(self, indicators: PhaseIndicators) -> PhaseClassification:
        """
        Classify current organizational phase based on indicators
        
        Args:
            indicators: PhaseIndicators with current metrics
            
        Returns:
            PhaseClassification with detected phase and recommendations
        """
        # Priority 1: External shock indicators
        if indicators.external_indicators:
            phase = OrganizationalPhase.EXTERNAL_SHOCK
            confidence = self._calculate_external_shock_confidence(indicators)
            duration_estimate = timedelta(days=14)  # Typically 2 weeks
            return PhaseClassification(
                current_phase=phase,
                confidence=confidence,
                indicators=indicators,
                recommended_sensitivity_modifier=self.SENSITIVITY_MODIFIERS[phase],
                phase_duration_estimate=duration_estimate
            )
        
        # Priority 2: Crisis detection
        if self._is_crisis(indicators):
            phase = OrganizationalPhase.CRISIS
            confidence = self._calculate_crisis_confidence(indicators)
            duration_estimate = self._estimate_crisis_duration(indicators)
            return PhaseClassification(
                current_phase=phase,
                confidence=confidence,
                indicators=indicators,
                recommended_sensitivity_modifier=self.SENSITIVITY_MODIFIERS[phase],
                phase_duration_estimate=duration_estimate
            )
        
        # Priority 3: Growth detection
        if self._is_growth(indicators):
            phase = OrganizationalPhase.GROWTH
            confidence = self._calculate_growth_confidence(indicators)
            duration_estimate = timedelta(days=90)  # Typically 3 months
            return PhaseClassification(
                current_phase=phase,
                confidence=confidence,
                indicators=indicators,
                recommended_sensitivity_modifier=self.SENSITIVITY_MODIFIERS[phase],
                phase_duration_estimate=duration_estimate
            )
        
        # Priority 4: Transition detection
        if self._is_transition(indicators):
            phase = OrganizationalPhase.TRANSITION
            confidence = self._calculate_transition_confidence(indicators)
            duration_estimate = timedelta(days=60)  # Typically 2 months
            return PhaseClassification(
                current_phase=phase,
                confidence=confidence,
                indicators=indicators,
                recommended_sensitivity_modifier=self.SENSITIVITY_MODIFIERS[phase],
                phase_duration_estimate=duration_estimate
            )
        
        # Default: Stable
        phase = OrganizationalPhase.STABLE
        return PhaseClassification(
            current_phase=phase,
            confidence=0.9,  # High confidence in stable state
            indicators=indicators,
            recommended_sensitivity_modifier=self.SENSITIVITY_MODIFIERS[phase],
            phase_duration_estimate=None  # Indefinite
        )
    
    def _is_crisis(self, indicators: PhaseIndicators) -> bool:
        """Check if indicators suggest crisis phase"""
        return (
            indicators.override_rate > self.THRESHOLDS["override_rate"]["crisis"] or
            indicators.emergency_frequency > self.THRESHOLDS["emergency_frequency"]["high"]
        )
    
    def _is_growth(self, indicators: PhaseIndicators) -> bool:
        """Check if indicators suggest growth phase"""
        velocity_ratio = indicators.decision_velocity / self.baseline_velocity
        return (
            velocity_ratio > self.THRESHOLDS["decision_velocity"]["high"] and
            indicators.override_rate < self.THRESHOLDS["override_rate"]["elevated"]
        )
    
    def _is_transition(self, indicators: PhaseIndicators) -> bool:
        """Check if indicators suggest transition phase"""
        velocity_ratio = indicators.decision_velocity / self.baseline_velocity
        return (
            velocity_ratio < self.THRESHOLDS["decision_velocity"]["low"] or
            (indicators.organizational_changes is not None and indicators.organizational_changes > 3)
        )
    
    # ============================================
    # CONFIDENCE CALCULATIONS
    # ============================================
    
    def _calculate_crisis_confidence(self, indicators: PhaseIndicators) -> float:
        """Calculate confidence level for crisis classification"""
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on severity
        if indicators.override_rate > 0.7:
            confidence += 0.3
        elif indicators.override_rate > 0.5:
            confidence += 0.2
        
        if indicators.emergency_frequency > 0.15:
            confidence += 0.2
        elif indicators.emergency_frequency > 0.1:
            confidence += 0.1
        
        # Decrease confidence if some indicators are normal
        if indicators.decision_velocity < self.baseline_velocity * 0.5:
            confidence -= 0.1  # Low velocity is unusual for crisis
        
        return max(0.0, min(1.0, confidence))
    
    def _calculate_growth_confidence(self, indicators: PhaseIndicators) -> float:
        """Calculate confidence level for growth classification"""
        confidence = 0.6  # Base confidence
        
        velocity_ratio = indicators.decision_velocity / self.baseline_velocity
        
        # Increase confidence with higher velocity
        if velocity_ratio > 3.0:
            confidence += 0.3
        elif velocity_ratio > 2.0:
            confidence += 0.2
        
        # Decrease confidence if override rate is high (suggests crisis, not growth)
        if indicators.override_rate > 0.3:
            confidence -= 0.3
        
        # Increase confidence if low emergency frequency
        if indicators.emergency_frequency < 0.02:
            confidence += 0.1
        
        return max(0.0, min(1.0, confidence))
    
    def _calculate_transition_confidence(self, indicators: PhaseIndicators) -> float:
        """Calculate confidence level for transition classification"""
        confidence = 0.5  # Base confidence
        
        velocity_ratio = indicators.decision_velocity / self.baseline_velocity
        
        # Low velocity suggests transition
        if velocity_ratio < 0.3:
            confidence += 0.3
        elif velocity_ratio < 0.5:
            confidence += 0.2
        
        # Organizational changes support transition
        if indicators.organizational_changes is not None:
            if indicators.organizational_changes > 5:
                confidence += 0.3
            elif indicators.organizational_changes > 3:
                confidence += 0.2
        
        return max(0.0, min(1.0, confidence))
    
    def _calculate_external_shock_confidence(self, indicators: PhaseIndicators) -> float:
        """Calculate confidence level for external shock classification"""
        confidence = 0.7  # Base confidence (external indicators are strong signals)
        
        # More external indicators = higher confidence
        num_indicators = len(indicators.external_indicators)
        if num_indicators >= 3:
            confidence += 0.2
        elif num_indicators >= 2:
            confidence += 0.1
        
        # Market volatility supports external shock
        if indicators.market_volatility is not None:
            if indicators.market_volatility > 0.3:  # 30% volatility
                confidence += 0.1
        
        return max(0.0, min(1.0, confidence))
    
    # ============================================
    # DURATION ESTIMATES
    # ============================================
    
    def _estimate_crisis_duration(self, indicators: PhaseIndicators) -> timedelta:
        """Estimate how long crisis phase might last"""
        base_days = 14  # Base: 2 weeks
        
        # Extend if severe
        if indicators.override_rate > 0.7:
            base_days += 14
        elif indicators.override_rate > 0.5:
            base_days += 7
        
        if indicators.emergency_frequency > 0.15:
            base_days += 7
        
        return timedelta(days=min(base_days, 60))  # Cap at 60 days
    
    # ============================================
    # SENSITIVITY ADJUSTMENT
    # ============================================
    
    def adjust_threshold(self, 
                        base_threshold: float,
                        phase: OrganizationalPhase) -> float:
        """
        Adjust threshold based on organizational phase
        
        Args:
            base_threshold: Base threshold value
            phase: Current organizational phase
            
        Returns:
            Adjusted threshold
        """
        modifier = self.SENSITIVITY_MODIFIERS.get(phase, 1.0)
        return base_threshold * modifier
    
    def get_phase_specific_recommendations(self, 
                                          classification: PhaseClassification) -> List[str]:
        """
        Get governance recommendations specific to current phase
        
        Args:
            classification: PhaseClassification result
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        phase = classification.current_phase
        
        if phase == OrganizationalPhase.STABLE:
            recommendations.extend([
                "Maintain standard governance monitoring",
                "Focus on preventive measures",
                "Regular quarterly reviews sufficient"
            ])
        
        elif phase == OrganizationalPhase.GROWTH:
            recommendations.extend([
                "Increase monitoring frequency to bi-weekly",
                "Watch for authority concentration in rapid expansion",
                "Ensure governance scales with organization",
                "Monitor for process bypasses due to speed pressure"
            ])
        
        elif phase == OrganizationalPhase.CRISIS:
            recommendations.extend([
                "Activate emergency governance protocols",
                "Daily monitoring of all risk indicators",
                "Prepare for post-crisis governance review",
                "Document all emergency decisions for audit",
                "Ensure emergency authority auto-expiry is enforced"
            ])
        
        elif phase == OrganizationalPhase.TRANSITION:
            recommendations.extend([
                "Enhanced monitoring during change period",
                "Watch for governance gaps during handovers",
                "Maintain continuity of critical oversight",
                "Accelerate onboarding of new authorities"
            ])
        
        elif phase == OrganizationalPhase.EXTERNAL_SHOCK:
            recommendations.extend([
                "Monitor for opportunistic authority grabs",
                "Ensure external pressure doesn't bypass governance",
                "Document rationale for all emergency measures",
                "Plan for return to normal phase"
            ])
        
        return recommendations
    
    # ============================================
    # PHASE HISTORY TRACKING
    # ============================================
    
    def record_classification(self, classification: PhaseClassification):
        """Record phase classification to history"""
        self.phase_history.append(classification)
        
        # Keep only last 90 days
        cutoff = datetime.utcnow() - timedelta(days=90)
        self.phase_history = [
            h for h in self.phase_history 
            if h.timestamp and h.timestamp > cutoff
        ]
    
    def get_phase_trend(self, window_days: int = 30) -> Dict[str, Any]:
        """
        Analyze phase trends over time
        
        Args:
            window_days: Analysis window in days
            
        Returns:
            Phase trend analysis
        """
        cutoff = datetime.utcnow() - timedelta(days=window_days)
        recent_history = [h for h in self.phase_history if h.timestamp and h.timestamp > cutoff]
        
        if not recent_history:
            return {
                "trend": "unknown",
                "phase_stability": 0.0,
                "most_common_phase": None
            }
        
        # Count phase occurrences
        phase_counts = {}
        for h in recent_history:
            phase = h.current_phase
            phase_counts[phase] = phase_counts.get(phase, 0) + 1
        
        most_common = max(phase_counts.items(), key=lambda x: x[1])[0]

        stability = phase_counts[most_common] / len(recent_history)
        
        # Determine trend
        if len(recent_history) >= 3:
            recent_phases = [h.current_phase for h in recent_history[-5:]]
            
            # Check for escalation
            crisis_count = sum(1 for p in recent_phases if p == OrganizationalPhase.CRISIS)
            if crisis_count >= 2:
                trend = "escalating_to_crisis"
            elif most_common == OrganizationalPhase.STABLE and stability > 0.7:
                trend = "stable"
            elif most_common == OrganizationalPhase.GROWTH:
                trend = "growth_phase"
            else:
                trend = "volatile"
        else:
            trend = "insufficient_data"
        
        return {
            "trend": trend,
            "phase_stability": stability,
            "most_common_phase": most_common.value,
            "phase_distribution": {p.value: c for p, c in phase_counts.items()},
            "samples_analyzed": len(recent_history)
        }
    
    def detect_phase_transition_risk(self) -> Optional[str]:
        """
        Detect if organization is at risk of phase transition
        
        Returns:
            Risk description if transition risk detected, None otherwise
        """
        if len(self.phase_history) < 5:
            return None
        
        recent = self.phase_history[-5:]
        phases = [h.current_phase for h in recent]
        
        # Check for rapid oscillation (unstable)
        unique_phases = len(set(phases))
        if unique_phases >= 4:
            return "Rapid phase oscillation detected - organization may be unstable"
        
        # Check for progression toward crisis
        if phases[-1] == OrganizationalPhase.CRISIS:
            if phases[-2] != OrganizationalPhase.CRISIS:
                return "Organization has entered crisis phase - immediate attention required"
        
        # Check for prolonged crisis
        crisis_duration = sum(
            1 for h in recent 
            if h.current_phase == OrganizationalPhase.CRISIS
        )
        if crisis_duration >= 4:
            return "Prolonged crisis phase - governance may be failing"
        
        return None
