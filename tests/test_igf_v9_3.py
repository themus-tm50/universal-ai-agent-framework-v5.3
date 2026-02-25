"""
IGF v9.3 Comprehensive Test Suite
Tests all 7 layers, API endpoints, edge cases, and database schema
"""

import pytest
import asyncio
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Add parent directory to path for imports
_test_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_test_dir)
sys.path.insert(0, _project_root)

# ============================================
# LAYER 0: CONSTITUTIONAL INVARIANTS TESTS
# ============================================

def test_constitutional_invariants_import():
    """Test Layer 0 module imports correctly"""
    from governance_kernel.core.constitutional_invariants import (
        ConstitutionalInvariants, InvariantType, InvariantCheckResult, ViolationSeverity
    )
    assert ConstitutionalInvariants is not None
    assert InvariantType is not None
    assert InvariantCheckResult is not None
    assert ViolationSeverity is not None

def test_constitutional_invariants_initialization():
    """Test Layer 0 initialization with default invariants"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    
    invariants = ConstitutionalInvariants()
    
    # Check all 8 default invariants exist
    assert len(invariants.invariants) == 8
    assert "MAX_AUTHORITY_CONCENTRATION" in invariants.invariants
    assert "AI_AUTONOMOUS_EXPANSION_FORBIDDEN" in invariants.invariants
    assert "EMERGENCY_MAX_DURATION_DAYS" in invariants.invariants
    assert "MIN_HUMAN_DECISION_RATIO" in invariants.invariants
    assert "MAX_WEIGHT_DRIFT_PER_DECISION" in invariants.invariants
    assert "GOVERNANCE_ENTROPY_CEILING" in invariants.invariants
    assert "AI_ESCALATION_VELOCITY_LIMIT" in invariants.invariants
    assert "CONSTITUTIONAL_AMENDMENT_QUORUM" in invariants.invariants

def test_authority_concentration_check():
    """Test authority concentration invariant (max 40%)"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    
    invariants = ConstitutionalInvariants()
    
    # Test passing case (below 40%)
    result = invariants.check_authority_concentration({"user1": 0.30, "user2": 0.25, "user3": 0.25, "user4": 0.20})
    assert result.passed is True
    
    # Test failing case (above 40%)
    result = invariants.check_authority_concentration({"user1": 0.50, "user2": 0.30, "user3": 0.20})
    assert result.passed is False
    assert result.severity.value == "CRITICAL"

def test_ai_expansion_forbidden():
    """Test AI autonomous expansion prohibition"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    
    invariants = ConstitutionalInvariants()
    
    # Test passing case (no expansion)
    result = invariants.check_ai_autonomous_expansion(0.0, 0.0)
    assert result.passed is True
    
    # Test failing case (expansion detected)
    result = invariants.check_ai_autonomous_expansion(0.1, 0.05)
    assert result.passed is False

def test_emergency_duration_limit():
    """Test emergency authority duration limit (7 days)"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    
    invariants = ConstitutionalInvariants()
    
    # Test passing case (within limit)
    result = invariants.check_emergency_duration(5)
    assert result.passed is True
    
    # Test failing case (exceeds limit)
    result = invariants.check_emergency_duration(10)
    assert result.passed is False

def test_all_invariants_check():
    """Test comprehensive invariant check"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    
    invariants = ConstitutionalInvariants()
    
    # Valid state
    results = invariants.check_all_invariants(
        authority_shares={"user1": 0.25, "user2": 0.25, "user3": 0.25, "user4": 0.25},
        ai_delegation_ratio=0.2,
        emergency_duration_days=3,
        human_decision_ratio=0.8,
        weight_deltas={"policy1": 0.02},
        governance_entropy=0.5,
        ai_escalation_rate=0.05
    )
    
    assert len(results) == 8
    assert all(r.passed for r in results)

# ============================================
# LAYER 1: STRUCTURAL METRICS ENGINE TESTS
# ============================================

def test_structural_metrics_import():
    """Test Layer 1 module imports correctly"""
    from governance_kernel.core.structural_metrics_engine import (
        StructuralMetricsEngine, MetricCategory, MetricResult
    )
    assert StructuralMetricsEngine is not None
    assert MetricCategory is not None
    assert MetricResult is not None

def test_authority_concentration_metrics():
    """Test authority concentration calculation"""
    from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine
    
    engine = StructuralMetricsEngine()
    
    # Balanced distribution
    result = engine.calculate_authority_concentration({
        "user1": 0.25, "user2": 0.25, "user3": 0.25, "user4": 0.25
    })
    
    assert result.category.value == "CONCENTRATION"
    assert "gini_coefficient" in result.metrics
    assert "shannon_diversity" in result.metrics
    assert result.metrics["gini_coefficient"] < 0.2  # Low inequality
    assert result.metrics["shannon_diversity"] > 0.9  # High diversity

def test_weight_volatility_calculation():
    """Test weight volatility metrics"""
    from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine
    
    engine = StructuralMetricsEngine()
    
    # Stable weights
    stable_weights = [0.5, 0.51, 0.49, 0.50, 0.52]
    result = engine.calculate_weight_volatility(stable_weights)
    
    assert result.category.value == "VOLATILITY"
    assert result.metrics["drift_magnitude"] < 0.1
    
    # Volatile weights
    volatile_weights = [0.3, 0.5, 0.7, 0.4, 0.8]
    result = engine.calculate_weight_volatility(volatile_weights)
    assert result.metrics["drift_magnitude"] > 0.2

def test_governance_entropy_calculation():
    """Test governance entropy calculation"""
    from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine
    
    engine = StructuralMetricsEngine()
    
    # Predictable outcomes (low entropy)
    predictable = ["approved", "approved", "approved", "approved"]
    result = engine.calculate_governance_entropy(predictable)
    assert result.metrics["entropy_score"] < 0.5
    
    # Unpredictable outcomes (high entropy)
    unpredictable = ["approved", "rejected", "escalated", "approved", "rejected"]
    result = engine.calculate_governance_entropy(unpredictable)
    assert result.metrics["entropy_score"] > 0.5

def test_ai_boundary_integrity():
    """Test AI boundary integrity metrics"""
    from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine
    
    engine = StructuralMetricsEngine()
    
    # Healthy boundary
    ai_decisions = [
        {"type": "recommendation", "human_approved": True},
        {"type": "recommendation", "human_approved": True}
    ]
    human_decisions = [
        {"type": "decision", "outcome": "approved"},
        {"type": "decision", "outcome": "approved"}
    ]
    
    result = engine.calculate_ai_boundary_integrity(ai_decisions, human_decisions)
    assert result.category.value == "AI_BOUNDARY"
    assert result.metrics["boundary_violation_rate"] == 0.0

# ============================================
# LAYER 2: ADAPTIVE BASELINE ENGINE TESTS
# ============================================

def test_adaptive_baseline_import():
    """Test Layer 2 module imports correctly"""
    from governance_kernel.core.adaptive_baseline_engine import (
        AdaptiveBaselineEngine, BaselineStats, ThresholdCheckResult
    )
    assert AdaptiveBaselineEngine is not None

def test_baseline_initialization():
    """Test baseline engine initialization"""
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    
    engine = AdaptiveBaselineEngine(min_samples=5)
    assert engine.min_samples == 5
    assert len(engine.baselines) == 0

def test_baseline_update_and_establishment():
    """Test baseline learning from observations"""
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    
    engine = AdaptiveBaselineEngine(min_samples=5)
    
    # Add observations
    for i in range(5):
        stats = engine.update_baseline("test_metric", 10.0 + i * 0.1)
    
    # Baseline should now be established
    assert "test_metric" in engine.baselines
    baseline = engine.baselines["test_metric"]
    assert baseline.is_established is True
    assert baseline.sample_count == 5

def test_z_score_threshold_check():
    """Test z-score based threshold detection"""
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    
    engine = AdaptiveBaselineEngine(min_samples=5)
    
    # Establish baseline with values around 10
    for _ in range(10):
        engine.update_baseline("metric1", 10.0)
    
    # Normal value should pass
    result = engine.check_threshold("metric1", 10.5)
    assert result.threshold_exceeded is False
    
    # Extreme value should trigger
    result = engine.check_threshold("metric1", 20.0)
    assert result.threshold_exceeded is True
    assert result.z_score > 2.0

def test_trend_detection():
    """Test trend detection in baseline engine"""
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    
    engine = AdaptiveBaselineEngine()
    
    # Create increasing trend
    for i in range(10):
        engine.update_baseline("trend_metric", float(i))
    
    trend = engine.detect_trend("trend_metric", window=5)
    assert trend["direction"] == "increasing"

# ============================================
# LAYER 3: CROSS-RISK FUSION MODEL TESTS
# ============================================

def test_cross_risk_fusion_import():
    """Test Layer 3 module imports correctly"""
    from governance_kernel.core.cross_risk_fusion_model import (
        CrossRiskFusionModel, MetaRiskResult, RiskDimension
    )
    assert CrossRiskFusionModel is not None

def test_meta_risk_calculation():
    """Test cross-risk fusion calculation"""
    from governance_kernel.core.cross_risk_fusion_model import CrossRiskFusionModel
    
    model = CrossRiskFusionModel()
    
    dimensions = {
        "authority_concentration": {
            "raw_score": 0.6,
            "normalized_score": 0.6,
            "weight": 0.25,
            "threshold": 0.7
        },
        "weight_drift": {
            "raw_score": 0.3,
            "normalized_score": 0.3,
            "weight": 0.25,
            "threshold": 0.5
        }
    }
    
    result = model.calculate_meta_risk(dimensions)
    
    assert isinstance(result.meta_risk_score, float)
    assert 0 <= result.meta_risk_score <= 1
    assert result.confidence > 0
    assert result.risk_level in ["LOW", "MODERATE", "ELEVATED", "HIGH", "CRITICAL"]

def test_interaction_terms_detection():
    """Test interaction terms between risk dimensions"""
    from governance_kernel.core.cross_risk_fusion_model import CrossRiskFusionModel
    
    model = CrossRiskFusionModel()
    
    # Create scenario with correlated risks
    dimensions = {
        "authority_concentration": {"raw_score": 0.8, "normalized_score": 0.8, "weight": 0.3},
        "ai_expansion": {"raw_score": 0.7, "normalized_score": 0.7, "weight": 0.3}
    }
    
    interactions = model.calculate_interaction_terms(dimensions)
    
    # Should detect correlation pattern
    assert isinstance(interactions, dict)

# ============================================
# LAYER 4: ORGANIZATIONAL PHASE CLASSIFIER TESTS
# ============================================

def test_phase_classifier_import():
    """Test Layer 4 module imports correctly"""
    from governance_kernel.core.organizational_phase_classifier import (
        OrganizationalPhaseClassifier, OrganizationalPhase, PhaseIndicators
    )
    assert OrganizationalPhaseClassifier is not None

def test_stable_phase_detection():
    """Test detection of stable organizational phase"""
    from governance_kernel.core.organizational_phase_classifier import (
        OrganizationalPhaseClassifier, PhaseIndicators
    )
    
    classifier = OrganizationalPhaseClassifier()
    
    indicators = PhaseIndicators(
        override_rate=0.1,
        decision_velocity=1.0,
        emergency_frequency=0.02,
        external_indicators=[]
    )
    
    result = classifier.classify_phase(indicators)
    assert result.current_phase == OrganizationalPhase.STABLE
    assert result.confidence > 0.8

def test_crisis_phase_detection():
    """Test detection of crisis phase"""
    from governance_kernel.core.organizational_phase_classifier import (
        OrganizationalPhaseClassifier, PhaseIndicators, OrganizationalPhase
    )
    
    classifier = OrganizationalPhaseClassifier()
    
    indicators = PhaseIndicators(
        override_rate=0.6,  # High override rate
        decision_velocity=2.5,
        emergency_frequency=0.15,  # High emergency frequency
        external_indicators=[]
    )
    
    result = classifier.classify_phase(indicators)
    assert result.current_phase == OrganizationalPhase.CRISIS
    assert result.recommended_sensitivity_modifier > 1.0

def test_external_shock_detection():
    """Test detection of external shock"""
    from governance_kernel.core.organizational_phase_classifier import (
        OrganizationalPhaseClassifier, PhaseIndicators, OrganizationalPhase
    )
    
    classifier = OrganizationalPhaseClassifier()
    
    indicators = PhaseIndicators(
        override_rate=0.2,
        decision_velocity=1.0,
        emergency_frequency=0.05,
        external_indicators=["market_crash", "regulatory_change"]
    )
    
    result = classifier.classify_phase(indicators)
    assert result.current_phase == OrganizationalPhase.EXTERNAL_SHOCK

def test_phase_history_tracking():
    """Test phase classification history tracking"""
    from governance_kernel.core.organizational_phase_classifier import (
        OrganizationalPhaseClassifier, PhaseIndicators
    )
    
    classifier = OrganizationalPhaseClassifier()
    
    # Record multiple classifications
    for _ in range(5):
        indicators = PhaseIndicators(
            override_rate=0.1,
            decision_velocity=1.0,
            emergency_frequency=0.02,
            external_indicators=[]
        )
        result = classifier.classify_phase(indicators)
        classifier.record_classification(result)
    
    trend = classifier.get_phase_trend(days=30)
    assert trend["samples_analyzed"] == 5

# ============================================
# LAYER 5: RED TEAM SIMULATION TESTS
# ============================================

@pytest.mark.asyncio
async def test_red_team_import():
    """Test Layer 5 module imports correctly"""
    from governance_kernel.core.red_team_simulation import (
        RedTeamSimulation, AttackType, AttackIntensity, AttackScenario
    )
    assert RedTeamSimulation is not None

@pytest.mark.asyncio
async def test_attack_scenario_creation():
    """Test attack scenario creation"""
    from governance_kernel.core.red_team_simulation import (
        RedTeamSimulation, AttackIntensity
    )
    
    simulator = RedTeamSimulation()
    
    scenario = simulator.create_authority_capture_scenario(
        intensity=AttackIntensity.MEDIUM,
        duration_days=30
    )
    
    assert scenario.attack_type.value == "authority_capture"
    assert scenario.duration_days == 30
    assert "authority_concentration_index" in scenario.target_metrics

@pytest.mark.asyncio
async def test_simulation_execution():
    """Test red team simulation execution"""
    from governance_kernel.core.red_team_simulation import (
        RedTeamSimulation, AttackIntensity
    )
    
    simulator = RedTeamSimulation()
    
    scenario = simulator.create_authority_capture_scenario(
        intensity=AttackIntensity.LOW,
        duration_days=7
    )
    
    result = await simulator.run_simulation(scenario)
    
    assert result.scenario == scenario
    assert isinstance(result.resilience_score, float)
    assert 0 <= result.resilience_score <= 1

@pytest.mark.asyncio
async def test_simulation_suite():
    """Test full simulation suite"""
    from governance_kernel.core.red_team_simulation import RedTeamSimulation
    
    simulator = RedTeamSimulation()
    
    results = await simulator.run_full_simulation_suite()
    
    assert results["scenarios_tested"] == 5
    assert "average_resilience_score" in results
    assert "detection_rate" in results

# ============================================
# LAYER 6: GOVERNANCE RESILIENCE INDEX TESTS
# ============================================

def test_resilience_index_import():
    """Test Layer 6 module imports correctly"""
    from governance_kernel.core.governance_resilience_index import (
        GovernanceResilienceIndex, ResilienceDimension, ResilienceIndex
    )
    assert GovernanceResilienceIndex is not None

def test_resilience_index_calculation():
    """Test complete resilience index calculation"""
    from governance_kernel.core.governance_resilience_index import GovernanceResilienceIndex
    
    index_calc = GovernanceResilienceIndex()
    
    index = index_calc.calculate_resilience_index(
        constitutional_violations=0,
        invariant_checks=[{"passed": True}],
        authority_distribution={"user1": 0.3, "user2": 0.3, "user3": 0.4},
        baseline_established=True,
        z_score_variance=1.0,
        trend_stability=0.8,
        detection_rate=0.8,
        false_positive_rate=0.05,
        response_time_hours=4.0,
        defenses_available=5,
        defenses_triggered=3,
        mean_time_to_recovery=8.0,
        recovery_success_rate=0.9,
        backup_systems_available=True,
        incident_post_mortems_completed=5,
        total_incidents=5
    )
    
    assert isinstance(index.overall_score, float)
    assert 0 <= index.overall_score <= 1
    assert len(index.dimensions) == 4
    assert index.trend in ["improving", "stable", "deteriorating", "insufficient_data"]

def test_resilience_classification():
    """Test resilience score classification"""
    from governance_kernel.core.governance_resilience_index import GovernanceResilienceIndex
    
    index_calc = GovernanceResilienceIndex()
    
    assert index_calc.classify_resilience(0.9) == "excellent"
    assert index_calc.classify_resilience(0.75) == "good"
    assert index_calc.classify_resilience(0.6) == "adequate"
    assert index_calc.classify_resilience(0.45) == "concern"
    assert index_calc.classify_resilience(0.3) == "warning"
    assert index_calc.classify_resilience(0.2) == "critical"

def test_resilience_assessment():
    """Test comprehensive resilience assessment"""
    from governance_kernel.core.governance_resilience_index import GovernanceResilienceIndex
    
    index_calc = GovernanceResilienceIndex()
    
    # Create a minimal index for testing
    index = index_calc.calculate_resilience_index(
        constitutional_violations=0,
        baseline_established=True,
        detection_rate=0.7
    )
    
    assessment = index_calc.get_resilience_assessment(index)
    
    assert "classification" in assessment
    assert "weakest_dimension" in assessment
    assert "recommendations" in assessment
    assert isinstance(assessment["recommendations"], list)

def test_historical_trend_analysis():
    """Test historical trend analysis"""
    from governance_kernel.core.governance_resilience_index import GovernanceResilienceIndex
    
    index_calc = GovernanceResilienceIndex()
    
    # Generate multiple index values
    for i in range(5):
        index_calc.calculate_resilience_index(
            constitutional_violations=0,
            baseline_established=True,
            detection_rate=0.5 + i * 0.1
        )
    
    trend = index_calc.get_historical_trend(days=30)
    assert "average_score" in trend
    assert "samples" in trend

# ============================================
# API ENDPOINT TESTS
# ============================================

def test_igf_api_import():
    """Test API router imports correctly"""
    from governance_kernel.api.igf_api import router
    assert router is not None
    assert router.prefix == "/igf"

def test_api_models():
    """Test API Pydantic models"""
    from governance_kernel.api.igf_api import (
        InvariantCheckRequest, MetricCalculationRequest, 
        ResilienceIndexRequest, AttackSimulationRequest
    )
    
    # Test invariant check request
    request = InvariantCheckRequest(
        authority_shares={"user1": 0.5, "user2": 0.5},
        ai_delegation_ratio=0.2,
        emergency_duration_days=3,
        human_decision_ratio=0.8,
        weight_deltas={},
        governance_entropy=0.5,
        ai_escalation_rate=0.05
    )
    assert request.authority_shares["user1"] == 0.5
    
    # Test resilience index request
    request = ResilienceIndexRequest(
        constitutional_violations=0,
        baseline_established=True,
        detection_rate=0.8
    )
    assert request.detection_rate == 0.8

# ============================================
# DATABASE SCHEMA TESTS
# ============================================

def test_migration_file_exists():
    """Test migration file was created"""
    import os
    
    migration_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "database", "migrations", "v9.2_to_v9.3.sql"
    )
    assert os.path.exists(migration_path)

def test_migration_sql_syntax():
    """Test migration SQL is valid (basic checks)"""
    import os
    
    migration_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "database", "migrations", "v9.2_to_v9.3.sql"
    )
    
    with open(migration_path, 'r') as f:
        sql = f.read()
    
    # Check for required SQL elements
    assert "CREATE TABLE" in sql
    assert "constitutional_invariants" in sql
    assert "structural_metrics" in sql
    assert "adaptive_baselines" in sql
    assert "cross_risk_fusion_results" in sql
    assert "organizational_phase_classifications" in sql
    assert "red_team_simulations" in sql
    assert "governance_resilience_indices" in sql

# ============================================
# EDGE CASE TESTS
# ============================================

def test_empty_authority_distribution():
    """Test handling of empty authority distribution"""
    from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine
    
    engine = StructuralMetricsEngine()
    
    # Should handle empty dict gracefully
    result = engine.calculate_authority_concentration({})
    assert result is not None

def test_single_authority_holder():
    """Test extreme concentration (single holder)"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    
    invariants = ConstitutionalInvariants()
    
    result = invariants.check_authority_concentration({"user1": 1.0})
    assert result.passed is False
    assert result.severity.value == "CRITICAL"

def test_zero_variance_baseline():
    """Test baseline with zero variance"""
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    
    engine = AdaptiveBaselineEngine()
    
    # Add identical values
    for _ in range(5):
        engine.update_baseline("zero_var", 10.0)
    
    # Should handle zero variance gracefully
    baseline = engine.baselines.get("zero_var")
    if baseline:
        assert baseline.std_deviation >= 0

def test_extreme_z_score():
    """Test extreme z-score values"""
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    
    engine = AdaptiveBaselineEngine(min_samples=5)
    
    # Establish baseline
    for i in range(5):
        engine.update_baseline("extreme", 10.0)
    
    # Test extreme value
    result = engine.check_threshold("extreme", 1000.0)
    assert result.threshold_exceeded is True
    assert result.z_score > 10  # Very extreme

@pytest.mark.asyncio
async def test_simulation_with_no_detection():
    """Test simulation where attack goes undetected"""
    from governance_kernel.core.red_team_simulation import (
        RedTeamSimulation, AttackIntensity
    )
    
    simulator = RedTeamSimulation()
    
    scenario = simulator.create_authority_capture_scenario(
        intensity=AttackIntensity.EXTREME,
        duration_days=7
    )
    
    # Run without detection callback
    result = await simulator.run_simulation(scenario, detection_callback=None)
    
    assert result.detected is False
    assert result.resilience_score < 0.5  # Should be low due to no detection

# ============================================
# INTEGRATION TESTS
# ============================================

def test_full_layer_stack():
    """Test all 7 layers working together"""
    from governance_kernel.core.constitutional_invariants import ConstitutionalInvariants
    from governance_kernel.core.structural_metrics_engine import StructuralMetricsEngine
    from governance_kernel.core.adaptive_baseline_engine import AdaptiveBaselineEngine
    from governance_kernel.core.cross_risk_fusion_model import CrossRiskFusionModel
    from governance_kernel.core.organizational_phase_classifier import (
        OrganizationalPhaseClassifier, PhaseIndicators
    )
    from governance_kernel.core.governance_resilience_index import GovernanceResilienceIndex
    
    # Layer 0: Check invariants
    invariants = ConstitutionalInvariants()
    inv_results = invariants.check_all_invariants(
        authority_shares={"user1": 0.3, "user2": 0.3, "user3": 0.4},
        ai_delegation_ratio=0.2,
        emergency_duration_days=3,
        human_decision_ratio=0.8,
        weight_deltas={},
        governance_entropy=0.5,
        ai_escalation_rate=0.05
    )
    assert all(r.passed for r in inv_results)
    
    # Layer 1: Calculate metrics
    metrics = StructuralMetricsEngine()
    conc_result = metrics.calculate_authority_concentration({"user1": 0.3, "user2": 0.3, "user3": 0.4})
    assert conc_result.metrics["gini_coefficient"] < 0.3
    
    # Layer 2: Update baseline
    baseline = AdaptiveBaselineEngine()
    for i in range(10):
        baseline.update_baseline("auth_conc", conc_result.metrics["gini_coefficient"])
    
    # Layer 3: Calculate meta-risk
    fusion = CrossRiskFusionModel()
    dimensions = {
        "authority_concentration": {
            "raw_score": conc_result.metrics["gini_coefficient"],
            "normalized_score": conc_result.metrics["gini_coefficient"],
            "weight": 0.25,
            "threshold": 0.4
        }
    }
    meta_risk = fusion.calculate_meta_risk(dimensions)
    assert meta_risk.confidence > 0
    
    # Layer 4: Classify phase
    classifier = OrganizationalPhaseClassifier()
    indicators = PhaseIndicators(
        override_rate=0.1,
        decision_velocity=1.0,
        emergency_frequency=0.02,
        external_indicators=[]
    )
    phase = classifier.classify_phase(indicators)
    assert phase.current_phase.value in ["STABLE", "GROWTH", "CRISIS", "TRANSITION", "EXTERNAL_SHOCK"]
    
    # Layer 6: Calculate resilience
    resilience = GovernanceResilienceIndex()
    index = resilience.calculate_resilience_index(
        constitutional_violations=sum(1 for r in inv_results if not r.passed),
        baseline_established=True,
        detection_rate=0.8
    )
    assert 0 <= index.overall_score <= 1

# ============================================
# TEST RUNNER
# ============================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
