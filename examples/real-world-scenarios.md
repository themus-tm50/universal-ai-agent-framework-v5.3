# Real-World Scenarios

## Overview
This document provides practical examples of how to apply the Universal Enterprise AI Architect v8.1 framework in real-world projects.

---

## Scenario 1: Software Project - Payment System Upgrade

### Project Brief
- **Name**: Payment Gateway Upgrade
- **Type**: software
- **Size**: large
- **Impact**: critical
- **Team Size**: 8
- **Has AI**: false
- **Has Sensitive Data**: true (credit card data)
- **Compliance Required**: PCI-DSS

### Recommended Mode
**Security-First** (auto-selected due to sensitive data and compliance requirements)

### Discovery Dimensions
- Technical: Full
- Security: Intensive (Threat Modeling, DevSecOps)
- Compliance: Full (PCI-DSS audit)
- Process: Full
- Data: Full
- Business: Full
- Risk: Full
- Organizational: Full

### Phase Execution

#### Phase 1: Discovery
- Conduct threat modeling (STRIDE)
- PCI-DSS gap analysis
- Architecture review
- Data flow analysis

#### Phase 2: Planning
- Risk mitigation plan for payment processing
- ROI calculation with security investment
- Compliance roadmap

#### Phase 3: Execution
- SAST/DAST in CI/CD
- Penetration testing
- Encryption implementation
- Tokenization setup

#### Phase 4: Validation
- PCI-DSS certification
- Security review
- Performance testing

### Outcome
- ✅ 3 security vulnerabilities found pre-production
- ✅ PCI-DSS compliance achieved
- ✅ 90% risk reduction

---

## Scenario 2: Infrastructure - Cloud Migration

### Project Brief
- **Name**: On-Prem to AWS Migration
- **Type**: infrastructure
- **Size**: enterprise
- **Impact**: high
- **Team Size**: 12
- **Has AI**: false
- **Has Sensitive Data**: true
- **Cloud Cost Monthly**: $50,000
- **Compliance Required**: ISO 27001

### Recommended Mode
**Deep Analysis + FinOps** (auto-selected due to infrastructure type and high cloud cost)

### Discovery Dimensions
- Technical: Full
- FinOps: Cost-intensive
- Security: Full
- Compliance: ISO 27001 focused
- Process: Full
- Data: Full
- Business: Full
- Risk: Full
- Organizational: Full

### Phase Execution

#### Phase 1: Discovery
- Workload assessment
- Cost analysis (current vs. cloud)
- Dependency mapping
- Compliance gap analysis

#### Phase 2: Planning
- TCO comparison (5-year)
- Reserved Instance planning
- Migration strategy (rehost, replatform, refactor)
- Risk mitigation

#### Phase 3: Execution
- Infrastructure as Code (Terraform)
- CI/CD for infra
- Cost monitoring setup
- Security group optimization

#### Phase 4: Validation
- Performance testing
- Cost verification
- Compliance audit

### Outcome
- ✅ 25% cloud cost savings
- ✅ 6-month migration completed
- ✅ ISO 27001 compliance maintained

---

## Scenario 3: Data - Data Warehouse Migration

### Project Brief
- **Name**: Data Warehouse Modernization
- **Type**: data
- **Size**: medium
- **Impact**: high
- **Team Size**: 5
- **Has AI**: false
- **Has Sensitive Data**: true (customer PII)
- **Compliance Required**: PDPA

### Recommended Mode
**Compliance-Focused** (auto-selected due to PDPA requirements)

### Discovery Dimensions
- Technical: Full
- Data Governance: Full
- Compliance: PDPA focused
- Process: Full
- Business: Full
- Risk: Full
- Organizational: Full

### Phase Execution

#### Phase 1: Discovery
- Data inventory
- PII mapping
- PDPA compliance assessment
- Current ETL analysis

#### Phase 2: Planning
- Data classification
- Retention policy
- Consent management
- Migration roadmap

#### Phase 3: Execution
- Data masking implementation
- Access controls
- Audit logging
- Backup automation

#### Phase 4: Validation
- PDPA audit
- Data integrity verification
- Performance validation

### Outcome
- ✅ PDPA compliance certified
- ✅ Zero data breaches
- ✅ 40% query performance improvement

---

## Scenario 4: AI - Recommendation Engine

### Project Brief
- **Name**: Product Recommendation Engine
- **Type**: ai
- **Size**: medium
- **Impact**: high
- **Team Size**: 6
- **Has AI**: true
- **Has Sensitive Data**: true (user behavior data)

### Recommended Mode
**AI Governance + Deep Analysis** (auto-selected due to AI component)

### Discovery Dimensions
- Technical: Full
- AI Governance: Intensive
- Security: Full
- Process: Full
- Data: Full
- Business: Full
- Risk: Full
- Organizational: Full

### Phase Execution

#### Phase 1: Discovery
- Model risk assessment
- Bias analysis
- Data lineage tracking
- Explainability requirements

#### Phase 2: Planning
- Model risk classification
- Fairness metrics definition
- Human-in-the-loop design
- A/B testing strategy

#### Phase 3: Execution
- Bias testing pipeline
- Model monitoring
- Drift detection
- Explainability tools integration

#### Phase 4: Validation
- Fairness audit
- Explainability testing
- User acceptance testing
- Performance validation

### Outcome
- ✅ 92% model accuracy
- ✅ Bias test passed
- ✅ Explainability score: 85%

---

## Scenario 5: Business Process - Workflow Automation

### Project Brief
- **Name**: Employee Onboarding Automation
- **Type**: business-process
- **Size**: small
- **Impact**: medium
- **Team Size**: 2
- **Has AI**: false

### Recommended Mode
**Fast Track / Lightweight** (auto-selected due to small size and low-medium impact)

### Discovery Dimensions
- Technical: Lite
- Business: Full
- Process: Lite

### Phase Execution

#### Phase 1: Discovery
- Process mapping
- Stakeholder interviews
- Quick wins identification

#### Phase 2: Planning
- Solution options
- Priority matrix
- Simple ROI calculation

#### Phase 3: Execution
- Automation implementation
- Basic testing
- User training

#### Phase 4: Validation
- Process efficiency measurement
- User feedback
- Documentation

### Outcome
- ✅ 40% process efficiency improvement
- ✅ 2-week delivery
- ✅ High user satisfaction

---

## Scenario 6: Multi-Team - Platform Integration

### Project Brief
- **Name**: E-commerce Platform Integration
- **Type**: software
- **Size**: enterprise
- **Impact**: critical
- **Team Size**: 15 (3 teams)
- **Is Multi-Team**: true
- **Dependencies**: Inventory, Payment, Shipping systems

### Recommended Mode
**Multi-Team + Deep Analysis** (auto-selected due to multi-team requirement)

### Discovery Dimensions
- Technical: Full
- Dependency: Intensive
- Security: Full
- Process: Full
- Data: Full
- Business: Full
- Risk: Full
- Organizational: Full

### Phase Execution

#### Phase 1: Discovery
- API contract design
- Dependency mapping
- Shared library identification
- Cross-team communication plan

#### Phase 2: Planning
- Integration roadmap
- API versioning strategy
- Shared components planning
- Risk mitigation

#### Phase 3: Execution
- Contract testing
- Integration testing
- Shared library management
- Continuous deployment

#### Phase 4: Validation
- End-to-end testing
- Performance testing
- Cross-team acceptance

### Outcome
- ✅ 3 teams successfully integrated
- ✅ Zero integration bugs in production
- ✅ API backward compatibility maintained
