"""
IGF v9.3 API Router
Institutional Governance Framework API Endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from enum import Enum

# Import IGF core modules
from governance_kernel.core.constitutional_invariants import (
    ConstitutionalInvariants, InvariantType, ViolationSeverity
)
from governance_kernel.core.structural_metrics_engine import (
    StructuralMetricsEngine, MetricCategory
)
from governance_kernel.core.adaptive_baseline_engine import (
    AdaptiveBaselineEngine, BaselineStats
)
from governance_kernel.core.cross_risk_fusion_model import (
    CrossRiskFusionModel, MetaRiskResult
)
from governance_kernel.core.organizational_phase_classifier import (
    OrganizationalPhaseClassifier, OrganizationalPhase, PhaseIndicators
)
from governance_kernel.core.red_team_simulation import (
    RedTeamSimulation, AttackType, AttackIntensity, AttackScenario
)
from governance_kernel.core.governance_resilience_index import (
    GovernanceResilienceIndex, ResilienceDimension, ResilienceIndex
)

router = APIRouter(prefix="/igf", tags=["IGF v9.3"])


# ============================================
# PYDANTIC MODELS
# ============================================

class InvariantCheckRequest(BaseModel):
    authority_shares: Dict[str, float] = Field(..., description="Authority distribution")
    ai_delegation_ratio: float = Field(..., ge=0, le=1)
    emergency_duration_days: int = Field(..., ge=0)
    human_decision_ratio: float = Field(..., ge=0, le=1)
    weight_deltas: Dict[str, float] = Field(default_factory=dict)
    governance_entropy: float = Field(..., ge=0, le=1)
    ai_escalation_rate: float = Field(..., ge=0)


class InvariantCheckResponse(BaseModel):
    all_passed: bool
    violations: List[Dict[str, Any]]
    timestamp: str


class MetricCalculationRequest(BaseModel):
    category: str = Field(..., description="CONCENTRATION, VOLATILITY, ENTROPY, AI_BOUNDARY")
    authority_distribution: Optional[Dict[str, float]] = None
    weight_history: Optional[List[float]] = None
    decision_outcomes: Optional[List[str]] = None
    ai_decisions: Optional[List[Dict]] = None
    human_decisions: Optional[List[Dict]] = None


class BaselineUpdateRequest(BaseModel):
    metric_name: str
    new_value: float


class ZScoreCheckRequest(BaseModel):
    metric_name: str
    current_value: float
    context: Optional[Dict] = None


class PhaseClassificationRequest(BaseModel):
    override_rate: float = Field(..., ge=0, le=1)
    decision_velocity: float = Field(..., gt=0)
    emergency_frequency: float = Field(..., ge=0, le=1)
    external_indicators: List[str] = Field(default_factory=list)
    market_volatility: Optional[float] = None
    organizational_changes: Optional[int] = None


class AttackSimulationRequest(BaseModel):
    attack_type: str = Field(..., description="authority_capture, weight_manipulation, entropy_injection, ai_expansion, compound_attack")
    intensity: str = Field(default="medium", description="low, medium, high, extreme")
    duration_days: int = Field(default=30, ge=1, le=365)


class ResilienceIndexRequest(BaseModel):
    # Structural stability
    constitutional_violations: int = Field(default=0, ge=0)
    invariant_checks: List[Dict] = Field(default_factory=list)
    authority_distribution: Dict[str, float] = Field(default_factory=dict)
    
    # Adaptive capacity
    baseline_established: bool = Field(default=False)
    z_score_variance: float = Field(default=1.0, ge=0)
    trend_stability: float = Field(default=0.7, ge=0, le=1)
    
    # Defense effectiveness
    detection_rate: float = Field(default=0.0, ge=0, le=1)
    false_positive_rate: float = Field(default=0.0, ge=0, le=1)
    response_time_hours: float = Field(default=48.0, ge=0)
    defenses_available: int = Field(default=0, ge=0)
    defenses_triggered: int = Field(default=0, ge=0)
    
    # Recovery capability
    mean_time_to_recovery: float = Field(default=48.0, ge=0)
    recovery_success_rate: float = Field(default=0.0, ge=0, le=1)
    backup_systems_available: bool = Field(default=False)
    incident_post_mortems_completed: int = Field(default=0, ge=0)
    total_incidents: int = Field(default=0, ge=0)


# ============================================
# API ENDPOINTS - LAYER 0: CONSTITUTIONAL INVARIANTS
# ============================================

@router.post("/invariants/check", response_model=InvariantCheckResponse)
async def check_constitutional_invariants(request: InvariantCheckRequest):
    """
    Layer 0: Check all constitutional invariants
    
    Validates governance state against immutable constraints.
    """
    invariants = ConstitutionalInvariants()
    
    results = invariants.check_all_invariants(
        authority_shares=request.authority_shares,
        ai_delegation_ratio=request.ai_delegation_ratio,
        emergency_duration_days=request.emergency_duration_days,
        human_decision_ratio=request.human_decision_ratio,
        weight_deltas=request.weight_deltas,
        governance_entropy=request.governance_entropy,
        ai_escalation_rate=request.ai_escalation_rate
    )
    
    violations = [r.to_dict() for r in results if not r.passed]
    
    return {
        "all_passed": len(violations) == 0,
        "violations": violations,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/invariants/list")
async def list_constitutional_invariants():
    """List all defined constitutional invariants"""
    invariants = ConstitutionalInvariants()
    
    return {
        "invariants": [
            {
                "name": name,
                "type": inv.invariant_type.value,
                "description": inv.description,
                "threshold": inv.threshold_value,
                "unit": inv.threshold_unit
            }
            for name, inv in invariants.invariants.items()
        ],
        "count": len(invariants.invariants)
    }


# ============================================
# API ENDPOINTS - LAYER 1: STRUCTURAL METRICS
# ============================================

@router.post("/metrics/calculate")
async def calculate_structural_metric(request: MetricCalculationRequest):
    """
    Layer 1: Calculate structural metrics
    
    Measures concentration, volatility, entropy, and AI boundary metrics.
    """
    engine = StructuralMetricsEngine()
    
    category = MetricCategory[request.category.upper()]
    
    if category == MetricCategory.CONCENTRATION and request.authority_distribution:
        result = engine.calculate_authority_concentration(request.authority_distribution)
    elif category == MetricCategory.VOLATILITY and request.weight_history:
        result = engine.calculate_weight_volatility(request.weight_history)
    elif category == MetricCategory.ENTROPY and request.decision_outcomes:
        result = engine.calculate_governance_entropy(request.decision_outcomes)
    elif category == MetricCategory.AI_BOUNDARY and request.ai_decisions and request.human_decisions:
        result = engine.calculate_ai_boundary_integrity(
            request.ai_decisions, request.human_decisions
        )
    else:
        raise HTTPException(status_code=400, detail="Invalid parameters for metric category")
    
    return result.to_dict()


@router.get("/metrics/summary")
async def get_metrics_summary():
    """Get summary of all metric categories"""
    return {
        "categories": [c.value for c in MetricCategory],
        "descriptions": {
            "CONCENTRATION": "Authority distribution concentration (Gini, Shannon)",
            "VOLATILITY": "Policy weight stability over time",
            "ENTROPY": "Governance process predictability",
            "AI_BOUNDARY": "AI authority boundary integrity"
        }
    }


# ============================================
# API ENDPOINTS - LAYER 2: ADAPTIVE BASELINE
# ============================================

@router.post("/baseline/update")
async def update_adaptive_baseline(request: BaselineUpdateRequest):
    """
    Layer 2: Update adaptive baseline with new observation
    
    Learns from institutional history to establish normal ranges.
    """
    engine = AdaptiveBaselineEngine()
    
    stats = engine.update_baseline(request.metric_name, request.new_value)
    
    return {
        "metric": request.metric_name,
        "baseline_established": stats.is_established,
        "statistics": stats.to_dict() if stats else None,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/baseline/check")
async def check_z_score(request: ZScoreCheckRequest):
    """
    Check if current value exceeds adaptive threshold
    """
    engine = AdaptiveBaselineEngine()
    
    # First ensure baseline exists
    if request.metric_name not in engine.baselines:
        raise HTTPException(
            status_code=400, 
            detail=f"No baseline established for {request.metric_name}. "
                   f"Submit at least {engine.min_samples} observations first."
        )
    
    result = engine.check_threshold(
        request.metric_name, 
        request.current_value,
        request.context
    )
    
    return result.to_dict()


@router.get("/baseline/{metric_name}")
async def get_baseline_stats(metric_name: str):
    """Get current baseline statistics for a metric"""
    engine = AdaptiveBaselineEngine()
    
    if metric_name not in engine.baselines:
        raise HTTPException(status_code=404, detail=f"Baseline not found for {metric_name}")
    
    return engine.baselines[metric_name].to_dict()


# ============================================
# API ENDPOINTS - LAYER 3: CROSS-RISK FUSION
# ============================================

@router.post("/risk/fusion")
async def calculate_cross_risk_fusion(risk_inputs: Dict[str, Dict[str, float]]):
    """
    Layer 3: Calculate cross-risk fusion score
    
    Combines multiple risk dimensions with interaction terms.
    """
    model = CrossRiskFusionModel()
    
    # Parse inputs
    dimensions = {}
    for name, data in risk_inputs.items():
        dimensions[name] = {
            "raw_score": data.get("raw_score", 0.0),
            "normalized_score": data.get("normalized_score", 0.0),
            "weight": data.get("weight", 0.25),
            "threshold": data.get("threshold", 0.7)
        }
    
    result = model.calculate_meta_risk(dimensions)
    
    return result.to_dict()


@router.get("/risk/levels")
async def get_risk_level_thresholds():
    """Get risk level classification thresholds"""
    return {
        "LOW": {"max_score": 0.3, "description": "Minimal risk"},
        "MODERATE": {"max_score": 0.5, "description": "Elevated attention"},
        "ELEVATED": {"max_score": 0.7, "description": "Active monitoring"},
        "HIGH": {"max_score": 0.85, "description": "Intervention required"},
        "CRITICAL": {"max_score": 1.0, "description": "Immediate action"}
    }


# ============================================
# API ENDPOINTS - LAYER 4: ORGANIZATIONAL PHASE
# ============================================

@router.post("/phase/classify")
async def classify_organizational_phase(request: PhaseClassificationRequest):
    """
    Layer 4: Classify organizational phase
    
    Detects STABLE, GROWTH, CRISIS, TRANSITION, or EXTERNAL_SHOCK phases.
    """
    classifier = OrganizationalPhaseClassifier()
    
    indicators = PhaseIndicators(
        override_rate=request.override_rate,
        decision_velocity=request.decision_velocity,
        emergency_frequency=request.emergency_frequency,
        external_indicators=request.external_indicators,
        market_volatility=request.market_volatility,
        organizational_changes=request.organizational_changes
    )
    
    classification = classifier.classify_phase(indicators)
    
    # Record for history
    classifier.record_classification(classification)
    
    # Get recommendations
    recommendations = classifier.get_phase_specific_recommendations(classification)
    
    return {
        "classification": classification.to_dict(),
        "recommendations": recommendations,
        "trend_analysis": classifier.get_phase_trend()
    }


@router.get("/phase/history")
async def get_phase_history(days: int = Query(default=30, ge=1, le=365)):
    """Get historical phase classifications"""
    classifier = OrganizationalPhaseClassifier()
    
    return classifier.get_phase_trend(days)


# ============================================
# API ENDPOINTS - LAYER 5: RED TEAM SIMULATION
# ============================================

@router.post("/redteam/simulate")
async def run_red_team_simulation(request: AttackSimulationRequest):
    """
    Layer 5: Run red team simulation
    
    Simulates governance attacks to test resilience.
    """
    simulator = RedTeamSimulation()
    
    # Map request to scenario
    attack_type = AttackType[request.attack_type.upper()]
    intensity = AttackIntensity[request.intensity.upper()]
    
    scenario_creators = {
        AttackType.AUTHORITY_CAPTURE: simulator.create_authority_capture_scenario,
        AttackType.WEIGHT_MANIPULATION: simulator.create_weight_manipulation_scenario,
        AttackType.ENTROPY_INJECTION: simulator.create_entropy_injection_scenario,
        AttackType.AI_EXPANSION: simulator.create_ai_expansion_scenario,
        AttackType.COMPOUND_ATTACK: simulator.create_compound_attack_scenario
    }
    
    scenario = scenario_creators[attack_type](intensity, request.duration_days)
    
    # Run simulation (async)
    result = await simulator.run_simulation(scenario)
    
    return result.to_dict()


@router.get("/redteam/suite")
async def run_full_simulation_suite():
    """Run complete red team simulation suite"""
    simulator = RedTeamSimulation()
    
    results = await simulator.run_full_simulation_suite()
    
    return results


@router.get("/redteam/history")
async def get_simulation_history(
    attack_type: Optional[str] = None,
    limit: int = Query(default=10, ge=1, le=100)
):
    """Get historical simulation results"""
    simulator = RedTeamSimulation()
    
    atype = AttackType[attack_type.upper()] if attack_type else None
    history = simulator.get_simulation_history(atype)
    
    return {
        "count": len(history),
        "results": [r.to_dict() for r in history[-limit:]]
    }


# ============================================
# API ENDPOINTS - LAYER 6: RESILIENCE INDEX
# ============================================

@router.post("/resilience/calculate")
async def calculate_resilience_index(request: ResilienceIndexRequest):
    """
    Layer 6: Calculate governance resilience index
    
    Composite score across 4 dimensions: structural, adaptive, defense, recovery.
    """
    index_calculator = GovernanceResilienceIndex()
    
    index = index_calculator.calculate_resilience_index(
        # Structural
        constitutional_violations=request.constitutional_violations,
        invariant_checks=request.invariant_checks,
        authority_distribution=request.authority_distribution,
        # Adaptive
        baseline_established=request.baseline_established,
        z_score_variance=request.z_score_variance,
        trend_stability=request.trend_stability,
        # Defense
        detection_rate=request.detection_rate,
        false_positive_rate=request.false_positive_rate,
        response_time_hours=request.response_time_hours,
        defenses_available=request.defenses_available,
        defenses_triggered=request.defenses_triggered,
        # Recovery
        mean_time_to_recovery=request.mean_time_to_recovery,
        recovery_success_rate=request.recovery_success_rate,
        backup_systems_available=request.backup_systems_available,
        incident_post_mortems_completed=request.incident_post_mortems_completed,
        total_incidents=request.total_incidents
    )
    
    assessment = index_calculator.get_resilience_assessment(index)
    
    return {
        "index": index.to_dict(),
        "assessment": assessment
    }


@router.get("/resilience/history")
async def get_resilience_history(days: int = Query(default=30, ge=1, le=365)):
    """Get historical resilience index values"""
    index_calculator = GovernanceResilienceIndex()
    
    return index_calculator.get_historical_trend(days)


@router.get("/resilience/compare")
async def compare_to_baseline(baseline_score: float = Query(..., ge=0, le=1)):
    """Compare current resilience to baseline"""
    index_calculator = GovernanceResilienceIndex()
    
    return index_calculator.compare_to_baseline(baseline_score)


# ============================================
# SYSTEM ENDPOINTS
# ============================================

@router.get("/health")
async def igf_health_check():
    """IGF system health check"""
    return {
        "status": "healthy",
        "version": "9.3.0",
        "layers": {
            "layer_0_constitutional": "active",
            "layer_1_structural": "active",
            "layer_2_adaptive": "active",
            "layer_3_cross_risk": "active",
            "layer_4_phase": "active",
            "layer_5_redteam": "active",
            "layer_6_resilience": "active"
        },
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/architecture")
async def get_architecture_summary():
    """Get IGF v9.3 architecture summary"""
    return {
        "name": "Institutional Governance Framework v9.3",
        "principle": "Global Neutral Architecture - Structural stability, not normative judgment",
        "layers": [
            {
                "layer": 0,
                "name": "Constitutional Invariants",
                "description": "Immutable constraints that cannot be violated",
                "example": "MAX_AUTHORITY_CONCENTRATION = 0.40"
            },
            {
                "layer": 1,
                "name": "Structural Metrics Engine",
                "description": "Measures concentration, volatility, entropy, AI boundary",
                "metrics": ["Gini coefficient", "Shannon diversity", "Drift magnitude"]
            },
            {
                "layer": 2,
                "name": "Adaptive Baseline Engine",
                "description": "Learns from institutional history (z-score based)",
                "key_feature": "Non-normative: no 'good' or 'bad', only 'different from baseline'"
            },
            {
                "layer": 3,
                "name": "Cross-Risk Fusion Model",
                "description": "Combines multiple risk dimensions with interaction terms",
                "output": "Meta-risk score with confidence interval"
            },
            {
                "layer": 4,
                "name": "Organizational Phase Classifier",
                "description": "Adjusts sensitivity by organizational phase",
                "phases": ["STABLE", "GROWTH", "CRISIS", "TRANSITION", "EXTERNAL_SHOCK"]
            },
            {
                "layer": 5,
                "name": "Red Team Simulation",
                "description": "Simulates attacks to test resilience",
                "scenarios": ["authority_capture", "weight_manipulation", "entropy_injection", "ai_expansion", "compound_attack"]
            },
            {
                "layer": 6,
                "name": "Governance Resilience Index",
                "description": "Composite scoring: structural stability",
                "dimensions": ["structural_stability", "adaptive_capacity", "defense_effectiveness", "recovery_capability"]
            }
        ],
        "mathematical_models": {
            "MGM": "Mathematical Governance Model - Formal equations for all metrics",
            "ANORA": "AI-Native Organization Ready Architecture - Co-governance model"
        }
    }
