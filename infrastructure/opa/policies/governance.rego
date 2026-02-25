# ============================================
# Enterprise Governance Policies - OPA Rego
# Self-Enforcing Governance OS v9.0
# ============================================

package governance

import future.keywords

# ============================================
# ROLE-BASED ACCESS CONTROL (RBAC)
# ============================================

# Role definitions
roles := {
    "Enterprise_Architect": {
        "permissions": ["read:all", "write:architecture", "approve:architecture"],
        "resource_scope": ["architecture", "patterns", "standards"]
    },
    "Solution_Architect": {
        "permissions": ["read:all", "write:solutions", "approve:solutions"],
        "resource_scope": ["projects", "solutions", "dependencies"]
    },
    "Security_Champion": {
        "permissions": ["read:all", "write:security", "approve:security"],
        "resource_scope": ["security", "controls", "violations"]
    },
    "Risk_Manager": {
        "permissions": ["read:all", "write:risks", "approve:risks"],
        "resource_scope": ["risks", "assessments", "mitigations"]
    },
    "Compliance_Officer": {
        "permissions": ["read:all", "write:compliance", "approve:compliance"],
        "resource_scope": ["compliance", "controls", "audits"]
    },
    "AI_Governance_Board": {
        "permissions": ["read:all", "write:ai_models", "approve:ai_models"],
        "resource_scope": ["ai_models", "bias_tests", "deployments"]
    },
    "CRO": {
        "permissions": ["read:all", "write:all", "approve:risk", "approve:compliance"],
        "resource_scope": ["all"]
    },
    "Developer": {
        "permissions": ["read:projects", "write:own"],
        "resource_scope": ["own"]
    }
}

# Role explosion control - prevent role proliferation
role_explosion_check {
    input.roles
    count(input.roles) > 20
}

deny[msg] {
    role_explosion_check
    msg := "Role explosion detected: Maximum 20 roles allowed per user"
}

# Permission check
has_permission(user_roles, required_permission) {
    some role in user_roles
    role_data := roles[role]
    required_permission in role_data.permissions
}

# ============================================
# CONTROL LIFECYCLE POLICIES
# ============================================

# Control must have owner before activation
deny[msg] {
    input.entity_type == "Control"
    input.action == "activate"
    not input.owner
    msg := "Control must have an owner before activation"
}

deny[msg] {
    input.entity_type == "Control"
    input.action == "activate"
    not input.test_frequency
    msg := "Control must have test frequency defined before activation"
}

# Control test overdue detection
violation[msg] {
    input.entity_type == "Control"
    input.status == "Active"
    now := time.now_ns()
    test_due := input.next_test_due
    test_due < now
    msg := {
        "type": "control_test_overdue",
        "control_id": input.control_id,
        "message": "Control test is overdue"
    }
}

# ============================================
# RISK MANAGEMENT POLICIES
# ============================================

# Critical risk requires executive approval
deny[msg] {
    input.entity_type == "Risk"
    input.action == "accept"
    input.risk_level == "Critical"
    not input.executive_approval
    msg := "Critical risks require executive (CRO) approval"
}

# Risk mitigation must have actionable items
deny[msg] {
    input.entity_type == "Risk"
    input.action == "activate"
    count(input.mitigation_actions) == 0
    msg := "Risk must have at least one mitigation action"
}

# ============================================
# AI MODEL GOVERNANCE POLICIES
# ============================================

# Model deployment requires all approvals
deny[msg] {
    input.entity_type == "Model"
    input.action == "deploy"
    workflow := input.approval_workflow
    some approver in workflow.required_approvers
    not approver.approved
    msg := "All required approvals must be obtained before deployment"
}

# High-risk AI model requires AI Governance Board
deny[msg] {
    input.entity_type == "Model"
    input.action == "approve"
    input.risk_tier == "Critical"
    not input.ai_governance_board_approval
    msg := "Critical AI models require AI Governance Board approval"
}

# Bias testing required before deployment
deny[msg] {
    input.entity_type == "Model"
    input.action == "deploy"
    not input.bias_testing.tested
    msg := "AI model must pass bias testing before deployment"
}

# ============================================
# KPI THRESHOLD POLICIES
# ============================================

# KPI must have threshold configuration
deny[msg] {
    input.entity_type == "KPI"
    input.action == "activate"
    not input.threshold_config.warning_threshold
    msg := "KPI must have warning threshold configured"
}

deny[msg] {
    input.entity_type == "KPI"
    input.action == "activate"
    not input.threshold_config.critical_threshold
    msg := "KPI must have critical threshold configured"
}

# Auto-escalation for critical KPI breach
violation[msg] {
    input.entity_type == "KPI"
    input.status == "Active"
    input.current_value < input.threshold_config.critical_threshold
    msg := {
        "type": "kpi_threshold_breach",
        "kpi_id": input.kpi_id,
        "message": "KPI has breached critical threshold",
        "severity": "Critical"
    }
}

# ============================================
# STATE TRANSITION VALIDATION
# ============================================

# Allowed state transitions for Control
allowed_control_transitions := {
    "Draft": ["Approved", "Archived"],
    "Approved": ["Active", "Draft"],
    "Active": ["Violated", "Archived"],
    "Violated": ["Remediated", "Active"],
    "Remediated": ["Active"],
    "Archived": ["Draft"]
}

deny[msg] {
    input.entity_type == "Control"
    current_state := input.current_state
    target_state := input.target_state
    not allowed_control_transitions[current_state][_] == target_state
    msg := sprintf("Invalid state transition for Control: %v -> %v", [current_state, target_state])
}

# ============================================
# COMPLIANCE POLICIES
# ============================================

# Data retention policy
violation[msg] {
    input.entity_type == "AuditLog"
    input.age_days > 2555  # 7 years
    msg := "Audit logs must be retained for 7 years per compliance requirements"
}

# Encryption at rest required
deny[msg] {
    input.action == "create_database"
    not input.encryption_at_rest
    msg := "All databases must have encryption at rest enabled"
}

# ============================================
# SECURITY POLICIES
# ============================================

# MFA required for privileged access
deny[msg] {
    input.action == "login"
    input.user_role in ["Enterprise_Architect", "CRO", "AI_Governance_Board"]
    not input.mfa_verified
    msg := "MFA is required for privileged user access"
}

# Secrets rotation policy
violation[msg] {
    input.entity_type == "Secret"
    input.days_since_rotation > 90
    msg := "Secret rotation required: 90 days threshold exceeded"
}

# ============================================
# AUDIT TRAIL POLICIES
# ============================================

# All state changes must be logged
deny[msg] {
    input.action == "state_transition"
    not input.audit_log_entry
    msg := "All state transitions must be logged in audit trail"
}

# ============================================
# TENANT ISOLATION POLICIES
# ============================================

# Cross-tenant access denied
deny[msg] {
    input.user_tenant_id != input.resource_tenant_id
    not input.is_super_admin
    msg := "Cross-tenant access is not permitted"
}

# ============================================
# DECISION OUTPUT
# ============================================

default allow := false

allow {
    not deny[_]
}

decision := {
    "allow": allow,
    "deny": [msg | deny[msg]],
    "violations": [msg | violation[msg]]
}
