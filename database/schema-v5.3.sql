-- ============================================
-- UNIVERSAL AI-AGENT FRAMEWORK v5.3
-- Complete Database Schema with Audit & HITL
-- ============================================

-- 1. Policy Management
CREATE TABLE policy_versions (
    id SERIAL PRIMARY KEY,
    version VARCHAR(50) NOT NULL UNIQUE,
    content JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    signature VARCHAR(256),
    is_active BOOLEAN DEFAULT false,
    activated_at TIMESTAMPTZ
);

CREATE INDEX idx_policy_active ON policy_versions(is_active) WHERE is_active = true;

-- 2. Decision Signatures (Existing + Enhanced)
CREATE TABLE decision_signatures (
    decision_id VARCHAR(100) PRIMARY KEY,
    policy_version VARCHAR(50) REFERENCES policy_versions(version),
    agent_id VARCHAR(100) NOT NULL,
    agent_type VARCHAR(50) NOT NULL,
    input_hash VARCHAR(64) NOT NULL,
    output_hash VARCHAR(64) NOT NULL,
    confidence_breakdown JSONB NOT NULL,
    signature TEXT NOT NULL,
    key_version VARCHAR(50),  -- NEW: For key rotation tracking
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,   -- NEW: Signature expiration
    revoked BOOLEAN DEFAULT false  -- NEW: For emergency revocation
);

CREATE INDEX idx_decision_agent ON decision_signatures(agent_id, created_at);
CREATE INDEX idx_decision_policy ON decision_signatures(policy_version);

-- 3. Calibration Log (Existing + Enhanced)
CREATE TABLE calibration_log (
    id SERIAL PRIMARY KEY,
    decision_id VARCHAR(100) REFERENCES decision_signatures(decision_id),
    raw_confidence FLOAT NOT NULL,
    calibrated_confidence FLOAT NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    context JSONB,
    actual_outcome BOOLEAN,  -- NULL until known
    outcome_recorded_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_calibration_model ON calibration_log(model_name, created_at);
CREATE INDEX idx_calibration_outcome ON calibration_log(actual_outcome) WHERE actual_outcome IS NULL;

-- 4. AUDIT TRAIL (NEW - P0 Critical)
CREATE TABLE audit_trail (
    id BIGSERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    trace_id VARCHAR(100) NOT NULL,  -- Distributed tracing ID
    
    -- Actor Information
    actor_type VARCHAR(20) CHECK (actor_type IN ('AI_AGENT', 'HUMAN', 'SYSTEM')),
    actor_id VARCHAR(100) NOT NULL,
    actor_role VARCHAR(50),
    
    -- Action Details
    action VARCHAR(100) NOT NULL,  -- generate_component, modify_tokens, approve_decision, etc.
    action_category VARCHAR(50) CHECK (action_category IN ('CREATE', 'READ', 'UPDATE', 'DELETE', 'EXECUTE', 'APPROVE', 'REJECT')),
    
    -- Resource Information
    resource_type VARCHAR(50) NOT NULL,  -- design_token, component, decision, policy
    resource_id VARCHAR(100),
    resource_location TEXT,  -- File path, URL, etc.
    
    -- State Changes
    before_state JSONB,
    after_state JSONB,
    diff_summary JSONB,  -- Computed diff for quick review
    
    -- Context
    policy_version VARCHAR(50) REFERENCES policy_versions(version),
    decision_signature_id VARCHAR(100) REFERENCES decision_signatures(decision_id),
    session_id VARCHAR(100),
    ip_address INET,
    user_agent TEXT,
    request_id VARCHAR(100),
    
    -- Compliance & Governance
    compliance_tags TEXT[],  -- GDPR, SOC2, ISO27001
    data_classification VARCHAR(20) CHECK (data_classification IN ('PUBLIC', 'INTERNAL', 'CONFIDENTIAL', 'RESTRICTED')),
    retention_until TIMESTAMPTZ,  -- Auto-deletion for GDPR
    
    -- Human Review (if applicable)
    reviewed_by VARCHAR(100),
    reviewed_at TIMESTAMPTZ,
    review_notes TEXT,
    
    -- Metadata
    metadata JSONB  -- Flexible extension
) PARTITION BY RANGE (timestamp);

-- Partition for performance (monthly partitions)
CREATE TABLE audit_trail_y2026m02 PARTITION OF audit_trail
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
CREATE TABLE audit_trail_y2026m03 PARTITION OF audit_trail
    FOR VALUES FROM ('2026-03-01') TO ('2026-04-01');

CREATE INDEX idx_audit_timestamp ON audit_trail(timestamp DESC);
CREATE INDEX idx_audit_actor ON audit_trail(actor_type, actor_id, timestamp DESC);
CREATE INDEX idx_audit_action ON audit_trail(action, timestamp DESC);
CREATE INDEX idx_audit_resource ON audit_trail(resource_type, resource_id);
CREATE INDEX idx_audit_trace ON audit_trail(trace_id);
CREATE INDEX idx_audit_compliance ON audit_trail USING GIN(compliance_tags);
CREATE INDEX idx_audit_request ON audit_trail(request_id);

-- 5. HUMAN REVIEW QUEUE (NEW - P0 Critical)
CREATE TABLE human_review_queue (
    review_id VARCHAR(100) PRIMARY KEY,
    decision_id VARCHAR(100) REFERENCES decision_signatures(decision_id),
    
    -- Queue Management
    status VARCHAR(20) DEFAULT 'PENDING' 
        CHECK (status IN ('PENDING', 'CLAIMED', 'APPROVED', 'REJECTED', 'ESCALATED', 'TIMEOUT', 'CANCELLED')),
    priority INTEGER DEFAULT 3 CHECK (priority BETWEEN 1 AND 5),  -- 1 = Highest
    
    -- Assignment
    assigned_to VARCHAR(100),  -- NULL = unassigned
    assigned_at TIMESTAMPTZ,
    claimed_by VARCHAR(100),
    claimed_at TIMESTAMPTZ,
    
    -- Review Content
    review_type VARCHAR(50) NOT NULL,  -- design_approval, code_deployment, policy_change
    title TEXT NOT NULL,
    description TEXT,
    context_url TEXT,  -- Link to detailed view
    attachments JSONB,  -- Array of file references
    
    -- Decision Details
    agent_recommendation JSONB,  -- What AI suggests
    confidence_scores JSONB,     -- Breakdown of confidence
    risk_assessment JSONB,       -- Automated risk analysis
    
    -- Review Outcome
    reviewer_decision VARCHAR(20) CHECK (reviewer_decision IN ('APPROVE', 'REJECT', 'REQUEST_CHANGES', 'ESCALATE')),
    reviewer_notes TEXT,
    reviewed_at TIMESTAMPTZ,
    
    -- Time Tracking
    created_at TIMESTAMPTZ DEFAULT NOW(),
    deadline_at TIMESTAMPTZ NOT NULL,
    timeout_action VARCHAR(50) DEFAULT 'REJECT',  -- or 'ESCALATE', 'APPROVE_WITH_WARNING'
    
    -- Notifications
    notification_sent BOOLEAN DEFAULT false,
    notification_channels JSONB,  -- Record of notifications sent
    
    -- Audit
    audit_trail_id BIGINT REFERENCES audit_trail(id)
);

CREATE INDEX idx_review_status ON human_review_queue(status, priority, created_at);
CREATE INDEX idx_review_assigned ON human_review_queue(assigned_to, status) WHERE status IN ('PENDING', 'CLAIMED');
CREATE INDEX idx_review_deadline ON human_review_queue(deadline_at) WHERE status = 'PENDING';
CREATE INDEX idx_review_decision ON human_review_queue(decision_id);

-- 6. AGENT REGISTRY (NEW - For orchestration)
CREATE TABLE agent_registry (
    agent_id VARCHAR(100) PRIMARY KEY,
    agent_type VARCHAR(50) NOT NULL,
    agent_name VARCHAR(100),
    version VARCHAR(50),
    
    -- Capabilities (mirrors policy but runtime)
    capabilities JSONB,
    constraints JSONB,
    
    -- Status
    status VARCHAR(20) DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'PAUSED', 'TERMINATED', 'ERROR')),
    last_heartbeat TIMESTAMPTZ,
    current_task_id VARCHAR(100),
    
    -- Resource Usage
    resource_limits JSONB,
    current_usage JSONB,
    
    -- Communication
    message_queue_topic VARCHAR(100),
    rpc_endpoint TEXT,
    
    -- Metadata
    created_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB
);

CREATE INDEX idx_agent_status ON agent_registry(status, agent_type);
CREATE INDEX idx_agent_heartbeat ON agent_registry(last_heartbeat) WHERE status = 'ACTIVE';

-- 7. TASK ORCHESTRATION (NEW)
CREATE TABLE orchestrated_tasks (
    task_id VARCHAR(100) PRIMARY KEY,
    parent_task_id VARCHAR(100) REFERENCES orchestrated_tasks(task_id),
    trace_id VARCHAR(100) NOT NULL,
    
    -- Task Definition
    task_type VARCHAR(50) NOT NULL,
    task_name VARCHAR(200),
    description TEXT,
    input_payload JSONB,
    expected_output_schema JSONB,
    
    -- Assignment & Flow
    assigned_agent_id VARCHAR(100) REFERENCES agent_registry(agent_id),
    delegation_chain JSONB,  -- Array of {from, to, timestamp, reason}
    
    -- Status
    status VARCHAR(20) DEFAULT 'QUEUED' 
        CHECK (status IN ('QUEUED', 'ASSIGNED', 'IN_PROGRESS', 'AWAITING_REVIEW', 'COMPLETED', 'FAILED', 'CANCELLED')),
    
    -- Timing
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    sla_deadline TIMESTAMPTZ NOT NULL,
    
    -- Results
    output_payload JSONB,
    output_artifact_urls TEXT[],
    decision_signature_id VARCHAR(100) REFERENCES decision_signatures(decision_id),
    
    -- Error Handling
    error_count INTEGER DEFAULT 0,
    last_error TEXT,
    retry_count INTEGER DEFAULT 0,
    
    -- Context
    context JSONB  -- Full context chain for debugging
);

CREATE INDEX idx_task_trace ON orchestrated_tasks(trace_id);
CREATE INDEX idx_task_status ON orchestrated_tasks(status, sla_deadline) WHERE status NOT IN ('COMPLETED', 'FAILED', 'CANCELLED');
CREATE INDEX idx_task_agent ON orchestrated_tasks(assigned_agent_id, status);

-- 8. DESIGN TOKEN VERSIONING (NEW)
CREATE TABLE design_token_versions (
    token_id VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    branch VARCHAR(50) DEFAULT 'main',
    
    content JSONB NOT NULL,
    change_summary TEXT,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    commit_hash VARCHAR(64),  -- Git integration
    
    validation_results JSONB,  -- {wcag_passed: true, contrast_check: {...}}
    is_active BOOLEAN DEFAULT false,
    
    PRIMARY KEY (token_id, version)
);

CREATE INDEX idx_token_active ON design_token_versions(token_id, is_active) WHERE is_active = true;
CREATE INDEX idx_token_branch ON design_token_versions(branch, created_at DESC);

-- 9. KEY MANAGEMENT (NEW - For rotation)
CREATE TABLE signing_keys (
    key_id VARCHAR(100) PRIMARY KEY,
    key_version VARCHAR(50) NOT NULL UNIQUE,
    algorithm VARCHAR(50) DEFAULT 'RSA-PSS-SHA256',
    public_key_pem TEXT NOT NULL,
    
    -- Lifecycle
    created_at TIMESTAMPTZ DEFAULT NOW(),
    activated_at TIMESTAMPTZ,
    retired_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    
    -- Status
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'ACTIVE', 'RETIRED', 'EXPIRED')),
    
    -- Usage tracking
    signatures_count INTEGER DEFAULT 0,
    last_used_at TIMESTAMPTZ
);

CREATE INDEX idx_key_status ON signing_keys(status, expires_at);

-- 10. NOTIFICATION LOG (Integration with existing Golf System pattern)
CREATE TABLE notification_log (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    
    channel VARCHAR(20) CHECK (channel IN ('SLACK', 'EMAIL', 'SMS', 'LINE', 'WEBHOOK')),
    recipient VARCHAR(200),
    subject TEXT,
    content TEXT,
    
    -- Related to
    related_entity_type VARCHAR(50),  -- 'human_review', 'task', 'alert'
    related_entity_id VARCHAR(100),
    
    -- Status
    status VARCHAR(20) DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'SENT', 'FAILED', 'DELIVERED', 'READ')),
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    
    -- Metadata
    metadata JSONB
);

CREATE INDEX idx_notif_status ON notification_log(status, retry_count) WHERE status IN ('PENDING', 'FAILED');
CREATE INDEX idx_notif_entity ON notification_log(related_entity_type, related_entity_id);

-- 11. VALIDATION RESULTS (NEW)
CREATE TABLE validation_results (
    id SERIAL PRIMARY KEY,
    validation_id VARCHAR(100) NOT NULL UNIQUE,
    artifact_type VARCHAR(50) NOT NULL,
    overall_score FLOAT NOT NULL,
    gate_passed BOOLEAN NOT NULL,
    results JSONB NOT NULL,
    duration_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_validation_artifact ON validation_results(artifact_type, created_at DESC);
CREATE INDEX idx_validation_gate ON validation_results(gate_passed, created_at DESC);

-- ============================================
-- FUNCTIONS & TRIGGERS
-- ============================================

-- Auto-update audit_trail retention date based on classification
CREATE OR REPLACE FUNCTION set_retention_date()
RETURNS TRIGGER AS $$
BEGIN
    CASE NEW.data_classification
        WHEN 'PUBLIC' THEN NEW.retention_until := NEW.timestamp + INTERVAL '1 year';
        WHEN 'INTERNAL' THEN NEW.retention_until := NEW.timestamp + INTERVAL '3 years';
        WHEN 'CONFIDENTIAL' THEN NEW.retention_until := NEW.timestamp + INTERVAL '7 years';
        WHEN 'RESTRICTED' THEN NEW.retention_until := NULL;  -- Never delete
    END CASE;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_set_retention
    BEFORE INSERT ON audit_trail
    FOR EACH ROW
    EXECUTE FUNCTION set_retention_date();

-- Auto-timeout human reviews
CREATE OR REPLACE FUNCTION process_review_timeout()
RETURNS void AS $$
BEGIN
    UPDATE human_review_queue
    SET 
        status = 'TIMEOUT',
        reviewer_decision = timeout_action,
        reviewed_at = NOW(),
        audit_trail_id = (
            INSERT INTO audit_trail (
                actor_type, actor_id, action, action_category, resource_type, resource_id,
                after_state, policy_version
            ) VALUES (
                'SYSTEM', 'timeout_processor', 'review_auto_timeout', 'UPDATE', 
                'human_review', review_id,
                jsonb_build_object('status', 'TIMEOUT', 'action', timeout_action),
                (SELECT version FROM policy_versions WHERE is_active = true LIMIT 1)
            ) RETURNING id
        )
    WHERE status = 'PENDING' 
    AND deadline_at < NOW()
    AND audit_trail_id IS NULL;
    
    -- Send notifications for timeouts
    INSERT INTO notification_log (channel, recipient, subject, content, related_entity_type, related_entity_id)
    SELECT 
        'SLACK',
        assigned_to,
        'Review Timeout: ' || title,
        'Review automatically ' || timeout_action || ' due to timeout',
        'human_review',
        review_id
    FROM human_review_queue
    WHERE status = 'TIMEOUT'
    AND reviewed_at > NOW() - INTERVAL '1 minute';  -- Only recent ones
END;
$$ LANGUAGE plpgsql;

-- Partition management function
CREATE OR REPLACE FUNCTION create_audit_partition()
RETURNS void AS $$
DECLARE
    partition_date DATE;
    partition_name TEXT;
    start_date DATE;
    end_date DATE;
BEGIN
    partition_date := DATE_TRUNC('month', NOW() + INTERVAL '1 month');
    partition_name := 'audit_trail_y' || TO_CHAR(partition_date, 'YYYY') || 'm' || TO_CHAR(partition_date, 'MM');
    start_date := partition_date;
    end_date := partition_date + INTERVAL '1 month';
    
    EXECUTE format('CREATE TABLE IF NOT EXISTS %I PARTITION OF audit_trail FOR VALUES FROM (%L) TO (%L)',
                   partition_name, start_date, end_date);
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- INITIAL DATA
-- ============================================

-- Insert initial policy version
INSERT INTO policy_versions (version, content, created_by, signature, is_active, activated_at)
VALUES (
    '2026.02.18.01',
    '{"policy_version": "2026.02.18.01", "policies": {}}'::jsonb,
    'system',
    'initial_policy_signature',
    true,
    NOW()
);

-- Insert initial signing key
INSERT INTO signing_keys (key_id, key_version, algorithm, public_key_pem, status, activated_at)
VALUES (
    'key-2026-001',
    '2026.01',
    'RSA-PSS-SHA256',
    '-----BEGIN PUBLIC KEY-----
INITIAL_KEY_PLACEHOLDER
-----END PUBLIC KEY-----',
    'ACTIVE',
    NOW()
);
