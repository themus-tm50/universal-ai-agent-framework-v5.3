"""
IGF v9.3 - Layer 3: Cross-Risk Fusion Model
Probabilistic meta-risk calculation with interaction terms
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
import math
import logging

logger = logging.getLogger(__name__)


@dataclass
class RiskComponent:
    """Individual risk component"""
    name: str
    value: float  # 0-1 scale
    weight: float
    category: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "value": self.value,
            "weight": self.weight,
            "category": self.category
        }


@dataclass
class CorrelationPattern:
    """Detected correlation between risk factors"""
    pattern_type: str
    risk_level: str
    evidence: str
    involved_factors: List[str]
    confidence: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_type": self.pattern_type,
            "risk_level": self.risk_level,
            "evidence": self.evidence,
            "involved_factors": self.involved_factors,
            "confidence": self.confidence
        }


@dataclass
class MetaRiskResult:
    """Result of meta-risk calculation"""
    meta_risk_score: float
    base_risk: float
    interaction_risk: float
    correlations: List[CorrelationPattern]
    components: List[RiskComponent]
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "meta_risk_score": self.meta_risk_score,
            "base_risk": self.base_risk,
            "interaction_risk": self.interaction_risk,
            "correlations": [c.to_dict() for c in self.correlations],
            "components": [c.to_dict() for c in self.components],
            "timestamp": self.timestamp.isoformat()
        }


class CrossRiskFusionModel:
    """
    Layer 3: Cross-Risk Fusion Model
    
    Calculates meta-risk using weighted fusion with interaction terms.
    Models systemic amplification when multiple risk factors co-occur.
    
    Meta_Risk = Σ(wi × xi) + w_interaction × interaction_terms
    """
    
    # Default weights for risk components
    DEFAULT_WEIGHTS = {
        "concentration_divergence": 0.25,
        "weight_volatility": 0.25,
        "entropy_velocity": 0.25,
        "authority_boundary_shift": 0.25
    }
    
    # Interaction weight
    INTERACTION_WEIGHT = 0.15
    
    def __init__(self, 
                 component_weights: Optional[Dict[str, float]] = None,
                 interaction_weight: float = 0.15):
        """
        Initialize cross-risk fusion model
        
        Args:
            component_weights: Custom weights for risk components
            interaction_weight: Weight for interaction terms
        """
        self.component_weights = component_weights or self.DEFAULT_WEIGHTS.copy()
        self.interaction_weight = interaction_weight
        
        # Validate weights sum to 1.0
        total = sum(self.component_weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(f"Component weights sum to {total}, normalizing")
            self.component_weights = {
                k: v / total for k, v in self.component_weights.items()
            }
    
    # ============================================
    # META-RISK CALCULATION
    # ============================================
    
    def calculate_meta_risk(self,
                           concentration_divergence: float,
                           weight_volatility: float,
                           entropy_velocity: float,
                           authority_boundary_shift: float) -> MetaRiskResult:
        """
        Calculate meta-risk using weighted fusion with interaction terms
        
        Meta_Risk = Σ(wi × xi) + w_interaction × interaction_terms
        
        Args:
            concentration_divergence: Authority concentration risk (0-1)
            weight_volatility: Policy weight volatility (0-1)
            entropy_velocity: Governance entropy rate (0-1)
            authority_boundary_shift: AI authority expansion (0-1)
            
        Returns:
            MetaRiskResult with composite score and breakdown
        """
        # Create risk components
        components = [
            RiskComponent(
                name="concentration_divergence",
                value=concentration_divergence,
                weight=self.component_weights["concentration_divergence"],
                category="structural"
            ),
            RiskComponent(
                name="weight_volatility",
                value=weight_volatility,
                weight=self.component_weights["weight_volatility"],
                category="structural"
            ),
            RiskComponent(
                name="entropy_velocity",
                value=entropy_velocity,
                weight=self.component_weights["entropy_velocity"],
                category="systemic"
            ),
            RiskComponent(
                name="authority_boundary_shift",
                value=authority_boundary_shift,
                weight=self.component_weights["authority_boundary_shift"],
                category="ai_boundary"
            )
        ]
        
        # Calculate base risk (weighted sum)
        base_risk = sum(c.value * c.weight for c in components)
        
        # Calculate interaction terms
        interaction_terms = self._calculate_interaction_terms(
            concentration_divergence,
            weight_volatility,
            entropy_velocity,
            authority_boundary_shift
        )
        
        # Average interaction terms
        avg_interaction = sum(interaction_terms.values()) / len(interaction_terms) if interaction_terms else 0
        
        # Combined meta-risk
        meta_risk = base_risk + (self.interaction_weight * avg_interaction)
        
        # Cap at 1.0
        meta_risk = min(1.0, meta_risk)
        
        # Detect correlations
        correlations = self._detect_correlations(
            concentration_divergence,
            weight_volatility,
            entropy_velocity,
            authority_boundary_shift
        )
        
        return MetaRiskResult(
            meta_risk_score=meta_risk,
            base_risk=base_risk,
            interaction_risk=avg_interaction,
            correlations=correlations,
            components=components,
            timestamp=datetime.utcnow()
        )
    
    def _calculate_interaction_terms(self,
                                    concentration: float,
                                    volatility: float,
                                    entropy: float,
                                    authority_shift: float) -> Dict[str, float]:
        """
        Calculate interaction terms between risk factors
        
        These model systemic amplification when risks co-occur.
        """
        interactions = {}
        
        # Concentration × Volatility: Concentrated power + unstable weights = high risk
        interactions["concentration_x_volatility"] = concentration * volatility
        
        # Entropy × Authority Shift: Decaying governance + AI expansion = void filling
        interactions["entropy_x_authority"] = entropy * authority_shift
        
        # Concentration × Entropy: Concentrated power + decay = capture risk
        interactions["concentration_x_entropy"] = concentration * entropy
        
        # Volatility × Authority Shift: Unstable weights + AI expansion = manipulation risk
        interactions["volatility_x_authority"] = volatility * authority_shift
        
        # Triple interaction: All structural risks together
        interactions["triple_structural"] = concentration * volatility * entropy
        
        return interactions
    
    # ============================================
    # CORRELATION DETECTION
    # ============================================
    
    def _detect_correlations(self,
                            concentration: float,
                            volatility: float,
                            entropy: float,
                            authority_shift: float) -> List[CorrelationPattern]:
        """
        Detect correlated structural distortion patterns
        
        Returns list of detected correlation patterns with risk levels.
        """
        correlations = []
        
        # Pattern 1: Concentration Manipulation
        # High concentration + high volatility = potential power grab
        if concentration > 0.6 and volatility > 0.3:
            correlations.append(CorrelationPattern(
                pattern_type="CONCENTRATION_MANIPULATION",
                risk_level="CRITICAL",
                evidence="High authority concentration combined with unstable policy weights",
                involved_factors=["concentration_divergence", "weight_volatility"],
                confidence=min(1.0, (concentration + volatility) / 2)
            ))
        
        # Pattern 2: Governance Void Filling
        # High entropy + AI expansion = AI filling governance gaps
        if entropy > 0.5 and authority_shift > 0.6:
            correlations.append(CorrelationPattern(
                pattern_type="GOVERNANCE_VOID_FILLING",
                risk_level="HIGH",
                evidence="AI authority expanding as governance structures decay",
                involved_factors=["entropy_velocity", "authority_boundary_shift"],
                confidence=min(1.0, (entropy + authority_shift) / 2)
            ))
        
        # Pattern 3: Structural Capture
        # Weight volatility + AI expansion = silent power transfer
        if volatility > 0.4 and authority_shift > 0.5:
            correlations.append(CorrelationPattern(
                pattern_type="STRUCTURAL_CAPTURE",
                risk_level="HIGH",
                evidence="Policy instability coinciding with AI authority growth",
                involved_factors=["weight_volatility", "authority_boundary_shift"],
                confidence=min(1.0, (volatility + authority_shift) / 2)
            ))
        
        # Pattern 4: Systemic Decay Cascade
        # All three structural indicators elevated = systemic risk
        if concentration > 0.5 and volatility > 0.4 and entropy > 0.4:
            correlations.append(CorrelationPattern(
                pattern_type="SYSTEMIC_DECAY_CASCADE",
                risk_level="CRITICAL",
                evidence="Multiple structural indicators showing simultaneous degradation",
                involved_factors=["concentration_divergence", "weight_volatility", "entropy_velocity"],
                confidence=min(1.0, (concentration + volatility + entropy) / 3)
            ))
        
        # Pattern 5: Authority Creep Acceleration
        # Moderate levels across all factors = early warning
        if (0.3 <= concentration <= 0.6 and 
            0.3 <= volatility <= 0.6 and 
            0.3 <= authority_shift <= 0.6):
            correlations.append(CorrelationPattern(
                pattern_type="AUTHORITY_CREEP_ACCELERATION",
                risk_level="MODERATE",
                evidence="Early-stage coordinated drift in multiple risk factors",
                involved_factors=["concentration_divergence", "weight_volatility", "authority_boundary_shift"],
                confidence=min(1.0, (concentration + volatility + authority_shift) / 3)
            ))
        
        return correlations
    
    # ============================================
    # RISK CLASSIFICATION
    # ============================================
    
    def classify_risk_level(self, meta_risk_score: float) -> str:
        """
        Classify meta-risk score into risk level
        
        Args:
            meta_risk_score: Composite risk score (0-1)
            
        Returns:
            Risk level string
        """
        if meta_risk_score >= 0.8:
            return "CRITICAL"
        elif meta_risk_score >= 0.6:
            return "HIGH"
        elif meta_risk_score >= 0.4:
            return "MODERATE"
        elif meta_risk_score >= 0.2:
            return "LOW"
        else:
            return "MINIMAL"
    
    def get_risk_recommendations(self, result: MetaRiskResult) -> List[str]:
        """
        Get recommendations based on risk analysis
        
        Args:
            result: MetaRiskResult from calculate_meta_risk
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Base recommendations on meta-risk score
        if result.meta_risk_score > 0.8:
            recommendations.append(
                "CRITICAL: Immediate governance review required. "
                "Consider emergency authority freeze and independent audit."
            )
        
        if result.meta_risk_score > 0.6:
            recommendations.append(
                "HIGH: Implement enhanced monitoring and increase review frequency. "
                "Prepare contingency plans."
            )
        
        # Specific recommendations based on correlations
        for corr in result.correlations:
            if corr.pattern_type == "CONCENTRATION_MANIPULATION":
                recommendations.append(
                    "Address authority concentration: Implement rotation requirements "
                    "and diversify decision-making bodies."
                )
            
            elif corr.pattern_type == "GOVERNANCE_VOID_FILLING":
                recommendations.append(
                    "Strengthen governance structures: Reduce entropy through "
                    "process reinforcement before AI fills gaps."
                )
            
            elif corr.pattern_type == "STRUCTURAL_CAPTURE":
                recommendations.append(
                    "Review AI authority boundaries: Ensure human oversight "
                    "mechanisms are functioning."
                )
            
            elif corr.pattern_type == "SYSTEMIC_DECAY_CASCADE":
                recommendations.append(
                    "EMERGENCY: Multiple structural failures detected. "
                    "Activate constitutional safeguards immediately."
                )
        
        # Component-specific recommendations
        for comp in result.components:
            if comp.name == "concentration_divergence" and comp.value > 0.7:
                recommendations.append(
                    "Authority too concentrated: Implement mandatory "
                    "decentralization measures."
                )
            elif comp.name == "entropy_velocity" and comp.value > 0.7:
                recommendations.append(
                    "Governance decay accelerating: Reinforce standard "
                    "procedures and reduce bypass rates."
                )
            elif comp.name == "authority_boundary_shift" and comp.value > 0.7:
                recommendations.append(
                    "AI expansion critical: Trigger human reassertion protocol."
                )
        
        return recommendations
    
    # ============================================
    # UTILITY METHODS
    # ============================================
    
    def update_weights(self, new_weights: Dict[str, float]):
        """
        Update component weights
        
        Args:
            new_weights: New weight dictionary
        """
        # Validate all required keys present
        required = set(self.DEFAULT_WEIGHTS.keys())
        provided = set(new_weights.keys())
        
        if not required.issubset(provided):
            missing = required - provided
            raise ValueError(f"Missing required weights: {missing}")
        
        # Validate and normalize
        total = sum(new_weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(f"New weights sum to {total}, normalizing")
            new_weights = {k: v / total for k, v in new_weights.items()}
        
        self.component_weights = new_weights
    
    def get_stability_assessment(self, 
                                  meta_risk_history: List[float],
                                  window_size: int = 7) -> Dict[str, Any]:
        """
        Assess stability trend from historical meta-risk scores
        
        Args:
            meta_risk_history: List of historical meta-risk scores
            window_size: Number of recent samples to analyze
            
        Returns:
            Stability assessment dictionary
        """
        if len(meta_risk_history) < 2:
            return {
                "status": "insufficient_data",
                "trend": "unknown",
                "volatility": 0.0
            }
        
        recent = meta_risk_history[-window_size:] if len(meta_risk_history) > window_size else meta_risk_history
        
        # Calculate trend
        if len(recent) >= 2:
            first_half = recent[:len(recent)//2]
            second_half = recent[len(recent)//2:]
            
            first_avg = sum(first_half) / len(first_half)
            second_avg = sum(second_half) / len(second_half)
            
            if second_avg > first_avg * 1.1:
                trend = "deteriorating"
            elif second_avg < first_avg * 0.9:
                trend = "improving"
            else:
                trend = "stable"
        else:
            trend = "stable"
        
        # Calculate volatility
        mean_val = sum(recent) / len(recent)
        variance = sum((x - mean_val) ** 2 for x in recent) / len(recent)
        volatility = math.sqrt(variance)
        
        # Determine status
        current = recent[-1]
        if current > 0.8 or (trend == "deteriorating" and current > 0.6):
            status = "critical"
        elif current > 0.6 or trend == "deteriorating":
            status = "unstable"
        elif current > 0.4:
            status = "caution"
        else:
            status = "stable"
        
        return {
            "status": status,
            "trend": trend,
            "current_risk": current,
            "volatility": volatility,
            "window_size": len(recent)
        }
