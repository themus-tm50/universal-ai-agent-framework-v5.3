# Governance KPI Engine
## Universal Enterprise AI Architect v8.1

---

## Table of Contents
1. [Overview](#overview)
2. [KPI Framework Architecture](#kpi-framework-architecture)
3. [Security KPIs](#security-kpis)
4. [FinOps KPIs](#finops-kpis)
5. [AI Governance KPIs](#ai-governance-kpis)
6. [Architecture KPIs](#architecture-kpis)
7. [Compliance KPIs](#compliance-kpis)
8. [Operational KPIs](#operational-kpis)
9. [Escalation Matrix](#escalation-matrix)
10. [Automation Rules](#automation-rules)
11. [Dashboard & Reporting](#dashboard--reporting)

---

## 1. Overview

### Purpose
This document defines the Governance KPI Engine - a measurable, automated system that transforms governance from "Constitution" (theoretical) to "Operating System" (executable).

### Principles
1. **Measurable**: Every governance objective has a quantifiable KPI
2. **Threshold-based**: Clear pass/fail boundaries
3. **Escalation-triggered**: Automatic escalation when thresholds breached
4. **Automated**: Machine-driven monitoring and alerting
5. **Actionable**: Each KPI has defined remediation steps

### KPI Categories
- Security Governance KPIs
- FinOps KPIs
- AI Governance KPIs
- Architecture Governance KPIs
- Compliance KPIs
- Operational KPIs

---

## 2. KPI Framework Architecture

### 2.1 KPI Structure

```
json
{
  "kpi_id": "SEC-001",
  "domain": "Security",
  "name": "MFA Coverage",
  "description": "Percentage of users with MFA enabled",
  "measurement": "count(mfa_enabled) / count(total_users) * 100",
  "threshold": {
    "green": ">=95%",
    "yellow": "80-94%",
    "red": "<80%"
  },
  "escalation": {
    "yellow": "Notify Security Team Lead",
    "red": "Escalate to CISO within 24 hours"
  },
  "frequency": "Daily",
  "owner": "Security Operations",
  "automation": "Auto-notify via Slack/Email"
}
```

### 2.2 KPI Dashboard Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    GOVERNANCE KPI DASHBOARD                       │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ SECURITY  │  │ FINOPS   │  │ AI GOV   │  │ COMPLIANCE│       │
│  │   92%    │  │   87%    │  │   78%    │  │   95%    │       │
│  │    🟢    │  │    🟡    │  │    🔴    │  │    🟢    │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ARCHITECT │  │OPERATIONAL│ │  RISK   │  │  TOTAL   │       │
│  │   85%    │  │   90%    │  │   88%    │  │   87.8%  │       │
│  │    🟡    │  │    🟢    │  │    🟢    │  │    🟡    │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
├─────────────────────────────────────────────────────────────────┤
│  ACTIVE ESCALATIONS: 3                                          │
│  🔴 AI Model Drift (AI-003) - Escalated to AI Governance Board │
│  🟡 Cloud Cost Variance (FIN-002) - Notify CFO                  │
│  🟡 ADR Backlog (ARC-001) - ARB Review Scheduled               │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Security KPIs

### 3.1 Identity & Access Management

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| SEC-001 | MFA Coverage | >=95% | 80-94% | <80% | CISO | Security Ops |
| SEC-002 | Access Review Completion | 100% | 90-99% | <90% | CISO | IAM Team |
| SEC-003 | Orphaned Account Rate | <1% | 1-5% | >5% | CISO | IAM Team |
| SEC-004 | Privileged Access Usage | >95% documented | 80-94% | <80% | CISO | Security Ops |
| SEC-005 | Password Policy Compliance | 100% | 95-99% | <95% | Security Team Lead | IAM Team |

### 3.2 Endpoint & Network Security

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| SEC-010 | Endpoint Protection Coverage | >=99% | 95-98% | <95% | CISO | Endpoint Team |
| SEC-011 | Vulnerability Patch Rate (Critical) | <=24 hrs | 24-72 hrs | >72 hrs | CISO | Vulnerability Team |
| SEC-012 | Vulnerability Patch Rate (High) | <=7 days | 7-14 days | >14 days | Security Team Lead | Vulnerability Team |
| SEC-013 | Network Segmentation Compliance | 100% | 90-99% | <90% | CISO | Network Team |
| SEC-014 | IDS/IPS Alert Response Time | <15 min | 15-30 min | >30 min | SOC Lead | SOC |

### 3.3 Application Security

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| SEC-020 | SAST Scan Coverage | 100% | 80-99% | <80% | Security Team Lead | DevSecOps |
| SEC-021 | DAST Scan Frequency | Weekly | Monthly | Quarterly | Security Team Lead | DevSecOps |
| SEC-022 | Critical Security Findings | 0 open | 1-3 | >3 | CISO | Development |
| SEC-023 | Security Training Completion | >=95% | 80-94% | <80% | HR/Security | Training Team |
| SEC-024 | OWASP Top 10 Compliance | 100% | 80-99% | <80% | Security Team Lead | Development |

---

## 4. FinOps KPIs

### 4.1 Cost Management

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| FIN-001 | Cloud Cost Variance | <=5% | 5-20% | >20% | CFO | FinOps Team |
| FIN-002 | Budget Forecast Accuracy | >=90% | 70-89% | <70% | CFO | FinOps Team |
| FIN-003 | Reserved Instance Coverage | >=70% | 50-69% | <50% | CFO | FinOps Team |
| FIN-004 | Idle Resource Rate | <=3% | 3-10% | >10% | FinOps Team Lead | Cloud Ops |
| FIN-005 | Cost per Transaction Trend | Stable | <10% increase | >10% increase | CFO | FinOps Team |

### 4.2 Resource Optimization

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| FIN-010 | Right-sizing Compliance | >=90% | 70-89% | <70% | FinOps Team Lead | Cloud Ops |
| FIN-011 | Spot Instance Usage | >=30% | 10-29% | <10% | FinOps Team | Cloud Ops |
| FIN-012 | Storage Tiering Compliance | >=85% | 70-84% | <70% | FinOps Team | Storage Team |
| FIN-013 | Data Transfer Cost | <=$10K/mo | $10-50K/mo | >$50K/mo | CFO | Network Team |

---

## 5. AI Governance KPIs

### 5.1 Model Performance

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| AI-001 | Model Accuracy | >=95% | 90-94% | <90% | AI Governance Board | ML Team |
| AI-002 | Model Drift Detection | <2% | 2-5% | >5% | AI Governance Board | MLOps |
| AI-003 | Prediction Latency (ms) | <100 | 100-500 | >500 | AI Governance Board | ML Engineering |
| AI-004 | Model Uptime | >=99.9% | 99-99.8% | <99% | AI Governance Board | MLOps |

### 5.2 AI Compliance

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| AI-010 | Bias Testing Completion | 100% | 80-99% | <80% | AI Ethics Officer | ML Team |
| AI-011 | Model Documentation Coverage | 100% | 80-99% | <80% | AI Governance Board | ML Team |
| AI-012 | Human-in-the-Loop Compliance | 100% | 90-99% | <90% | AI Ethics Officer | ML Team |
| AI-013 | Model Version Control | 100% | 80-99% | <80% | MLOps Lead | MLOps |
| AI-014 | Training Data Lineage | 100% | 80-99% | <80% | Data Governance | Data Engineering |

### 5.3 AI Risk Management

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| AI-020 | Model Risk Classification | 100% classified | 80-99% | <80% | AI Governance Board | ML Team |
| AI-021 | Model Audit Trail | Complete | Partial | Missing | AI Ethics Officer | MLOps |
| AI-022 | AI Incident Response Time | <1 hour | 1-4 hours | >4 hours | AI Ethics Officer | ML Team |
| AI-023 | Model Explainability Score | >=80% | 60-79% | <60% | AI Governance Board | ML Team |

---

## 6. Architecture KPIs

### 6.1 Architecture Governance

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| ARC-001 | ADR Backlog | <=5 open | 6-10 | >10 | ARB Chair | Architecture Team |
| ARC-002 | Architecture Review Completion | 100% | 80-99% | <80% | Enterprise Architect | Solution Architects |
| ARC-003 | Technical Debt Ratio | <10% | 10-20% | >20% | Enterprise Architect | Development |
| ARC-004 | Design Pattern Adoption | >=80% | 60-79% | <60% | Enterprise Architect | Architecture Team |
| ARC-005 | Architecture Decision Compliance | 100% | 80-99% | <80% | ARB | Solution Architects |

### 6.2 Integration & Dependency

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| ARC-010 | API Version Currency | <2 versions behind | 2-3 | >3 | Enterprise Architect | API Owners |
| ARC-011 | Dependency Vulnerability Rate | 0 Critical | 1-2 | >2 | Security/Enterprise Architect | DevOps |
| ARC-012 | Service Catalog Coverage | 100% | 80-99% | <80% | Enterprise Architect | Platform Team |

---

## 7. Compliance KPIs

### 7.1 Regulatory Compliance

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| CMP-001 | Audit Finding Resolution | 100% in 30 days | 30-60 days | >60 days | Compliance Officer | All Teams |
| CMP-002 | Policy Acknowledgment Rate | >=95% | 80-94% | <80% | Compliance Officer | HR |
| CMP-003 | Training Compliance | 100% | 90-99% | <90% | Compliance Officer | Training |
| CMP-004 | Data Classification Coverage | 100% classified | 80-99% | <80% | DPO | Data Owners |
| CMP-005 | Privacy Impact Assessment | 100% completed | 80-99% | <80% | DPO | Project Teams |

### 7.2 Audit Readiness

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| CMP-010 | Evidence Repository Currency | <24 hours | 24-72 hours | >72 hours | Compliance Officer | All Teams |
| CMP-011 | Audit Log Retention | 100% compliant | 90-99% | <90% | Compliance Officer | IT Ops |
| CMP-012 | Control Testing Completion | 100% | 80-99% | <80% | External Audit Lead | Control Owners |

---

## 8. Operational KPIs

### 8.1 Service Reliability

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| OPS-001 | System Uptime (Critical) | >=99.99% | 99-99.98% | <99% | CTO | Infrastructure |
| OPS-002 | MTTR (P1 Incidents) | <2 hours | 2-4 hours | >4 hours | CTO | Operations |
| OPS-003 | MTTR (P2 Incidents) | <8 hours | 8-24 hours | >24 hours | Ops Manager | Operations |
| OPS-004 | Incident Escalation Compliance | 100% | 90-99% | <90% | Ops Manager | On-call |
| OPS-005 | Change Success Rate | >=98% | 95-97% | <95% | Ops Manager | Change Manager |

### 8.2 Operational Excellence

| KPI ID | KPI Name | Green Threshold | Yellow | Red | Escalation | Owner |
|--------|----------|-----------------|--------|-----|------------|-------|
| OPS-010 | Deployment Frequency | Daily | Weekly | Monthly | CTO | DevOps |
| OPS-011 | Lead Time for Changes | <1 day | 1-7 days | >7 days | CTO | DevOps |
| OPS-012 | Backup Success Rate | 100% | 99-99.9% | <99% | Ops Manager | Backup Team |
| OPS-013 | Disaster Recovery Test | Quarterly | Semi-annual | Annual | CTO | DR Team |

---

## 9. Escalation Matrix

### 9.1 Escalation Levels

| Level | Role | Trigger | Response Time |
|-------|------|---------|---------------|
| L1 | Team Lead | Yellow KPI | 24 hours |
| L2 | Manager | Yellow x 48 hours | 24 hours |
| L3 | Director | Red KPI | 24 hours |
| L4 | VP/CxO | Red x 48 hours | 4 hours |
| L5 | CEO/Board | Critical business impact | Immediate |

### 9.2 Escalation Flow

```
KPI Breach Detected
       │
       ▼
┌──────────────────┐
│  Auto-Notify     │ ──► KPI Dashboard Update
│  (Slack/Email)   │ ──► Control Owner Alert
└────────┬─────────┘
         │
    ┌────┴────┐
    │ Yellow? │
    └────┬────┘
     Yes │ No
     ┌────┴────┐
     │ Team    │ ──► L2 Manager Alert
     │ Lead    │ ──► Remediation Plan (48 hrs)
     └─────────┘
         │
    ┌────┴────┐
    │  Red?   │
    └────┬────┘
     Yes │ No
     ┌────┴────┐
     │Director │ ──► L3/L4 Escalation
     │Escalate │ ──► Emergency Review (24 hrs)
     └─────────┘
```

---

## 10. Automation Rules

### 10.1 Auto-Notification Rules

```
yaml
automation_rules:
  - name: "Critical Vulnerability Alert"
    trigger:
      kpi: "SEC-012"
      condition: "value > 72"
    action:
      - type: "slack"
        channel: "#security-alerts"
      - type: "email"
        to: ["ciso@company.com"]
      - type: "create_jira"
        project: "SEC"
        priority: "Critical"

  - name: "AI Model Drift Alert"
    trigger:
      kpi: "AI-002"
      condition: "value > 5"
    action:
      - type: "slack"
        channel: "#ai-governance"
      - type: "email"
        to: ["ai-ethics@company.com"]
      - type: "create_jira"
        project: "AI"
        priority: "High"

  - name: "Budget Variance Alert"
    trigger:
      kpi: "FIN-001"
      condition: "value > 20"
    action:
      - type: "slack"
        channel: "#finops-alerts"
      - type: "email"
        to: ["cfo@company.com"]
      - type: "pagerDuty"
        service: "FinOps"
```

### 10.2 Auto-Escalation Rules

```
yaml
auto_escalation:
  - name: "Overdue Remediation"
    trigger:
      condition: "remediation_overdue > 48_hours"
    action:
      - type: "escalate_to_manager"
      - type: "update_jira_status"
        status: "Blocked"
      - type: "notify_audit"

  - name: "KPI Breach Sustained"
    trigger:
      condition: "kpi_red_sustained > 72_hours"
    action:
      - type: "escalate_to_director"
      - type: "create_audit_findings"
      - type: "notify_compliance"
```

---

## 11. Dashboard & Reporting

### 11.1 Dashboard Types

| Dashboard | Audience | Refresh Frequency | Content |
|-----------|----------|-------------------|---------|
| Executive Dashboard | CxO | Real-time | All domain KPIs, trends, critical alerts |
| Security Dashboard | CISO/Security | Real-time | Security KPIs, vulnerabilities, incidents |
| FinOps Dashboard | CFO/FinOps | Real-time | Cost KPIs, budget, optimization |
| AI Governance Dashboard | AI Board | Daily | Model performance, compliance, drift |
| Architecture Dashboard | EA/Architects | Daily | ADRs, technical debt, patterns |

### 11.2 Report Schedule

| Report | Frequency | Audience | Owner |
|--------|-----------|----------|-------|
| Governance Health Report | Weekly | ARB | Enterprise Architect |
| Security Posture Report | Weekly | CISO | Security Lead |
| FinOps Summary | Weekly | CFO | FinOps Lead |
| AI Governance Report | Monthly | AI Board | AI Ethics Officer |
| Compliance Status | Monthly | Compliance Officer | Compliance |
| Executive Summary | Monthly | CEO/Board | Enterprise Architect |

---

## Appendix A: KPI Implementation Checklist

- [ ] Define KPI owners for each domain
- [ ] Implement data collection automation
- [ ] Configure threshold values
- [ ] Set up escalation workflows
- [ ] Create dashboard visualizations
- [ ] Establish reporting cadence
- [ ] Test automation rules
- [ ] Train control owners

---

**Document Owner:** สุรศักดิ์ ศรีสะอาด  
**Last Updated:** 2026-02-14  
**Version:** 8.1.0  
**Status:** Approved
