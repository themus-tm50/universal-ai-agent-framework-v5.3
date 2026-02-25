-- ============================================
-- IGF v9.3 Database Migration
-- From v9.2 Advanced Governance Challenges to v9.3 Global Neutral Architecture
-- ============================================

-- ============================================
-- 1. CONSTITUTIONAL INVARIANTS TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS constitutional_invariants (
    id SERIAL PRIMARY KEY,
    invariant_name VARCHAR(100) NOT NULL UNIQUE,
    invariant_type VARCHAR(50) NOT NULL, -- 'hard_limit', 'prohibition', 'time_bound', 'structural'
    description TEXT NOT NULL,
    threshold_value DECIMAL(10, 4),
    threshold_unit VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Insert default constitutional invariants
INSERT INTO constitutional_invariants (invariant_name, invariant_type, description, threshold_value, threshold_unit) VALUES
('MAX_AUTHORITY_CONCENTRATION', 'hard_limit', 'Maximum authority concentration allowed for any single actor', 0.40, 'ratio'),
('AI_AUTONOMOUS_EXPANSION_FORBIDDEN', 'prohibition', 'AI cannot autonomously expand its authority scope', NULL, NULL),
('EMERGENCY_MAX_DURATION_DAYS', 'time_bound', 'Maximum duration for emergency authority', 7, 'days'),
('MIN_HUMAN_DECISION_RATIO', 'hard_limit', 'Minimum ratio of decisions requiring human involvement', 0.30, 'ratio'),
('MAX_WEIGHT_DRIFT_PER_DECISION', 'hard_limit', 'Maximum weight drift allowed per single decision', 0.05, 'ratio'),
('GOVERNANCE_ENTROPY_CEILING', 'hard_limit', 'Maximum governance entropy before mandatory review', 0.70, 'ratio'),
('AI_ESCALATION_VELOCITY_LIMIT', 'hard_limit', 'Maximum rate of AI escalation velocity', 0.10, 'ratio_per_day'),
('CONSTITUTIONAL_AMENDMENT_QUORUM', 'structural', 'Quorum required for constitutional amendments', 0.75, 'ratio')
ON CONFLICT (invariant_name) DO NOTHING;

-- ============================================
-- 2. STRUCTURAL METRICS TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS structural_metrics (
    id SERIAL PRIMARY KEY,
    metric_category VARCHAR(50) NOT NULL, -- 'CONCENTRATION', 'VOLATILITY', 'ENTROPY', 'AI_BOUNDARY'
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(10, 6) NOT NULL,
    calculation_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    entity_type VARCHAR(50), -- 'authority', 'policy', 'decision', 'ai_system'
    entity_id VARCHAR(100),
    metadata JSONB,
    UNIQUE(metric_category, metric_name, calculation_timestamp, entity_type, entity_id)
);

CREATE INDEX idx_structural_metrics_category ON structural_metrics(metric_category);
CREATE INDEX idx_structural_metrics_timestamp ON structural_metrics(calculation_timestamp);
CREATE INDEX idx_structural_metrics_entity ON structural_metrics(entity_type, entity_id);

-- ============================================
-- 3. ADAPTIVE BASELINE TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS adaptive_baselines (
    id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL UNIQUE,
    mean_value DECIMAL(10, 6) NOT NULL,
    std_deviation DECIMAL(10, 6) NOT NULL,
    sample_count INTEGER NOT NULL DEFAULT 0,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    calculation_window_days INTEGER DEFAULT 30,
    is_established BOOLEAN DEFAULT FALSE,
    metadata JSONB
);

CREATE TABLE IF NOT EXISTS z_score_readings (
    id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL REFERENCES adaptive_baselines(metric_name),
    raw_value DECIMAL(10, 6) NOT NULL,
    z_score DECIMAL(10, 6) NOT NULL,
    threshold_exceeded BOOLEAN DEFAULT FALSE,
    reading_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    context JSONB
);

CREATE INDEX idx_z_score_readings_metric ON z_score_readings(metric_name);
CREATE INDEX idx_z_score_readings_timestamp ON z_score_readings(reading_timestamp);

-- ============================================
-- 4. CROSS-RISK FUSION TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS cross_risk_fusion_results (
    id SERIAL PRIMARY KEY,
    fusion_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    meta_risk_score DECIMAL(5, 4) NOT NULL, -- 0-1
    risk_level VARCHAR(20) NOT NULL, -- 'LOW', 'MODERATE', 'ELEVATED', 'HIGH', 'CRITICAL'
    confidence DECIMAL(5, 4) NOT NULL,
    contributing_dimensions JSONB NOT NULL, -- Array of dimension results
    interaction_terms JSONB, -- Significant interaction terms
    recommended_action VARCHAR(50),
    assessment_period_days INTEGER DEFAULT 30
);

CREATE TABLE IF NOT EXISTS risk_dimension_inputs (
    id SERIAL PRIMARY KEY,
    fusion_result_id INTEGER REFERENCES cross_risk_fusion_results(id),
    dimension_name VARCHAR(50) NOT NULL, -- 'authority_concentration', 'weight_drift', 'governance_entropy', 'ai_expansion'
    raw_score DECIMAL(5, 4) NOT NULL,
    normalized_score DECIMAL(5, 4) NOT NULL,
    weight DECIMAL(5, 4) NOT NULL,
    threshold_value DECIMAL(5, 4),
    is_breached BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_cross_risk_fusion_timestamp ON cross_risk_fusion_results(fusion_timestamp);
CREATE INDEX idx_risk_dimension_fusion ON risk_dimension_inputs(fusion_result_id);

-- ============================================
-- 5. ORGANIZATIONAL PHASE TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS organizational_phase_classifications (
    id SERIAL PRIMARY KEY,
    phase VARCHAR(20) NOT NULL, -- 'STABLE', 'GROWTH', 'CRISIS', 'TRANSITION', 'EXTERNAL_SHOCK'
    confidence DECIMAL(5, 4) NOT NULL,
    override_rate DECIMAL(5, 4),
    decision_velocity DECIMAL(10, 4),
    emergency_frequency DECIMAL(5, 4),
    external_indicators JSONB,
    market_volatility DECIMAL(5, 4),
    organizational_changes INTEGER,
    sensitivity_modifier DECIMAL(5, 4) NOT NULL,
    phase_duration_estimate_days INTEGER,
    classification_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_phase_classification_timestamp ON organizational_phase_classifications(classification_timestamp);

-- ============================================
-- 6. RED TEAM SIMULATION TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS red_team_simulations (
    id SERIAL PRIMARY KEY,
    attack_type VARCHAR(50) NOT NULL, -- 'authority_capture', 'weight_manipulation', 'entropy_injection', 'ai_expansion', 'compound_attack'
    intensity VARCHAR(20) NOT NULL, -- 'low', 'medium', 'high', 'extreme'
    duration_days INTEGER NOT NULL,
    start_time TIMESTAMP WITH TIME ZONE,
    end_time TIMESTAMP WITH TIME ZONE,
    detected BOOLEAN DEFAULT FALSE,
    detection_time TIMESTAMP WITH TIME ZONE,
    resilience_score DECIMAL(5, 4),
    vulnerabilities_exposed JSONB,
    recommendations JSONB,
    simulation_status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'running', 'completed', 'failed'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS red_team_simulation_results (
    id SERIAL PRIMARY KEY,
    simulation_id INTEGER REFERENCES red_team_simulations(id),
    day_number INTEGER NOT NULL,
    impact_metrics JSONB,
    vulnerabilities_identified JSONB,
    detection_triggered BOOLEAN DEFAULT FALSE,
    defenses_activated JSONB
);

CREATE INDEX idx_red_team_simulations_status ON red_team_simulations(simulation_status);
CREATE INDEX idx_red_team_simulations_type ON red_team_simulations(attack_type);

-- ============================================
-- 7. GOVERNANCE RESILIENCE INDEX TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS governance_resilience_indices (
    id SERIAL PRIMARY KEY,
    overall_score DECIMAL(5, 4) NOT NULL,
    trend VARCHAR(20) NOT NULL, -- 'improving', 'stable', 'deteriorating', 'insufficient_data'
    confidence DECIMAL(5, 4) NOT NULL,
    assessment_period_days INTEGER,
    calculation_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS resilience_dimension_scores (
    id SERIAL PRIMARY KEY,
    resilience_index_id INTEGER REFERENCES governance_resilience_indices(id),
    dimension_name VARCHAR(50) NOT NULL, -- 'structural_stability', 'adaptive_capacity', 'defense_effectiveness', 'recovery_capability'
    score DECIMAL(5, 4) NOT NULL,
    weight DECIMAL(5, 4) NOT NULL,
    confidence DECIMAL(5, 4) NOT NULL,
    contributing_factors JSONB
);

CREATE INDEX idx_resilience_indices_timestamp ON governance_resilience_indices(calculation_timestamp);
CREATE INDEX idx_dimension_scores_index ON resilience_dimension_scores(resilience_index_id);

-- ============================================
-- 8. INSTITUTIONAL HALF-LIFE TRACKING
-- ============================================

CREATE TABLE IF NOT EXISTS institutional_half_life (
    id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL,
    baseline_value DECIMAL(10, 6) NOT NULL,
    current_value DECIMAL(10, 6) NOT NULL,
    half_life_days DECIMAL(10, 2), -- Calculated half-life in days
    decay_rate DECIMAL(10, 6), -- Daily decay rate
    measurement_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    renewal_events JSONB -- Events that renewed the metric
);

CREATE INDEX idx_half_life_metric ON institutional_half_life(metric_name);
CREATE INDEX idx_half_life_timestamp ON institutional_half_life(measurement_timestamp);

-- ============================================
-- 9. HUMAN ARBITRATION PROTOCOL TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS human_arbitration_cases (
    id SERIAL PRIMARY KEY,
    case_type VARCHAR(50) NOT NULL, -- 'constitutional_violation', 'ai_boundary_dispute', 'phase_override', 'meta_risk_disagreement'
    trigger_source VARCHAR(50) NOT NULL, -- 'automated_detection', 'human_escalation', 'scheduled_review'
    description TEXT NOT NULL,
    evidence JSONB NOT NULL,
    severity VARCHAR(20) NOT NULL, -- 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
    status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'under_review', 'resolved', 'escalated'
    assigned_arbitrator_id VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolution_notes TEXT,
    resolution_outcome VARCHAR(50) -- 'upheld', 'overturned', 'modified', 'deferred'
);

CREATE TABLE IF NOT EXISTS arbitration_audit_trail (
    id SERIAL PRIMARY KEY,
    case_id INTEGER REFERENCES human_arbitration_cases(id),
    action VARCHAR(100) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    actor_type VARCHAR(20) NOT NULL, -- 'human', 'system'
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    details JSONB
);

CREATE INDEX idx_arbitration_cases_status ON human_arbitration_cases(status);
CREATE INDEX idx_arbitration_cases_severity ON human_arbitration_cases(severity);
CREATE INDEX idx_arbitration_audit_case ON arbitration_audit_trail(case_id);

-- ============================================
-- 10. FALSE POSITIVE MITIGATION TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS false_positive_patterns (
    id SERIAL PRIMARY KEY,
    pattern_type VARCHAR(50) NOT NULL, -- 'legitimate_collaboration', 'seasonal_override', 'crisis_authority', 'ai_assistance'
    description TEXT NOT NULL,
    detection_criteria JSONB NOT NULL,
    mitigation_action VARCHAR(100) NOT NULL,
    confidence_threshold DECIMAL(5, 4),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Insert default false positive patterns
INSERT INTO false_positive_patterns (pattern_type, description, detection_criteria, mitigation_action, confidence_threshold) VALUES
('legitimate_collaboration', 'Teams working together on same project', '{"same_project": true, "duration_days": ">14", "outcome_success": true}', 'suppress_alert', 0.85),
('seasonal_override', 'End-of-quarter override patterns', '{"time_pattern": "end_of_quarter", "frequency": "annual", "approval_rate": ">0.9"}', 'adjust_threshold', 0.80),
('crisis_authority', 'Emergency authority during recognized crisis', '{"phase": "CRISIS", "emergency_declared": true, "duration": "<7_days"}', 'allow_with_monitoring', 0.90),
('ai_assistance', 'AI providing decision support not replacement', '{"human_approval": true, "ai_role": "advisory", "escalation_rate": "<0.1"}', 'suppress_alert', 0.75)
ON CONFLICT DO NOTHING;

-- ============================================
-- 11. ANTI-OSCILLATION SAFEGUARDS TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS oscillation_events (
    id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL,
    oscillation_count INTEGER NOT NULL, -- Number of direction changes
    oscillation_period_hours DECIMAL(10, 2),
    severity VARCHAR(20) NOT NULL, -- 'LOW', 'MEDIUM', 'HIGH'
    safeguard_triggered VARCHAR(100), -- Which safeguard was activated
    action_taken TEXT,
    event_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS safeguard_activations (
    id SERIAL PRIMARY KEY,
    safeguard_type VARCHAR(50) NOT NULL, -- 'hysteresis_band', 'cooling_off', 'trend_confirmation', 'phase_lock'
    trigger_metric VARCHAR(100) NOT NULL,
    activation_reason TEXT NOT NULL,
    parameters_applied JSONB,
    activation_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    deactivation_time TIMESTAMP WITH TIME ZONE,
    effectiveness_score DECIMAL(5, 4)
);

CREATE INDEX idx_oscillation_events_metric ON oscillation_events(metric_name);
CREATE INDEX idx_oscillation_events_timestamp ON oscillation_events(event_timestamp);

-- ============================================
-- 12. MGM (MATHEMATICAL GOVERNANCE MODEL) TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS mgm_calculations (
    id SERIAL PRIMARY KEY,
    calculation_type VARCHAR(50) NOT NULL, -- 'authority_distribution', 'weight_drift', 'governance_entropy', 'ai_boundary', 'cross_risk'
    input_parameters JSONB NOT NULL,
    calculated_value DECIMAL(10, 6) NOT NULL,
    equation_used TEXT NOT NULL,
    confidence_interval JSONB,
    calculation_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_mgm_calculations_type ON mgm_calculations(calculation_type);
CREATE INDEX idx_mgm_calculations_timestamp ON mgm_calculations(calculation_timestamp);

-- ============================================
-- 13. ANORA (AI-NATIVE ORGANIZATION READY ARCHITECTURE) TABLES
-- ============================================

CREATE TABLE IF NOT EXISTS ai_authority_classifications (
    id SERIAL PRIMARY KEY,
    ai_system_id VARCHAR(100) NOT NULL,
    classification_level VARCHAR(10) NOT NULL, -- 'L0', 'L1', 'L2', 'L3', 'L4'
    classification_reason TEXT NOT NULL,
    human_oversight_required BOOLEAN NOT NULL,
    autonomous_decisions_allowed BOOLEAN NOT NULL,
    escalation_threshold DECIMAL(5, 4),
    classified_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP WITH TIME ZONE,
    next_review_at TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS co_governance_metrics (
    id SERIAL PRIMARY KEY,
    measurement_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    human_authority_score DECIMAL(5, 4) NOT NULL, -- H(t)
    ai_authority_score DECIMAL(5, 4) NOT NULL, -- AI(t)
    combined_score DECIMAL(5, 4) NOT NULL, -- H(t) ⊕ AI(t)
    human_reassertion_index DECIMAL(5, 4),
    ai_expansion_velocity DECIMAL(10, 6),
    boundary_violations_count INTEGER DEFAULT 0,
    human_override_rate DECIMAL(5, 4)
);

CREATE INDEX idx_ai_authority_system ON ai_authority_classifications(ai_system_id);
CREATE INDEX idx_co_governance_timestamp ON co_governance_metrics(measurement_timestamp);

-- ============================================
-- 14. UPDATE TRIGGERS FOR TIMESTAMP MAINTENANCE
-- ============================================

CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply update trigger to tables with updated_at
DROP TRIGGER IF EXISTS update_constitutional_invariants_timestamp ON constitutional_invariants;
CREATE TRIGGER update_constitutional_invariants_timestamp
    BEFORE UPDATE ON constitutional_invariants
    FOR EACH ROW
    EXECUTE FUNCTION update_timestamp();

-- ============================================
-- 15. MIGRATION METADATA
-- ============================================

INSERT INTO schema_migrations (version, applied_at, description) VALUES
('9.3.0', CURRENT_TIMESTAMP, 'IGF v9.3: Global Neutral Architecture with 7 Layers, MGM, and ANORA')
ON CONFLICT (version) DO NOTHING;

-- ============================================
-- MIGRATION COMPLETE
-- ============================================
