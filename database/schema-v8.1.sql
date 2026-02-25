-- ============================================
-- UNIVERSAL ENTERPRISE AI ARCHITECT v8.1
-- Database Schema - Enterprise Extensions
-- ============================================

-- ============================================
-- ENTERPRISE PROJECTS (NEW v8.1)
-- ============================================

CREATE TABLE enterprise_projects (
    project_id VARCHAR(100) PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL,
    project_type VARCHAR(50) NOT NULL,
    description TEXT,
    
    -- Project Characteristics
    size VARCHAR(20) NOT NULL,
    impact VARCHAR(20) NOT NULL,
    team_size INTEGER DEFAULT 1,
    
    -- Technical Details
    technologies JSONB DEFAULT '[]',
    
    -- Financial
    budget DECIMAL(15,2),
    cloud_cost_monthly DECIMAL(15,2),
    timeline_months DECIMAL(5,2),
    
    -- Stakeholders
    stakeholders JSONB DEFAULT '[]',
    business_owner VARCHAR(100),
    technical_owner VARCHAR(100),
    
    -- Dependencies
    dependencies JSONB DEFAULT '[]',
    
    -- Compliance
    compliance_required JSONB DEFAULT '[]',
    has_ai BOOLEAN DEFAULT false,
    has_sensitive_data BOOLEAN DEFAULT false,
    is_multi_team BOOLEAN DEFAULT false,
    data_classification VARCHAR(20) DEFAULT 'internal',
    risk_appetite VARCHAR(20) DEFAULT 'medium',
    
    -- Governance
    governance_mode VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'INITIATED',
    
    -- Metadata
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    completed_at TIMESTAMPTZ
);

CREATE INDEX idx_project_status ON enterprise_projects(status, created_at);
CREATE INDEX idx_project_type ON enterprise_projects(project_type);
CREATE INDEX idx_project_mode ON enterprise_projects(governance_mode);
CREATE INDEX idx_project_team ON enterprise_projects(team_size);

-- ============================================
-- PROJECT DEPENDENCIES (NEW v8.1)
-- ============================================

CREATE TABLE project_dependencies (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    dependency_id VARCHAR(100) NOT NULL,
    
    -- Dependency Details
    dependency_type VARCHAR(50) NOT NULL,  -- api, library, service, data, other
    name VARCHAR(200) NOT NULL,
    version VARCHAR(50),
    description TEXT,
    
    -- Status & Criticality
    status VARCHAR(20) DEFAULT 'active',
    criticality VARCHAR(20) DEFAULT 'medium',  -- low, medium, high, critical
    
    -- Ownership
    owner VARCHAR(100),
    owner_team VARCHAR(100),
    
    -- API Contract (for service dependencies)
    api_contract JSONB,
    
    -- Lifecycle
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deprecated_at TIMESTAMPTZ,
    sunset_date TIMESTAMPTZ,
    
    UNIQUE(project_id, dependency_id)
);

CREATE INDEX idx_dep_project ON project_dependencies(project_id, status);
CREATE INDEX idx_dep_type ON project_dependencies(dependency_type);
CREATE INDEX idx_dep_criticality ON project_dependencies(criticality);

-- ============================================
-- DISCOVERY RESULTS (NEW v8.1)
-- ============================================

CREATE TABLE discovery_results (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    
    -- Discovery Info
    dimension VARCHAR(50) NOT NULL,  -- technical, process, data, security, business, risk, organizational
    status VARCHAR(20) DEFAULT 'in_progress',
    depth VARCHAR(20) DEFAULT 'full',
    
    -- Results
    findings JSONB DEFAULT '{}',
    risks JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    score DECIMAL(5,2),
    
    -- Metadata
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_by VARCHAR(100),
    
    UNIQUE(project_id, dimension)
);

CREATE INDEX idx_discovery_project ON discovery_results(project_id, dimension);
CREATE INDEX idx_discovery_status ON discovery_results(status);

-- ============================================
-- PHASE TRACKING (NEW v8.1)
-- ============================================

CREATE TABLE project_phases (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    
    -- Phase Info
    phase_number INTEGER NOT NULL,
    phase_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'NOT_STARTED',
    depth VARCHAR(20) DEFAULT 'full',
    
    -- Dimensions covered
    dimensions JSONB DEFAULT '[]',
    
    -- Deliverables
    deliverables JSONB DEFAULT '[]',
    
    -- Timing
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    deadline_at TIMESTAMPTZ,
    
    -- Approval
    approved_by VARCHAR(100),
    approved_at TIMESTAMPTZ,
    
    -- Metadata
    notes TEXT,
    blockers JSONB DEFAULT '[]',
    
    UNIQUE(project_id, phase_number)
);

CREATE INDEX idx_phase_project ON project_phases(project_id, phase_number);
CREATE INDEX idx_phase_status ON project_phases(status);

-- ============================================
-- SECURITY CHAMPIONS (NEW v8.1)
-- ============================================

CREATE TABLE security_champions (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    team_id VARCHAR(100) NOT NULL,
    
    -- Certification
    certification VARCHAR(100),
    certified_at TIMESTAMPTZ,
    certification_expires_at TIMESTAMPTZ,
    
    -- Status
    status VARCHAR(20) DEFAULT 'active',
    
    -- Training
    training_completed JSONB DEFAULT '[]',
    training_required JSONB DEFAULT '[]',
    
    -- Activity
    reviews_completed INTEGER DEFAULT 0,
    last_activity_at TIMESTAMPTZ,
    
    UNIQUE(user_id, team_id)
);

CREATE INDEX idx_security_champion_team ON security_champions(team_id, status);

-- ============================================
-- FINOPS TRACKING (NEW v8.1)
-- ============================================

CREATE TABLE finops_metrics (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    
    -- Period
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    
    -- Costs
    compute_cost DECIMAL(15,2) DEFAULT 0,
    storage_cost DECIMAL(15,2) DEFAULT 0,
    network_cost DECIMAL(15,2) DEFAULT 0,
    data_transfer_cost DECIMAL(15,2) DEFAULT 0,
    other_cost DECIMAL(15,2) DEFAULT 0,
    
    -- Savings
    reserved_instance_savings DECIMAL(15,2) DEFAULT 0,
    spot_instance_savings DECIMAL(15,2) DEFAULT 0,
    
    -- Metrics
    total_cost DECIMAL(15,2) GENERATED ALWAYS AS (compute_cost + storage_cost + network_cost + data_transfer_cost + other_cost) STORED,
    cost_per_transaction DECIMAL(15,6),
    
    -- Tags Compliance
    tagging_compliance_rate DECIMAL(5,2),
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_finops_project ON finops_metrics(project_id, period_start);
CREATE INDEX idx_finops_period ON finops_metrics(period_start, period_end);

-- ============================================
-- AI GOVERNANCE (NEW v8.1)
-- ============================================

CREATE TABLE ai_models (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    
    -- Model Info
    model_id VARCHAR(100) NOT NULL,
    model_name VARCHAR(200) NOT NULL,
    model_type VARCHAR(50),  -- classification, regression, nlp, etc.
    
    -- Versioning
    version VARCHAR(50),
    previous_version VARCHAR(50),
    
    -- Risk Classification
    risk_classification VARCHAR(20),  -- low, medium, high, critical
    impact_area VARCHAR(100),  -- customer_service, recommendations, etc.
    
    -- Testing
    bias_test_results JSONB,
    explainability_results JSONB,
    performance_results JSONB,
    
    -- Drift Detection
    drift_threshold DECIMAL(5,4),
    last_drift_check TIMESTAMPTZ,
    drift_status VARCHAR(20),
    
    -- Status
    status VARCHAR(20) DEFAULT 'development',  -- development, staging, production, deprecated
    deployed_at TIMESTAMPTZ,
    deprecated_at TIMESTAMPTZ,
    
    -- Governance
    approved_by VARCHAR(100),
    approved_at TIMESTAMPTZ,
    review_required BOOLEAN DEFAULT true,
    
    UNIQUE(project_id, model_id)
);

CREATE INDEX idx_ai_model_project ON ai_models(project_id, status);
CREATE INDEX idx_ai_risk ON ai_models(risk_classification);

-- ============================================
-- PATTERN REGISTRY (NEW v8.1)
-- ============================================

CREATE TABLE pattern_registry (
    id SERIAL PRIMARY KEY,
    pattern_id VARCHAR(100) NOT NULL UNIQUE,
    pattern_name VARCHAR(200) NOT NULL,
    category VARCHAR(50) NOT NULL,  -- architecture, security, integration, etc.
    
    -- Description
    description TEXT,
    problem_solved TEXT,
    solution TEXT,
    
    -- Context
    use_cases JSONB DEFAULT '[]',
    technologies JSONB DEFAULT '[]',
    
    -- Metadata
    author VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    version VARCHAR(50),
    
    -- Usage Tracking
    times_cited INTEGER DEFAULT 0,
    times_reused INTEGER DEFAULT 0,
    
    -- Status
    status VARCHAR(20) DEFAULT 'active',  -- active, deprecated, experimental
    
    -- Classification
    maturity_level VARCHAR(20),  -- proven, emerging, experimental
    tags JSONB DEFAULT '[]'
);

CREATE INDEX idx_pattern_category ON pattern_registry(category, status);
CREATE INDEX idx_pattern_cited ON pattern_registry(times_cited DESC);

-- ============================================
-- MATURITY ASSESSMENT (NEW v8.1)
-- ============================================

CREATE TABLE maturity_assessments (
    id SERIAL PRIMARY KEY,
    entity_id VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,  -- team, organization, project
    
    -- Assessment
    assessment_date DATE NOT NULL,
    
    -- Dimensions
    process_maturity INTEGER,  -- 1-5
    technology_maturity INTEGER,
    people_maturity INTEGER,
    governance_maturity INTEGER,
    security_maturity INTEGER,
    
    -- Overall
    overall_maturity_level VARCHAR(50),
    overall_score DECIMAL(5,2),
    
    -- Recommendations
    strengths JSONB DEFAULT '[]',
    weaknesses JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    
    -- Roadmap
    next_assessment_date DATE,
    target_level VARCHAR(50),
    
    assessed_by VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_maturity_entity ON maturity_assessments(entity_id, entity_type, assessment_date DESC);

-- ============================================
-- INTEGRATION CONFIG (NEW v8.1)
-- ============================================

CREATE TABLE integration_config (
    id SERIAL PRIMARY KEY,
    integration_name VARCHAR(100) NOT NULL,
    integration_type VARCHAR(50) NOT NULL,  -- jira, servicenow, slack, teams, cicd
    
    -- Configuration
    config JSONB NOT NULL,
    
    -- Status
    status VARCHAR(20) DEFAULT 'active',
    
    -- Metadata
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    
    -- Health
    last_sync_at TIMESTAMPTZ,
    last_sync_status VARCHAR(20),
    health_status VARCHAR(20) DEFAULT 'healthy'
);

CREATE INDEX idx_integration_type ON integration_config(integration_type, status);

-- ============================================
-- INITIAL DATA
-- ============================================

-- Insert default integration configs
INSERT INTO integration_config (integration_name, integration_type, config, status) VALUES
    ('Slack', 'slack', '{"webhook_url": "", "channel": "#ai-governance"}', 'active'),
    ('Jira', 'jira', '{"base_url": "", "project_key": ""}', 'active'),
    ('ServiceNow', 'servicenow', '{"instance_url": "", "table": "incident"}', 'active');

-- Insert initial pattern
INSERT INTO pattern_registry (pattern_id, pattern_name, category, description, problem_solved, solution, status, maturity_level) VALUES
    ('PATTERN-001', 'Microservices Communication', 'architecture', 'Pattern for inter-service communication', 'Services need to communicate reliably', 'Use message queues or API gateways', 'active', 'proven'),
    ('PATTERN-002', 'Human-in-the-Loop', 'governance', 'Pattern for human oversight of AI', 'AI decisions require human approval', 'Queue decisions for human review before execution', 'active', 'proven');

-- Insert initial security champion training requirements
INSERT INTO security_champions (user_id, team_id, training_required) VALUES
    ('system', 'all', '["OWASP Top 10", "Secure Coding", "Threat Modeling"]');

-- ============================================
-- FUNCTIONS & TRIGGERS
-- ============================================

-- Update project timestamp trigger
CREATE OR REPLACE FUNCTION update_project_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_project_timestamp
    BEFORE UPDATE ON enterprise_projects
    FOR EACH ROW
    EXECUTE FUNCTION update_project_timestamp();

-- Update dependency timestamp trigger
CREATE OR REPLACE FUNCTION update_dependency_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_dependency_timestamp
    BEFORE UPDATE ON project_dependencies
    FOR EACH ROW
    EXECUTE FUNCTION update_dependency_timestamp();

-- Auto-update pattern citation count
CREATE OR REPLACE FUNCTION update_pattern_citation()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE pattern_registry
    SET times_cited = times_cited + 1,
        updated_at = NOW()
    WHERE pattern_id = NEW.pattern_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Calculate project maturity score
CREATE OR REPLACE FUNCTION calculate_maturity_score(
    p_process INTEGER,
    p_technology INTEGER,
    p_people INTEGER,
    p_governance INTEGER,
    p_security INTEGER
)
RETURNS DECIMAL(5,2) AS $$
BEGIN
    RETURN (
        COALESCE(p_process, 0) +
        COALESCE(p_technology, 0) +
        COALESCE(p_people, 0) +
        COALESCE(p_governance, 0) +
        COALESCE(p_security, 0)
    ) / 5.0 * 20.0;  -- Convert 1-5 scale to 0-100
END;
$$ LANGUAGE plpgsql;

-- Grant permissions (adjust as needed for your setup)
-- GRANT SELECT ON ALL TABLES TO PUBLIC;
-- GRANT USAGE ON ALL SEQUENCES TO PUBLIC;

-- ============================================
-- COMMENTS
-- ============================================

COMMENT ON TABLE enterprise_projects IS 'Main table for enterprise projects in Universal Enterprise AI Architect v8.1';
COMMENT ON TABLE project_dependencies IS 'Cross-project and cross-team dependencies';
COMMENT ON TABLE discovery_results IS 'Results from Phase 1 discovery across 7 dimensions';
COMMENT ON TABLE project_phases IS 'Phase tracking for each project';
COMMENT ON TABLE security_champions IS 'Security Champion Program tracking';
COMMENT ON TABLE finops_metrics IS 'FinOps cost tracking per project';
COMMENT ON TABLE ai_models IS 'AI Model Registry for AI Governance';
COMMENT ON TABLE pattern_registry IS 'Reusable solution patterns';
COMMENT ON TABLE maturity_assessments IS 'Team/Organization maturity assessments';
COMMENT ON TABLE integration_config IS 'External system integration configuration';
