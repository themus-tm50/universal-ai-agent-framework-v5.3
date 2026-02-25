# AI Risk & Liability Framework
## Universal Enterprise AI Architect v8.1

---

## Table of Contents
1. [Overview](#overview)
2. [AI Model Risk Classification](#ai-model-risk-classification)
3. [Human-in-the-Loop Requirements](#human-in-the-loop-requirements)
4. [Explainability Requirements](#explainability-requirements)
5. [Model Audit & Documentation](#model-audit--documentation)
6. [Incident Reporting & Response](#incident-reporting--response)
7. [Legal Escalation & Liability](#legal-escalation--liability)
8. [Insurance & Indemnification](#insurance--indemnification)
9. [Third-Party AI Model Governance](#third-party-ai-model-governance)
10. [Compliance Mapping](#compliance-mapping)

---

## 1. Overview

### Purpose
This framework establishes the legal and risk foundation for AI governance, bridging the gap between technical AI governance and enterprise liability management.

### Scope
- All AI/ML models in production
- AI-as-a-Service products
- Third-party AI models
- AI-powered decision systems

### Principles
1. **Traceability**: Every AI decision must be traceable to a human approver
2. **Accountability**: Clear ownership of AI outcomes
3. **Transparency**: Explainable AI decisions for all stakeholders
4. **Compliance**: Adherence to legal and regulatory requirements
5. **Insurance**: Adequate coverage for AI-related risks

---

## 2. AI Model Risk Classification

### 2.1 Risk Tiers

| Tier | Definition | Examples | Approval Authority |
|------|------------|----------|---------------------|
| **Critical** | Direct impact on life, safety, or major financial decisions | Autonomous vehicles, medical diagnosis, credit approval >$1M | CEO + Legal |
| **High** | Significant impact on business operations or reputation | Credit scoring, hiring decisions, fraud detection | AI Governance Board + Legal |
| **Medium** | Moderate business impact, reversible decisions | Product recommendations, content moderation | AI Governance Board |
| **Low** | Minimal impact, easily reversible | Spam filtering, personalization | AI Team Lead |

### 2.2 Risk Assessment Criteria

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI MODEL RISK ASSESSMENT                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Impact Category     Weight    Score (1-5)    Weighted Score   │
│  ─────────────────────────────────────────────────────────────  │
│  Financial           25%       [    ]          [    ]         │
│  Safety             25%       [    ]          [    ]         │
│  Privacy            20%       [    ]          [    ]         │
│  Reputation         15%       [    ]          [    ]         │
│  Legal/Compliance   15%       [    ]          [    ]         │
│                                                                 │
│  ─────────────────────────────────────────────────────────────  │
│  TOTAL SCORE        100%      [    ]          [    ]         │
│                                                                 │
│  Risk Tier: [Critical/High/Medium/Low]                         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.3 Model Registry Requirements

| Tier | Registration Required | Update Frequency | Audit Frequency |
|------|---------------------|------------------|-----------------|
| Critical | Yes - Full | Real-time | Quarterly |
| High | Yes - Full | Weekly | Semi-annual |
| Medium | Yes - Summary | Monthly | Annual |
| Low | Yes - Basic | Quarterly | Annual |

---

## 3. Human-in-the-Loop Requirements

### 3.1 HITL Decision Matrix

| Model Tier | Decision Authority | Override Authority | Review Required |
|------------|-------------------|-------------------|----------------|
| Critical | Human required | N/A | 100% pre-decision |
| High | AI recommends, Human approves | Department Head | 100% post-decision |
| Medium | AI decides, Human audits | Team Lead | 10% random sample |
| Low | AI decides | None | Exception-based |

### 3.2 HITL Workflows

#### Critical Tier Workflow
```
┌──────────────┐
│  AI Model    │
│  Prediction  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Display to  │──────► [AI Prediction + Confidence + Factors]
│  Human       │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Human       │──────► [Approve / Reject / Request More Info]
│  Decision    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Execute &   │
│  Log         │
└──────────────┘
       │
       ▼
┌──────────────┐
│  Audit Trail │──────► [Complete Decision Chain Preserved]
│  Complete    │
└──────────────┘
```

### 3.3 Required Human Qualifications

| Model Tier | Minimum Qualification | Training Required |
|------------|----------------------|------------------|
| Critical | Subject Matter Expert + AI Training | 40 hours |
| High | Department Manager + AI Awareness | 16 hours |
| Medium | Team Lead + AI Awareness | 8 hours |
| Low | Basic understanding | 2 hours |

---

## 4. Explainability Requirements

### 4.1 XAI Levels

| Model Tier | XAI Requirement | Method | Documentation |
|------------|-----------------|--------|---------------|
| Critical | Full explanation | SHAP, LIME, or native | Decision factors + confidence |
| High | Significant factors | SHAP, feature importance | Top 5 factors |
| Medium | Basic transparency | Feature importance | Summary |
| Low | Minimal | Model-agnostic | None required |

### 4.2 Explanation Components

For Critical and High-risk models, each decision must include:

```
EXPLANATION STRUCTURE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Decision: [Approved/Rejected]
Confidence: [XX]%
Timestamp: [YYYY-MM-DD HH:MM:SS]
Human Approver: [Name, Role]

Key Factors (in order of importance):
1. [Factor 1] - [Positive/Negative impact] - [Weight: XX%]
2. [Factor 2] - [Positive/Negative impact] - [Weight: XX%]
3. [Factor 3] - [Positive/Negative impact] - [Weight: XX%]

Counterfactual:
If [Factor X] were different, decision would be: [Alternative]

Data Source:
- Primary: [Source name]
- Date range: [Start] to [End]
- Data quality score: [X/100]

Appeals Process:
- Contact: [Email]
- Response time: [X business days]
```

---

## 5. Model Audit & Documentation

### 5.1 Audit Requirements by Tier

| Audit Type | Critical | High | Medium | Low |
|------------|----------|------|--------|-----|
| Pre-deployment | ✅ Full | ✅ Full | ✅ Review | ✅ Check |
| Quarterly | ✅ Full | ✅ Full | ✅ Summary | ❌ |
| Annual | ✅ External | ✅ Internal | ✅ Internal | ❌ |
| Event-triggered | ✅ Required | ✅ Required | ✅ Recommended | ❌ |

### 5.2 Required Documentation

#### Model Card (All Tiers)
```
yaml
model_card:
  name: "Credit Risk Model v2.1"
  version: "2.1.0"
  owner: "AI Team Lead"
  created_date: "2025-06-15"
  last_updated: "2026-01-20"
  
  risk_tier: "High"
  
  training_data:
    source: "Internal + External Credit Bureau"
    date_range: "2020-01-01 to 2024-12-31"
    size: "2.5M records"
    features: 45
    
  performance:
    accuracy: 0.94
    precision: 0.91
    recall: 0.89
    f1_score: 0.90
    
  fairness:
    bias_test: "Completed"
    disparate_impact_ratio: 0.85
    mitigation: "Applied threshold adjustment"
    
  limitations:
    - "Does not account for recent economic changes"
    - "Limited data for self-employed individuals"
```

### 5.3 Audit Trail Requirements

| Requirement | Critical | High | Medium | Low |
|-------------|----------|------|--------|-----|
| Input logging | 100% | 100% | 100% | 10% |
| Output logging | 100% | 100% | 100% | Sampling |
| Human decision | 100% | 100% | Sampling | None |
| Timestamp | ✅ | ✅ | ✅ | ✅ |
| User ID | ✅ | ✅ | ✅ | ✅ |
| Session ID | ✅ | ✅ | ✅ | ❌ |
| Feature values | ✅ | ✅ | ✅ | ❌ |

---

## 6. Incident Reporting & Response

### 6.1 Incident Classification

| Severity | Definition | Response Time | Reporting |
|----------|------------|---------------|-----------|
| **P1 - Critical** | Life safety, major financial loss >$1M | 1 hour | Immediate to CEO + Legal |
| **P2 - High** | Significant financial impact $100K-$1M | 4 hours | 24 hours to AI Board + Legal |
| **P3 - Medium** | Moderate impact $10K-$100K | 24 hours | 48 hours to AI Team Lead |
| **P4 - Low** | Minor impact <$10K | 1 week | Weekly report |

### 6.2 Incident Response SLA

```
AI INCIDENT RESPONSE TIMELINE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

T+0     [Incident Detected]
         - Auto-alert to AI Operations
         - Begin incident documentation

T+1hr   [Initial Assessment]
         - Severity confirmed
         - Stakeholders notified (P1 only)

T+4hr   [Containment]
         - Model isolated if needed
         - Alternative process activated

T+24hr  [Investigation]
         - Root cause identified
         - Legal notified (P1, P2)

T+72hr  [Remediation]
         - Fix deployed to staging
         - Testing completed

T+1wk   [Recovery]
         - Production deployment
         - Monitoring intensified

T+2wk   [Post-Incident Review]
         - Full report completed
         - Lessons learned documented
```

### 6.3 Mandatory Reporting Requirements

| Regulation | Report To | Timeline | Penalty |
|-----------|-----------|----------|---------|
| GDPR | DPA + Affected Users | 72 hours | 4% global revenue |
| PDPA | User + OCP | 72 hours | THB 5M |
| SEC | SEC | 4 days (material) | Criminal |
| HIPAA | HHS + Affected | 60 days | $1.5M per violation |

---

## 7. Legal Escalation & Liability

### 7.1 Accountability Chain

```
ACCOUNTABILITY STRUCTURE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

                        ┌─────────────────────┐
                        │      CEO / Board    │
                        │   (Ultimate Owner)  │
                        └──────────┬──────────┘
                                   │
                        ┌──────────▼──────────┐
                        │  AI Governance Board │
                        │  (Strategic)        │
                        └──────────┬──────────┘
                                   │
              ┌────────────────────┼────────────────────┐
              │                    │                    │
   ┌──────────▼──────────┐ ┌──────▼───────┐ ┌────────▼────────┐
   │   AI Ethics Officer │ │ Model Owner  │ │  Legal Counsel  │
   │   (Compliance)      │ │ (Technical)   │ │   (Liability)   │
   └─────────────────────┘ └───────────────┘ └─────────────────┘
```

### 7.2 Liability Assignment

| Scenario | Decision Maker | Liability | Insurance |
|----------|----------------|-----------|-----------|
| AI recommends, Human approves | Human approver | 100% | E&O + Cyber |
| Human overrides AI suggestion | Human overrider | 100% | E&O |
| Model failure due to training data | Model owner | 100% | E&O + AI Liability |
| Model failure due to code bug | Developer | 100% | E&O |
| Third-party model failure | Vendor + Procurement | Per contract | Vendor insurance |

### 7.3 Legal Review Triggers

| Trigger | Review Required | Approval Authority |
|---------|-----------------|-------------------|
| New Critical-tier model | ✅ Full legal review | General Counsel |
| Model used for employment decisions | ✅ Full legal review | Legal + HR |
| Model affects financial services | ✅ Regulatory review | Legal + Compliance |
| Model processes sensitive data | ✅ Privacy review | DPO |
| Third-party model integration | ✅ Vendor assessment | Legal + Security |

---

## 8. Insurance & Indemnification

### 8.1 Required Insurance Coverage

| Coverage Type | Critical | High | Medium | Low |
|---------------|----------|------|--------|-----|
| E&O Insurance | ✅ $10M min | ✅ $5M min | ✅ $2M | Recommended |
| Cyber Liability | ✅ $10M min | ✅ $5M min | ✅ $2M | Recommended |
| AI Liability | ✅ $5M min | ✅ $2M min | Recommended | - |
| Media Liability | ✅ Required | Recommended | - | - |

### 8.2 Indemnification Requirements

For all third-party AI models:
- Vendor must indemnify for IP infringement
- Vendor must maintain adequate insurance
- Vendor must provide evidence of testing
- Vendor must notify of vulnerabilities
- Vendor must cooperate in incident response

### 8.3 Self-Insurance Considerations

For in-house Critical-tier models:
- Reserve fund: 12 months projected liability
- Escrow for legal defense: $500K
- Annual actuarial review

---

## 9. Third-Party AI Model Governance

### 9.1 Vendor Assessment Criteria

| Criteria | Weight | Assessment |
|----------|--------|------------|
| Model Documentation | 20% | Model cards, bias reports |
| Transparency | 20% | Explainability available |
| Fairness Testing | 20% | Bias testing evidence |
| Security Practices | 15% | SOC 2, penetration testing |
| Data Practices | 15% | Lineage, privacy compliance |
| Insurance | 10% | Coverage verification |

### 9.2 Third-Party Model Approval

```
THIRD-PARTY AI VENDOR APPROVAL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Stage 1: Due Diligence
├── Security Assessment (Required)
├── Privacy Assessment (Required)
├── Financial Stability (Required)
└── Insurance Verification (Required)

Stage 2: Technical Evaluation
├── Model Performance Testing
├── Fairness/Bias Testing
├── Explainability Assessment
└── Integration Security Review

Stage 3: Legal Review
├── Contract Terms
├── Liability Allocation
├── Indemnification
└── Data Handling

Stage 4: Approval
├── AI Governance Board (High/Critical)
├── Security Team Lead (Medium)
└── AI Team Lead (Low)
```

### 9.3 Ongoing Monitoring

| Activity | Frequency | Owner |
|----------|-----------|-------|
| Performance review | Monthly | AI Team |
| Bias assessment | Quarterly | AI Ethics |
| Security update | Monthly | Security |
| Contract review | Annual | Legal |

---

## 10. Compliance Mapping

### 10.1 Regulatory Requirements

| Regulation | Model Tier | Requirements |
|------------|------------|--------------|
| GDPR | All | Explainability, data minimization, human oversight |
| PDPA | All | Consent, purpose limitation, data subject rights |
| EU AI Act | High/Critical | Conformity assessment, transparency, human oversight |
| SEC | Financial | Disclosure, documentation, governance |
| FDA | Medical | Validation, adverse event reporting |

### 10.2 Compliance Checklist

- [ ] Model risk classification completed
- [ ] Human-in-the-loop workflow implemented
- [ ] Explainability requirements met
- [ ] Audit trail configured
- [ ] Incident response plan documented
- [ ] Legal review completed
- [ ] Insurance coverage verified
- [ ] Third-party assessment (if applicable)
- [ ] Regulatory filing (if required)
- [ ] Training completed for human approvers

---

## Appendix A: AI Incident Report Template

```
# AI Incident Report

## Incident Information
- Incident ID: [INC-AI-XXXX]
- Date/Time: [YYYY-MM-DD HH:MM]
- Severity: [P1/P2/P3/P4]
- Model: [Name, Version]
- Risk Tier: [Critical/High/Medium/Low]

## Incident Description
[Detailed description of what happened]

## Impact
- Users affected: [Number]
- Financial impact: [Amount]
- Regulatory implications: [Yes/No - describe]

## Root Cause
[Technical and/or process root cause]

## Response Actions
| Time | Action | Owner |
|------|--------|-------|
| | | |

## Remediation
[Steps to prevent recurrence]

## Lessons Learned
[Key learnings]

## Approvals
- AI Ethics Officer: [Name, Date]
- Legal: [Name, Date]
- AI Governance Board: [Name, Date]
```

---

**Document Owner:** สุรศักดิ์ ศรีสะอาด  
**Last Updated:** 2026-02-14  
**Version:** 8.1.0  
**Status:** Approved
