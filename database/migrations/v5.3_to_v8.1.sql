-- ============================================
-- Migration Script: v5.3 to v8.1
-- Universal Enterprise AI Architect
-- ============================================

-- This script migrates the database from v5.3 to v8.1

-- ============================================
-- STEP 1: Create new tables (if not exist)
-- ============================================

-- Enterprise Projects Table
CREATE TABLE IF NOT EXISTS enterprise_projects (
    project_id VARCHAR(100) PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL,
    project_type VARCHAR(50) NOT NULL,
    description TEXT,
    size VARCHAR(20) NOT NULL,
    impact VARCHAR(20) NOT NULL,
    team_size INTEGER DEFAULT 1,
    technologies JSONB DEFAULT '[]',
    budget DECIMAL(15,2),
    cloud_cost_monthly DECIMAL(15,2),
    timeline_months DECIMAL(5,2),
    stakeholders JSONB DEFAULT '[]',
    business_owner VARCHAR(100),
    technical_owner VARCHAR(100),
    dependencies JSONB DEFAULT '[]',
    compliance_required JSONB DEFAULT '[]',
    has_ai BOOLEAN DEFAULT false,
    has_sensitive_data BOOLEAN DEFAULT false,
    is_multi_team BOOLEAN DEFAULT false,
    data_classification VARCHAR(20) DEFAULT 'internal',
    risk_appetite VARCHAR(20) DEFAULT 'medium',
    governance_mode VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'INITIATED',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    completed_at TIMESTAMPTZ
);

-- Project Dependencies Table
CREATE TABLE IF NOT EXISTS project_dependencies (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    dependency_id VARCHAR(100) NOT NULL,
    dependency_type VARCHAR(50) NOT NULL,
    name VARCHAR(200) NOT NULL,
    version VARCHAR(50),
    description TEXT,
    status VARCHAR(20) DEFAULT 'active',
    criticality VARCHAR(20) DEFAULT 'medium',
    owner VARCHAR(100),
    owner_team VARCHAR(100),
    api_contract JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deprecated_at TIMESTAMPTZ,
    sunset_date TIMESTAMPTZ,
    UNIQUE(project_id, dependency_id)
);

-- Discovery Results Table
CREATE TABLE IF NOT EXISTS discovery_results (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    dimension VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'in_progress',
    depth VARCHAR(20) DEFAULT 'full',
    findings JSONB DEFAULT '{}',
    risks JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    score DECIMAL(5,2),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_by VARCHAR(100),
    UNIQUE(project_id, dimension)
);

-- Project Phases Table
CREATE TABLE IF NOT EXISTS project_phases (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    phase_number INTEGER NOT NULL,
    phase_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'NOT_STARTED',
    depth VARCHAR(20) DEFAULT 'full',
    dimensions JSONB DEFAULT '[]',
    deliverables JSONB DEFAULT '[]',
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    deadline_at TIMESTAMPTZ,
    approved_by VARCHAR(100),
    approved_at TIMESTAMPTZ,
    notes TEXT,
    blockers JSONB DEFAULT '[]',
    UNIQUE(project_id, phase_number)
);

-- Security Champions Table
CREATE TABLE IF NOT EXISTS security_champions (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    team_id VARCHAR(100) NOT NULL,
    certification VARCHAR(100),
    certified_at TIMESTAMPTZ,
    certification_expires_at TIMESTAMPTZ,
    status VARCHAR(20) DEFAULT 'active',
    training_completed JSONB DEFAULT '[]',
    training_required JSONB DEFAULT '[]',
    reviews_completed INTEGER DEFAULT 0,
    last_activity_at TIMESTAMPTZ,
    UNIQUE(user_id, team_id)
);

-- FinOps Metrics Table
CREATE TABLE IF NOT EXISTS finops_metrics (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    compute_cost DECIMAL(15,2) DEFAULT 0,
    storage_cost DECIMAL(15,2) DEFAULT 0,
    network_cost DECIMAL(15,2) DEFAULT 0,
    data_transfer_cost DECIMAL(15,2) DEFAULT 0,
    other_cost DECIMAL(15,2) DEFAULT 0,
    reserved_instance_savings DECIMAL(15,2) DEFAULT 0,
    spot_instance_savings DECIMAL(15,2) DEFAULT 0,
    total_cost DECIMAL(15,2),
    cost_per_transaction DECIMAL(15,6),
    tagging_compliance_rate DECIMAL(5,2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- AI Models Table
CREATE TABLE IF NOT EXISTS ai_models (
    id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) REFERENCES enterprise_projects(project_id) ON DELETE CASCADE,
    model_id VARCHAR(100) NOT NULL,
    model_name VARCHAR(200) NOT NULL,
    model_type VARCHAR(50),
    version VARCHAR(50),
    previous_version VARCHAR(50),
    risk_classification VARCHAR(20),
    impact_area VARCHAR(100),
    bias_test_results JSONB,
    explainability_results JSONB,
    performance_results JSONB,
    drift_threshold DECIMAL(5,4),
    last_drift_check TIMESTAMPTZ,
    drift_status VARCHAR(20),
    status VARCHAR(20) DEFAULT 'development',
    deployed_at TIMESTAMPTZ,
    deprecated_at TIMESTAMPTZ,
    approved_by VARCHAR(100),
    approved_at TIMESTAMPTZ,
    review_required BOOLEAN DEFAULT true,
    UNIQUE(project_id, model_id)
);

-- Pattern Registry Table
CREATE TABLE IF NOT EXISTS pattern_registry (
    id SERIAL PRIMARY KEY,
    pattern_id VARCHAR(100) NOT NULL UNIQUE,
    pattern_name VARCHAR(200) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    problem_solved TEXT,
    solution TEXT,
    use_cases JSONB DEFAULT '[]',
    technologies JSONB DEFAULT '[]',
    author VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    version VARCHAR(50),
    times_cited INTEGER DEFAULT 0,
    times_reused INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active',
    maturity_level VARCHAR(20),
    tags JSONB DEFAULT '[]'
);

-- Maturity Assessments Table
CREATE TABLE IF NOT EXISTS maturity_assessments (
    id SERIAL PRIMARY KEY,
    entity_id VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    assessment_date DATE NOT NULL,
    process_maturity INTEGER,
    technology_maturity INTEGER,
    people_maturity INTEGER,
    governance_maturity INTEGER,
    security_maturity INTEGER,
    overall_maturity_level VARCHAR(50),
    overall_score DECIMAL(5,2),
    strengths JSONB DEFAULT '[]',
    weaknesses JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    next_assessment_date DATE,
    target_level VARCHAR(50),
    assessed_by VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Integration Config Table
CREATE TABLE IF NOT EXISTS integration_config (
    id SERIAL PRIMARY KEY,
    integration_name VARCHAR(100) NOT NULL,
    integration_type VARCHAR(50) NOT NULL,
    config JSONB NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    last_sync_at TIMESTAMPTZ,
    last_sync_status VARCHAR(20),
    health_status VARCHAR(20) DEFAULT 'healthy'
);

-- ============================================
-- STEP 2: Create indexes
-- ============================================

CREATE INDEX IF NOT EXISTS idx_project_status ON enterprise_projects(status, created_at);
CREATE INDEX IF NOT EXISTS idx_project_type ON enterprise_projects(project_type);
CREATE INDEX IF NOT EXISTS idx_project_mode ON enterprise_projects(governance_mode);
CREATE INDEX IF NOT EXISTS idx_project_team ON enterprise_projects(team_size);

CREATE INDEX IF NOT EXISTS idx_dep_project ON project_dependencies(project_id, status);
CREATE INDEX IF NOT EXISTS idx_dep_type ON project_dependencies(dependency_type);
CREATE INDEX IF NOT EXISTS idx_dep_criticality ON project_dependencies(criticality);

CREATE INDEX IF NOT EXISTS idx_discovery_project ON discovery_results(project_id, dimension);
CREATE INDEX IF NOT EXISTS idx_discovery_status ON discovery_results(status);

CREATE INDEX IF NOT EXISTS idx_phase_project ON project_phases(project_id, phase_number);
CREATE INDEX IF NOT EXISTS idx_phase_status ON project_phases(status);

CREATE INDEX IF NOT EXISTS idx_security_champion_team ON security_champions(team_id, status);

CREATE INDEX IF NOT EXISTS idx_finops_project ON finops_metrics(project_id, period_start);
CREATE INDEX IF NOT EXISTS idx_finops_period ON finops_metrics(period_start, period_end);

CREATE INDEX IF NOT EXISTS idx_ai_model_project ON ai_models(project_id, status);
CREATE INDEX IF NOT EXISTS idx_ai_risk ON ai_models(risk_classification);

CREATE INDEX IF NOT EXISTS idx_pattern_category ON pattern_registry(category, status);
CREATE INDEX IF NOT EXISTS idx_pattern_cited ON pattern_registry(times_cited DESC);

CREATE INDEX IF NOT EXISTS idx_maturity_entity ON maturity_assessments(entity_id, entity_type, assessment_date DESC);

CREATE INDEX IF NOT EXISTS idx_integration_type ON integration_config(integration_type, status);

-- ============================================
-- STEP 3: Create triggers
-- ============================================

-- Update project timestamp trigger
CREATE OR REPLACE FUNCTION update_project_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_project_timestamp ON enterprise_projects;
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

DROP TRIGGER IF EXISTS trigger_update_dependency_timestamp ON project_dependencies;
CREATE TRIGGER trigger_update_dependency_timestamp
    BEFORE UPDATE ON project_dependencies
    FOR EACH ROW
    EXECUTE FUNCTION update_dependency_timestamp();

-- ============================================
-- STEP 4: Insert default data
-- ============================================

-- Insert default integration configs (if not exist)
INSERT INTO integration_config (integration_name, integration_type, config, status) 
SELECT 'Slack', 'slack', '{"webhook_url": "", "channel": "#ai-governance"}', 'active'
WHERE NOT EXISTS (SELECT 1 FROM integration_config WHERE integration_name = 'Slack');

INSERT INTO integration_config (integration_name, integration_type, config, status) 
SELECT 'Jira', 'jira', '{"base_url": "", "project_key": ""}', 'active'
WHERE NOT EXISTS (SELECT 1 FROM integration_config WHERE integration_name = 'Jira');

INSERT INTO integration_config (integration_name, integration_type, config, status) 
SELECT 'ServiceNow', 'servicenow', '{"instance_url": "", "table": "incident"}', 'active'
WHERE NOT EXISTS (SELECT 1 FROM integration_config WHERE integration_name = 'ServiceNow');

-- Insert initial patterns (if not exist)
INSERT INTO pattern_registry (pattern_id, pattern_name, category, description, problem_solved, solution, status, maturity_level)
SELECT 'PATTERN-001', 'Microservices Communication', 'architecture', 'Pattern for inter-service communication', 'Services need to communicate reliably', 'Use message queues or API gateways', 'active', 'proven'
WHERE NOT EXISTS (SELECT 1 FROM pattern_registry WHERE pattern_id = 'PATTERN-001');

INSERT INTO pattern_registry (pattern_id, pattern_name, category, description, problem_solved, solution, status, maturity_level)
SELECT 'PATTERN-002', 'Human-in-the-Loop', 'governance', 'Pattern for human oversight of AI', 'AI decisions require human approval', 'Queue decisions for human review before execution', 'active', 'proven'
WHERE NOT EXISTS (SELECT 1 FROM pattern_registry WHERE pattern_id = 'PATTERN-002');

-- ============================================
-- STEP 5: Migrate existing data (if applicable)
-- ============================================

-- If there are existing projects in old table, you may need to migrate them
-- This is a placeholder for custom migration logic
-- Example: INSERT INTO enterprise_projects (...)

-- ============================================
-- Verification
-- ============================================

SELECT 'Migration completed successfully' as status;
SELECT COUNT(*) as new_tables_created FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN (
    'enterprise_projects', 'project_dependencies', 'discovery_results',
    'project_phases', 'security_champions', 'finops_metrics',
    'ai_models', 'pattern_registry', 'maturity_assessments',
    'integration_config'
);
