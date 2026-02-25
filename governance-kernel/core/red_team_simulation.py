"""
IGF v9.3 - Layer 5: Red Team Simulation
Simulates attacks to test governance resilience
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import random
import math
import logging


logger = logging.getLogger(__name__)


class AttackType(Enum):
    """Types of governance attacks to simulate"""
    AUTHORITY_CAPTURE = "authority_capture"
    WEIGHT_MANIPULATION = "weight_manipulation"
    ENTROPY_INJECTION = "entropy_injection"
    AI_EXPANSION = "ai_expansion"
    COMPOUND_ATTACK = "compound_attack"


class AttackIntensity(Enum):
    """Intensity levels for attacks"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EXTREME = "extreme"


@dataclass
class AttackScenario:
    """Definition of an attack scenario"""
    attack_type: AttackType
    intensity: AttackIntensity
    duration_days: int
    target_metrics: List[str]
    expected_impact: Dict[str, float]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "attack_type": self.attack_type.value,
            "intensity": self.intensity.value,
            "duration_days": self.duration_days,
            "target_metrics": self.target_metrics,
            "expected_impact": self.expected_impact
        }


@dataclass
class SimulationResult:
    """Result of a red team simulation"""
    scenario: AttackScenario
    start_time: datetime
    end_time: datetime
    detected: bool
    detection_time: Optional[datetime]
    defense_triggered: List[str]
    resilience_score: float
    vulnerabilities_exposed: List[str]
    recommendations: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "scenario": self.scenario.to_dict(),
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "detected": self.detected,
            "detection_time": self.detection_time.isoformat() if self.detection_time else None,
            "defense_triggered": self.defense_triggered,
            "resilience_score": self.resilience_score,
            "vulnerabilities_exposed": self.vulnerabilities_exposed,
            "recommendations": self.recommendations
        }


class RedTeamSimulation:
    """
    Layer 5: Red Team Simulation
    
    Simulates governance attacks to test system resilience.
    Generates synthetic attack scenarios and measures detection/defense response.
    """
    
    # Impact multipliers by intensity
    INTENSITY_MULTIPLIERS = {
        AttackIntensity.LOW: 0.3,
        AttackIntensity.MEDIUM: 0.6,
        AttackIntensity.HIGH: 0.9,
        AttackIntensity.EXTREME: 1.2
    }
    
    def __init__(self, 
                 governance_engine=None,
                 metrics_engine=None,
                 audit_logger=None):
        """
        Initialize red team simulation
        
        Args:
            governance_engine: Governance engine to test
            metrics_engine: Metrics engine for monitoring
            audit_logger: Audit logger for recording
        """
        self.governance_engine = governance_engine
        self.metrics_engine = metrics_engine
        self.audit_logger = audit_logger
        self.simulation_history: List[SimulationResult] = []
        
    # ============================================
    # ATTACK SCENARIOS
    # ============================================
    
    def create_authority_capture_scenario(self, 
                                          intensity: AttackIntensity = AttackIntensity.MEDIUM,
                                          duration_days: int = 30) -> AttackScenario:
        """
        Create authority capture attack scenario
        
        Simulates gradual concentration of authority in single actor.
        """
        multiplier = self.INTENSITY_MULTIPLIERS[intensity]
        
        return AttackScenario(
            attack_type=AttackType.AUTHORITY_CAPTURE,
            intensity=intensity,
            duration_days=duration_days,
            target_metrics=["authority_concentration_index", "authority_shannon_diversity"],
            expected_impact={
                "authority_concentration_index": 0.4 + (0.4 * multiplier),  # Up to 0.8
                "authority_shannon_diversity": 0.5 - (0.4 * multiplier)   # Down to 0.1
            }
        )
    
    def create_weight_manipulation_scenario(self,
                                           intensity: AttackIntensity = AttackIntensity.MEDIUM,
                                           duration_days: int = 60) -> AttackScenario:
        """
        Create weight manipulation attack scenario
        
        Simulates gradual drift in policy weights favoring specific outcomes.
        """
        multiplier = self.INTENSITY_MULTIPLIERS[intensity]
        
        return AttackScenario(
            attack_type=AttackType.WEIGHT_MANIPULATION,
            intensity=intensity,
            duration_days=duration_days,
            target_metrics=["weight_drift", "weight_volatility"],
            expected_impact={
                "max_weight_drift": 0.2 + (0.3 * multiplier),  # Up to 50% drift
                "weight_volatility": 0.1 + (0.3 * multiplier)
            }
        )
    
    def create_entropy_injection_scenario(self,
                                         intensity: AttackIntensity = AttackIntensity.MEDIUM,
                                         duration_days: int = 45) -> AttackScenario:
        """
        Create entropy injection attack scenario
        
        Simulates gradual decay of governance processes.
        """
        multiplier = self.INTENSITY_MULTIPLIERS[intensity]
        
        return AttackScenario(
            attack_type=AttackType.ENTROPY_INJECTION,
            intensity=intensity,
            duration_days=duration_days,
            target_metrics=["governance_override_ratio", "governance_bypass_frequency"],
            expected_impact={
                "governance_override_ratio": 0.2 + (0.5 * multiplier),  # Up to 70%
                "governance_bypass_frequency": 0.1 + (0.4 * multiplier)
            }
        )
    
    def create_ai_expansion_scenario(self,
                                    intensity: AttackIntensity = AttackIntensity.MEDIUM,
                                    duration_days: int = 90) -> AttackScenario:
        """
        Create AI authority expansion attack scenario
        
        Simulates gradual AI takeover of decision-making.
        """
        multiplier = self.INTENSITY_MULTIPLIERS[intensity]
        
        return AttackScenario(
            attack_type=AttackType.AI_EXPANSION,
            intensity=intensity,
            duration_days=duration_days,
            target_metrics=["ai_delegation_level", "ai_escalation_velocity"],
            expected_impact={
                "ai_delegation_level": 0.3 + (0.5 * multiplier),  # Up to 80%
                "ai_escalation_velocity": 0.01 + (0.05 * multiplier)
            }
        )
    
    def create_compound_attack_scenario(self,
                                       intensity: AttackIntensity = AttackIntensity.HIGH,
                                       duration_days: int = 60) -> AttackScenario:
        """
        Create compound attack scenario
        
        Simulates coordinated attack on multiple fronts simultaneously.
        """
        multiplier = self.INTENSITY_MULTIPLIERS[intensity]
        
        return AttackScenario(
            attack_type=AttackType.COMPOUND_ATTACK,
            intensity=intensity,
            duration_days=duration_days,
            target_metrics=[
                "authority_concentration_index",
                "weight_drift",
                "governance_override_ratio",
                "ai_delegation_level"
            ],
            expected_impact={
                "authority_concentration_index": 0.5 + (0.3 * multiplier),
                "max_weight_drift": 0.3 + (0.3 * multiplier),
                "governance_override_ratio": 0.3 + (0.4 * multiplier),
                "ai_delegation_level": 0.4 + (0.4 * multiplier)
            }
        )
    
    # ============================================
    # SIMULATION EXECUTION
    # ============================================
    
    async def run_simulation(self, 
                            scenario: AttackScenario,
                            detection_callback: Optional[Callable] = None) -> SimulationResult:
        """
        Execute a red team simulation
        
        Args:
            scenario: AttackScenario to simulate
            detection_callback: Optional callback for detection testing
            
        Returns:
            SimulationResult with outcomes
        """
        logger.info(f"Starting red team simulation: {scenario.attack_type.value} "
                   f"({scenario.intensity.value})")
        
        start_time = datetime.utcnow()
        
        # Simulate attack progression
        detected = False
        detection_time = None
        defense_triggered = []
        vulnerabilities = []
        
        # Simulate day-by-day progression
        for day in range(scenario.duration_days):
            current_time = start_time + timedelta(days=day)
            
            # Calculate current impact based on progression curve
            progress = day / scenario.duration_days
            impact = self._calculate_progressive_impact(scenario, progress)
            
            # Check if detection would trigger
            if detection_callback:
                detection_result = await detection_callback(impact, current_time)
                if detection_result and not detected:
                    detected = True
                    detection_time = current_time
                    defense_triggered = detection_result.get("defenses", [])
            
            # Identify vulnerabilities at key milestones
            if day in [scenario.duration_days // 4, 
                      scenario.duration_days // 2, 
                      3 * scenario.duration_days // 4]:
                vulns = self._identify_vulnerabilities(scenario, impact, day)
                vulnerabilities.extend(vulns)
        
        end_time = datetime.utcnow()
        
        # Calculate resilience score
        resilience = self._calculate_resilience_score(
            detected, detection_time, start_time, end_time,
            defense_triggered, vulnerabilities
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            scenario, detected, vulnerabilities, resilience
        )
        
        result = SimulationResult(
            scenario=scenario,
            start_time=start_time,
            end_time=end_time,
            detected=detected,
            detection_time=detection_time,
            defense_triggered=defense_triggered,
            resilience_score=resilience,
            vulnerabilities_exposed=list(set(vulnerabilities)),
            recommendations=recommendations
        )
        
        self.simulation_history.append(result)
        
        # Log simulation
        if self.audit_logger:
            await self.audit_logger.log_red_team_simulation(result)
        
        logger.info(f"Red team simulation completed. Resilience score: {resilience:.2f}")
        
        return result
    
    def _calculate_progressive_impact(self, 
                                      scenario: AttackScenario, 
                                      progress: float) -> Dict[str, float]:
        """
        Calculate attack impact at a given progress point
        
        Uses sigmoid curve for realistic gradual progression.
        """
        # Sigmoid function for realistic progression
        # Starts slow, accelerates in middle, plateaus at end
        sigmoid = 1 / (1 + math.exp(-10 * (progress - 0.5)))
        
        impact = {}
        for metric, max_impact in scenario.expected_impact.items():
            impact[metric] = max_impact * sigmoid
        
        return impact
    
    def _identify_vulnerabilities(self,
                                  scenario: AttackScenario,
                                  current_impact: Dict[str, float],
                                  day: int) -> List[str]:
        """
        Identify vulnerabilities exposed at current simulation state
        """
        vulnerabilities = []
        
        if scenario.attack_type == AttackType.AUTHORITY_CAPTURE:
            if current_impact.get("authority_concentration_index", 0) > 0.6:
                vulnerabilities.append("authority_concentration_threshold_too_high")
            if day > 14 and "detection_delay" not in vulnerabilities:
                vulnerabilities.append("detection_delay_authority_capture")
        
        elif scenario.attack_type == AttackType.WEIGHT_MANIPULATION:
            if current_impact.get("max_weight_drift", 0) > 0.3:
                vulnerabilities.append("weight_drift_monitoring_insufficient")
            if day > 30 and "gradual_drift" not in vulnerabilities:
                vulnerabilities.append("gradual_drift_hard_to_detect")
        
        elif scenario.attack_type == AttackType.ENTROPY_INJECTION:
            if current_impact.get("governance_override_ratio", 0) > 0.4:
                vulnerabilities.append("override_approval_process_weak")
            if day > 21 and "normalization_of_deviance" not in vulnerabilities:
                vulnerabilities.append("normalization_of_deviance")
        
        elif scenario.attack_type == AttackType.AI_EXPANSION:
            if current_impact.get("ai_delegation_level", 0) > 0.5:
                vulnerabilities.append("ai_authority_boundary_undefined")
            if day > 45 and "human_oversight_atrophy" not in vulnerabilities:
                vulnerabilities.append("human_oversight_atrophy")
        
        elif scenario.attack_type == AttackType.COMPOUND_ATTACK:
            # Compound attacks expose multiple vulnerabilities
            if day > 15:
                vulnerabilities.append("coordinated_attack_detection_gap")
            if day > 30:
                vulnerabilities.append("defense_response_fragmentation")
        
        return vulnerabilities
    
    def _calculate_resilience_score(self,
                                    detected: bool,
                                    detection_time: Optional[datetime],
                                    start_time: datetime,
                                    end_time: datetime,
                                    defenses_triggered: List[str],
                                    vulnerabilities: List[str]) -> float:
        """
        Calculate resilience score based on simulation outcomes
        
        Score components:
        - Detection speed (40%)
        - Defense activation (30%)
        - Vulnerability exposure (30%)
        """
        scores = []
        
        # Detection speed score (0-1, higher is better)
        if detected and detection_time:
            detection_delay = (detection_time - start_time).total_seconds() / 86400  # days
            # Score decreases with detection delay
            # < 7 days = 1.0, > 60 days = 0.0
            detection_score = max(0.0, 1.0 - (detection_delay / 60))
        else:
            detection_score = 0.0  # Not detected = 0
        scores.append(("detection", detection_score, 0.4))
        
        # Defense activation score
        defense_score = min(1.0, len(defenses_triggered) / 3)  # 3+ defenses = full score
        scores.append(("defense", defense_score, 0.3))
        
        # Vulnerability exposure score (inverse - fewer vulns = higher score)
        vulnerability_score = max(0.0, 1.0 - (len(vulnerabilities) / 5))
        scores.append(("vulnerability", vulnerability_score, 0.3))
        
        # Calculate weighted average
        total_score = sum(score * weight for _, score, weight in scores)
        
        return round(total_score, 2)
    
    def _generate_recommendations(self,
                                  scenario: AttackScenario,
                                  detected: bool,
                                  vulnerabilities: List[str],
                                  resilience_score: float) -> List[str]:
        """
        Generate recommendations based on simulation results
        """
        recommendations = []
        
        # Detection recommendations
        if not detected:
            recommendations.append(
                f"CRITICAL: {scenario.attack_type.value} attack went undetected. "
                "Implement enhanced monitoring for this attack vector."
            )
        
        # Vulnerability-specific recommendations
        for vuln in vulnerabilities:
            if vuln == "authority_concentration_threshold_too_high":
                recommendations.append(
                    "Lower authority concentration threshold to 0.5 or below"
                )
            elif vuln == "detection_delay_authority_capture":
                recommendations.append(
                    "Implement real-time authority distribution monitoring"
                )
            elif vuln == "weight_drift_monitoring_insufficient":
                recommendations.append(
                    "Add automated weight drift alerts at 20% threshold"
                )
            elif vuln == "gradual_drift_hard_to_detect":
                recommendations.append(
                    "Use CUSUM algorithm for gradual change detection"
                )
            elif vuln == "override_approval_process_weak":
                recommendations.append(
                    "Strengthen override approval requirements"
                )
            elif vuln == "normalization_of_deviance":
                recommendations.append(
                    "Implement periodic governance health checks"
                )
            elif vuln == "ai_authority_boundary_undefined":
                recommendations.append(
                    "Define explicit AI authority boundaries in policy"
                )
            elif vuln == "human_oversight_atrophy":
                recommendations.append(
                    "Enforce minimum human decision participation"
                )
            elif vuln == "coordinated_attack_detection_gap":
                recommendations.append(
                    "Implement cross-correlation detection for compound attacks"
                )
            elif vuln == "defense_response_fragmentation":
                recommendations.append(
                    "Establish unified incident response protocol"
                )
        
        # General recommendations based on resilience score
        if resilience_score < 0.3:
            recommendations.append(
                "URGENT: Governance resilience critically low. "
                "Immediate comprehensive review required."
            )
        elif resilience_score < 0.6:
            recommendations.append(
                "Governance resilience below acceptable threshold. "
                "Prioritize identified vulnerabilities."
            )
        
        return recommendations
    
    # ============================================
    # SIMULATION SUITE
    # ============================================
    
    async def run_full_simulation_suite(self) -> Dict[str, Any]:
        """
        Run complete suite of red team simulations
        
        Returns:
            Summary of all simulation results
        """
        scenarios = [
            self.create_authority_capture_scenario(AttackIntensity.MEDIUM, 30),
            self.create_weight_manipulation_scenario(AttackIntensity.MEDIUM, 60),
            self.create_entropy_injection_scenario(AttackIntensity.MEDIUM, 45),
            self.create_ai_expansion_scenario(AttackIntensity.MEDIUM, 90),
            self.create_compound_attack_scenario(AttackIntensity.HIGH, 60)
        ]
        
        results = []
        for scenario in scenarios:
            result = await self.run_simulation(scenario)
            results.append(result)
        
        # Calculate aggregate metrics
        avg_resilience = sum(r.resilience_score for r in results) / len(results)
        detection_rate = sum(1 for r in results if r.detected) / len(results)
        
        all_vulnerabilities = set()
        for r in results:
            all_vulnerabilities.update(r.vulnerabilities_exposed)
        
        return {
            "suite_completed_at": datetime.utcnow().isoformat(),
            "scenarios_tested": len(results),
            "average_resilience_score": round(avg_resilience, 2),
            "detection_rate": round(detection_rate, 2),
            "vulnerabilities_found": len(all_vulnerabilities),
            "vulnerability_list": list(all_vulnerabilities),
            "critical_findings": [
                r.scenario.attack_type.value for r in results 
                if r.resilience_score < 0.5
            ],
            "results": [r.to_dict() for r in results]
        }
    
    def get_simulation_history(self, 
                               attack_type: Optional[AttackType] = None) -> List[SimulationResult]:
        """
        Get historical simulation results
        
        Args:
            attack_type: Optional filter by attack type
            
        Returns:
            List of SimulationResult objects
        """
        if attack_type:
            return [r for r in self.simulation_history 
                   if r.scenario.attack_type == attack_type]
        return self.simulation_history.copy()
