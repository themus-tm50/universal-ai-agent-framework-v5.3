-- Migration: v8.1 to v9.0
-- Description: Self-Enforcing Governance OS - Data Model, State Machine, Telemetry Layer
-- Version: 9.0.0
-- Date: 2026-02-14
-- Author: สุรศักดิ์ ศรีสะอาด

-- ============================================
-- PART 1: GOVERNANCE ENTITY TABLES
-- ============================================

DROP TABLE IF EXISTS governance_entity_relationships CASCADE;
DROP TABLE IF EXISTS governance_kpi_history CASCADE;
DROP TABLE IF EXISTS governance_kpis CASCADE;
DROP TABLE IF EXISTS governance_models CASCADE;
DROP TABLE IF EXISTS governance_risks CASCADE;
DROP TABLE IF EXISTS governance_controls CASCADE;
DROP TABLE IF EXISTS governance_state_transitions CASCADE;
DROP TABLE IF EXISTS governance_state_machine_definitions CASCADE;
DROP TABLE IF EXISTS governance_telemetry_dashboards CASCADE;
DROP TABLE IF EXISTS governance_telemetry_widgets CASCADE;
DROP TABLE IF EXISTS governance_violations CASCADE;
DROP TABLE IF EXISTS governance_remediation_actions CASCADE;

-- 1.1 CONTROLS TABLE
CREATE TABLE governance_controls (
    id SERIAL PRIMARY KEY,
    control_id VARCHAR(20) UNIQUE NOT NULL,
    control_name VARCHAR(200) NOT NULL,
    control_type VARCHAR(20) NOT NULL CHECK (control_type IN ('Preventive', 'Detective', 'Corrective', 'Compensating', 'Deterrent')),
    control_category VARCHAR(20) NOT NULL CHECK (control_category IN ('Security', 'Compliance', 'Operational', 'Financial', 'Technical', 'Governance')),
    description TEXT NOT NULL,
    owner_user_id VARCHAR(50) NOT NULL,
    owner_name VARCHAR(100) NOT NULL,
    owner_email VARCHAR(100) NOT NULL,
    owner_role VARCHAR(100),
    status VARCHAR(20) NOT NULL DEFAULT 'Draft' CHECK (status IN ('Draft', 'Approved', 'Active', 'Violated', 'Remediated', 'Archived')),
    previous_status VARCHAR(20),
    status_changed_at TIMESTAMP,
    status_changed_by VARCHAR(50),
    effectiveness_rating INTEGER CHECK (effectiveness_rating BETWEEN 1 AND 5),
    evidence_location TEXT,
    automation_level VARCHAR(20),
    test_frequency VARCHAR(20),
    last_tested TIMESTAMP,
    next_test_due TIMESTAMP,
    related_risks JSONB DEFAULT '[]',
    related_policies JSONB DEFAULT '[]',
    compliance_mappings JSONB DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(50) NOT NULL,
    updated_by VARCHAR(50),
    version VARCHAR(10) DEFAULT '1.0.0',
    state_history JSONB DEFAULT '[]',
    pending_transitions JSONB DEFAULT '[]'
);

CREATE INDEX idx_controls_status ON governance_controls(status);
CREATE INDEX idx_controls_category ON governance_controls(control_category);

-- 1.2 AI MODELS TABLE
CREATE TABLE governance_models (
    id SERIAL PRIMARY KEY,
    model_id VARCHAR(20) UNIQUE NOT NULL,
    model_name VARCHAR(200) NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    model_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    owner_user_id VARCHAR(50) NOT NULL,
    owner_name VARCHAR(100) NOT NULL,
    owner_email VARCHAR(100) NOT NULL,
    owner_role VARCHAR(100),
    owner_team VARCHAR(100),
    risk_tier VARCHAR(10) NOT NULL CHECK (risk_tier IN ('Low', 'Medium', 'High', 'Critical')),
    approval_status VARCHAR(20) NOT NULL DEFAULT 'Draft',
    approval_workflow JSONB DEFAULT '{}',
    bias_testing JSONB DEFAULT '{}',
    performance_metrics JSONB DEFAULT '{}',
    monitoring_config JSONB DEFAULT '{}',
    related_controls JSONB DEFAULT '[]',
    related_risks JSONB DEFAULT '[]',
    deployment_info JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(50) NOT NULL,
    state_history JSONB DEFAULT '[]'
);

CREATE INDEX idx_models_status ON governance_models(approval_status);
CREATE INDEX idx_models_risk_tier ON governance_models(risk_tier);

-- 1.3 RISKS TABLE
CREATE TABLE governance_risks (
    id SERIAL PRIMARY KEY,
    risk_id VARCHAR(20) UNIQUE NOT NULL,
    risk_name VARCHAR(200) NOT NULL,
    risk_category VARCHAR(20) NOT NULL,
    description TEXT NOT NULL,
    risk_owner_user_id VARCHAR(50) NOT NULL,
    risk_owner_name VARCHAR(100) NOT NULL,
    risk_owner_email VARCHAR(100) NOT NULL,
    risk_owner_role VARCHAR(100),
    probability INTEGER CHECK (probability BETWEEN 1 AND 5),
    impact INTEGER CHECK (impact BETWEEN 1 AND 5),
    risk_score INTEGER,
    risk_level VARCHAR(10),
    status VARCHAR(20) NOT NULL DEFAULT 'Draft',
    mitigation_strategy VARCHAR(20),
    mitigation_actions JSONB DEFAULT '[]',
    residual_risk_score INTEGER,
    residual_risk_level VARCHAR(10),
    related_controls JSONB DEFAULT '[]',
    related_assets JSONB DEFAULT '[]',
    review_frequency VARCHAR(20),
    last_reviewed TIMESTAMP,
    next_review_due TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(50) NOT NULL,
    updated_by VARCHAR(50),
    version VARCHAR(10) DEFAULT '1.0.0',
    state_history JSONB DEFAULT '[]'
);

CREATE INDEX idx_risks_status ON governance_risks(status);
CREATE INDEX idx_risks_level ON governance_risks(risk_level);

-- 1.4 KPIS TABLE
CREATE TABLE governance_kpis (
    id SERIAL PRIMARY KEY,
    kpi_id VARCHAR(20) UNIQUE NOT NULL,
    kpi_name VARCHAR(200) NOT NULL,
    kpi_category VARCHAR(20) NOT NULL,
    description TEXT NOT NULL,
    metric_definition JSONB NOT NULL,
    current_value DECIMAL(15, 4),
    target_value DECIMAL(15, 4) NOT NULL,
    threshold_config JSONB NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Draft',
    data_source JSONB NOT NULL,
    owner_user_id VARCHAR(50) NOT NULL,
    owner_name VARCHAR(100) NOT NULL,
    owner_email VARCHAR(100) NOT NULL,
    owner_role VARCHAR(100),
    escalation_config JSONB DEFAULT '{}',
    related_controls JSONB DEFAULT '[]',
    related_risks JSONB DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(50) NOT NULL,
    updated_by VARCHAR(50),
    version VARCHAR(10) DEFAULT '1.0.0',
    state_history JSONB DEFAULT '[]'
);

CREATE INDEX idx_kpis_status ON governance_kpis(status);
CREATE INDEX idx_kpis_category ON governance_kpis(kpi_category);

-- 1.5 STATE TRANSITIONS TABLE
CREATE TABLE governance_state_transitions (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(20) NOT NULL,
    entity_id VARCHAR(20) NOT NULL,
    from_state VARCHAR(20) NOT NULL,
    to_state VARCHAR(20) NOT NULL,
    trigger_event VARCHAR(50) NOT NULL,
    transition_reason TEXT,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    executed_by VARCHAR(50)
);

CREATE INDEX idx_transitions_entity ON governance_state_transitions(entity_type, entity_id);

-- 1.6 TELEMETRY DASHBOARDS TABLE
CREATE TABLE governance_telemetry_dashboards (
    id SERIAL PRIMARY KEY,
    dashboard_id VARCHAR(20) UNIQUE NOT NULL,
    dashboard_name VARCHAR(100) NOT NULL,
    description TEXT,
    dashboard_type VARCHAR(30) NOT NULL,
    created_by VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_default BOOLEAN DEFAULT false
);

CREATE INDEX idx_dashboards_type ON governance_telemetry_dashboards(dashboard_type);

-- 1.7 TELEMETRY WIDGETS TABLE
CREATE TABLE governance_telemetry_widgets (
    id SERIAL PRIMARY KEY,
    widget_id VARCHAR(20) UNIQUE NOT NULL,
    dashboard_id VARCHAR(20) NOT NULL,
    widget_name VARCHAR(100) NOT NULL,
    widget_type VARCHAR(30) NOT NULL,
    position_x INTEGER NOT NULL,
    position_y INTEGER NOT NULL,
    width INTEGER NOT NULL,
    height INTEGER NOT NULL,
    data_source JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_widgets_dashboard ON governance_telemetry_widgets(dashboard_id);

-- 1.8 VIOLATIONS TABLE
CREATE TABLE governance_violations (
    id SERIAL PRIMARY KEY,
    violation_id VARCHAR(20) UNIQUE NOT NULL,
    entity_type VARCHAR(20) NOT NULL,
    entity_id VARCHAR(20) NOT NULL,
    violation_type VARCHAR(50) NOT NULL,
    severity VARCHAR(10) NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
    description TEXT NOT NULL,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'Open'
);

CREATE INDEX idx_violations_entity ON governance_violations(entity_type, entity_id);
CREATE INDEX idx_violations_status ON governance_violations(status);
CREATE INDEX idx_violations_severity ON governance_violations(severity);

-- ============================================
-- PART 2: FUNCTIONS & TRIGGERS
-- ============================================

-- UPDATE TIMESTAMP FUNCTION
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- CREATE TRIGGERS
CREATE TRIGGER update_controls_updated_at BEFORE UPDATE ON governance_controls
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_risks_updated_at BEFORE UPDATE ON governance_risks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_models_updated_at BEFORE UPDATE ON governance_models
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_kpis_updated_at BEFORE UPDATE ON governance_kpis
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_dashboards_updated_at BEFORE UPDATE ON governance_telemetry_dashboards
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_widgets_updated_at BEFORE UPDATE ON governance_telemetry_widgets
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_violations_updated_at BEFORE UPDATE ON governance_violations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- MIGRATION COMPLETE
-- ============================================
