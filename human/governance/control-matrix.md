# Governance Control Matrix
## Universal Enterprise AI Architect v8.1

---

## Table of Contents
1. [Overview](#overview)
2. [Control Framework Structure](#control-framework-structure)
3. [Governance Controls](#governance-controls)
4. [Security Controls](#security-controls)
5. [AI Governance Controls](#ai-governance-controls)
6. [Operational Controls](#operational-controls)
7. [Compliance Controls](#compliance-controls)
8. [Evidence Repository](#evidence-repository)
9. [Control Mapping](#control-mapping)

---

## 1. Overview

### Purpose
This Governance Control Matrix provides a comprehensive framework for enterprise governance with explicit control IDs, evidence locations, owners, and review frequencies. It transforms conceptual governance into an operational control system.

### Scope
All projects, systems, and processes under the Universal Enterprise AI Architect framework must comply with these controls.

---

## 2. Control Framework Structure

### Control ID Convention
```
[DOMAIN]-[CATEGORY]-[SEQUENCE]
```

**Domains:**
- GOV = Governance
- SEC = Security
- AI = Artificial Intelligence
- OPS = Operations
- CMP = Compliance
- DAT = Data

**Categories:**
- ARC = Architecture
- REV = Review
- APP = Approval
- MON = Monitoring
- AUD = Audit
- DOC = Documentation

### Control Status Definitions
| Status | Definition |
|--------|------------|
| Active | Currently enforced |
| Under Review | Being updated |
| Planned | To be implemented |
| Deprecated | No longer applicable |

---

## 3. Governance Controls

### Architecture Review Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| GOV-ARC-001 | Architecture Review Required for High Impact | Enterprise Architect | ARB minutes repository | Quarterly | Active |
| GOV-ARC-002 | Architecture Review Required for Medium Impact | Solution Architect | Project documentation | Quarterly | Active |
| GOV-ARC-003 | ADR Required for All Major Decisions | Solution Architect | ADR repository | Monthly | Active |
| GOV-ARC-004 | Architecture Diagram Required | Tech Lead | Architecture documentation | Per Project | Active |
| GOV-ARC-005 | Technology Stack Approval | Architecture Board | Approval records | Quarterly | Active |

### Review Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| GOV-REV-001 | Project Phase Gate Review | Project Manager | Gate review reports | Per Phase | Active |
| GOV-REV-002 | Security Review | Security Champion | Security review reports | Monthly | Active |
| GOV-REV-003 | Code Review Before Merge | Tech Lead | Git merge history | Continuous | Active |
| GOV-REV-004 | Architecture Review Board Meetings | Enterprise Architect | Meeting minutes | Bi-weekly | Active |
| GOV-REV-005 | Quarterly Governance Review | CTO | Review reports | Quarterly | Active |

### Approval Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| GOV-APP-001 | Budget Approval Required > $50K | CFO | Approval documentation | Per Request | Active |
| GOV-APP-002 | Vendor Approval Required | Vendor Manager | Vendor contracts | Annual | Active |
| GOV-APP-003 | Production Deployment Approval | Release Manager | Deployment approval records | Per Deployment | Active |
| GOV-APP-004 | Data Classification Approval | Data Owner | Classification records | Annual | Active |
| GOV-APP-005 | Exception Approval Required | Security Architect | Exception requests | Per Request | Active |

---

## 4. Security Controls

### Identity & Access Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| SEC-IAM-001 | MFA Enforced for Privileged Accounts | Security Architect | IAM audit logs | Monthly | Active |
| SEC-IAM-002 | Password Policy Compliance | IT Admin | Password policy logs | Quarterly | Active |
| SEC-IAM-003 | Access Review for All Users | Security Team | Access review reports | Quarterly | Active |
| SEC-IAM-004 | Service Account Lifecycle Management | IT Admin | Service account inventory | Monthly | Active |
| SEC-IAM-005 | Privileged Access Management | Security Architect | PAM audit logs | Monthly | Active |

### Network Security Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| SEC-NET-001 | VPC Segmentation Required | Network Engineer | VPC architecture diagrams | Annual | Active |
| SEC-NET-002 | Firewall Rules Review | Security Team | Firewall rule sets | Quarterly | Active |
| SEC-NET-003 | DDoS Protection Enabled | Network Engineer | Cloud protection status | Monthly | Active |
| SEC-NET-004 | TLS 1.2+ Required for All Traffic | Security Architect | SSL/TLS scan reports | Monthly | Active |
| SEC-NET-005 | Network Monitoring Enabled | SOC Team | Network monitoring logs | Continuous | Active |

### Application Security Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| SEC-APP-001 | SAST in CI/CD Pipeline | DevOps Engineer | Scan reports | Continuous | Active |
| SEC-APP-002 | DAST Before Production | Security Team | DAST reports | Per Release | Active |
| SEC-APP-003 | Dependency Vulnerability Scanning | Security Team | SCA reports | Weekly | Active |
| SEC-APP-004 | Penetration Testing | External Tester | Penetration test reports | Annual | Active |
| SEC-APP-005 | Secure Coding Training | Security Champion | Training records | Annual | Active |

---

## 5. AI Governance Controls

### Model Development Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| AI-MOD-001 | Model Risk Classification Required | AI Ethics Officer | Classification records | Per Model | Active |
| AI-MOD-002 | Training Data Approval | Data Scientist | Data approval records | Per Model | Active |
| AI-MOD-003 | Bias Testing Required | AI Ethics Officer | Bias test reports | Per Model | Active |
| AI-MOD-004 | Model Explainability Documentation | Data Scientist | XAI documentation | Per Model | Active |
| AI-MOD-005 | Reproducibility Log Required | Data Scientist | Experiment logs | Per Model | Active |

### Model Deployment Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| AI-DEP-001 | Model Version Registry Required | ML Engineer | Model registry logs | Continuous | Active |
| AI-DEP-002 | Staging Validation Required | QA Engineer | Validation reports | Per Deployment | Active |
| AI-DEP-003 | Rollback Plan Required | ML Engineer | Rollback documentation | Per Deployment | Active |
| AI-DEP-004 | A/B Testing Approval | Product Owner | Test plans | Per Deployment | Active |
| AI-DEP-005 | Canary Deployment Required | DevOps Engineer | Deployment logs | Per Deployment | Active |

### Model Monitoring Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| AI-MON-001 | Drift Detection Enabled | ML Engineer | Drift monitoring dashboards | Continuous | Active |
| AI-MON-002 | Performance Monitoring | ML Engineer | Performance metrics | Daily | Active |
| AI-MON-003 | Bias Drift Monitoring | AI Ethics Officer | Bias monitoring reports | Weekly | Active |
| AI-MON-004 | Human-in-the-Loop for High-Risk Decisions | AI Ethics Officer | HITL logs | Continuous | Active |
| AI-MON-005 | Model Retraining Approval | AI Ethics Officer | Retraining records | Per Retraining | Active |

---

## 6. Operational Controls

### Deployment Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| OPS-DEP-001 | Infrastructure as Code | DevOps Engineer | IaC repository | Continuous | Active |
| OPS-DEP-002 | Automated Testing Required | QA Engineer | Test results | Per Deployment | Active |
| OPS-DEP-003 | Rollback Procedure Tested | DevOps Engineer | Test records | Quarterly | Active |
| OPS-DEP-004 | Blue-Green Deployment | DevOps Engineer | Deployment logs | Per Deployment | Active |
| OPS-DEP-005 | Feature Flagging Enabled | Tech Lead | Feature flag system | Per Feature | Active |

### Monitoring Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| OPS-MON-001 | Application Monitoring | SRE Team | Monitoring dashboards | Continuous | Active |
| OPS-MON-002 | Log Aggregation | SRE Team | Log management system | Continuous | Active |
| OPS-MON-003 | Alert Configuration Review | SRE Team | Alert configurations | Monthly | Active |
| OPS-MON-004 | Incident Response Testing | SRE Team | Test records | Quarterly | Active |
| OPS-MON-005 | Backup Verification | SRE Team | Backup test results | Weekly | Active |

---

## 7. Compliance Controls

### Data Protection Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| DAT-PRV-001 | Data Classification | Data Owner | Classification inventory | Annual | Active |
| DAT-PRV-002 | Encryption at Rest | Security Architect | Encryption status | Quarterly | Active |
| DAT-PRV-003 | Encryption in Transit | Security Architect | TLS status | Monthly | Active |
| DAT-PRV-004 | Data Retention Policy | Data Owner | Retention records | Annual | Active |
| DAT-PRV-005 | Data Subject Access Request Process | DPO | Request logs | Per Request | Active |

### Audit Controls

| Control ID | Control Name | Owner | Evidence | Review Cycle | Status |
|------------|--------------|-------|----------|--------------|--------|
| CMP-AUD-001 | Audit Log Retention | IT Admin | Retention policy | Annual | Active |
| CMP-AUD-002 | Immutable Audit Logs | Security Architect | Log integrity verification | Monthly | Active |
| CMP-AUD-003 | SOC 2 Compliance | Security Team | Audit reports | Annual | Active |
| CMP-AUD-004 | ISO 27001 Compliance | Security Team | Certification | Annual | Active |
| CMP-AUD-005 | PDPA Compliance | DPO | Compliance reports | Annual | Active |

---

## 8. Evidence Repository

### Evidence Storage Locations

| Evidence Type | Storage Location | Retention | Access Control |
|---------------|------------------|-----------|----------------|
| ARB Meeting Minutes | Confluence/Governance/ARB | 7 years | ARB Members |
| Security Scan Reports | Security Dashboard/S3 | 3 years | Security Team |
| Audit Logs | ELK Stack/Splunk | 1 year | Security/SRE |
| Compliance Reports | G-Drive/Compliance | 7 years | Compliance Team |
| Model Registry | MLflow/Kubeflow | Model lifetime | ML Engineers |
| Deployment Records | CI/CD System | 2 years | DevOps |
| Access Reviews | G-Suite/IdP | 3 years | Security Team |
| Incident Reports | ServiceNow/Jira | 5 years | Security/SRE |

---

## 9. Control Mapping

### ISO 27001 to Internal Controls Mapping

| ISO 27001 Control | Internal Control ID | Evidence Location |
|-------------------|---------------------|-------------------|
| A.5.1 Information Security Policies | GOV-ARC-001 | ARB Minutes |
| A.6.1 Internal Organization | GOV-REV-004 | Meeting Minutes |
| A.8.1 Responsibility for Assets | DAT-PRV-001 | Classification Inventory |
| A.9.1 Business Requirements | SEC-IAM-003 | Access Review Reports |
| A.10.1 Cryptographic Controls | SEC-NET-004 | TLS Scan Reports |
| A.12.1 Security Requirements | SEC-APP-001 | SAST Reports |
| A.16.1 Management of Security Incidents | OPS-MON-004 | Incident Reports |

### PDPA to Internal Controls Mapping

| PDPA Article | Internal Control ID | Evidence Location |
|--------------|---------------------|-------------------|
| Section 37 Data Breach | DAT-PRV-001 | Classification Records |
| Section 40 Consent | DAT-PRV-005 | Consent Records |
| Section 42 Access Rights | DAT-PRV-005 | DSAR Logs |
| Section 44 Correction | DAT-PRV-005 | Correction Logs |
| Section 45 Deletion | DAT-PRV-004 | Retention Policy |

---

## Appendix A: Control Owner Responsibilities

### Enterprise Architect
- GOV-ARC-001 through GOV-ARC-005
- GOV-REV-004, GOV-REV-005

### Security Architect
- SEC-IAM-001 through SEC-IAM-005
- SEC-NET-001 through SEC-NET-005
- SEC-APP-001 through SEC-APP-005

### AI Ethics Officer
- AI-MOD-001 through AI-MOD-005
- AI-DEP-003, AI-DEP-004
- AI-MON-003, AI-MON-005

### ML Engineer
- AI-DEP-001, AI-DEP-002, AI-DEP-005
- AI-MON-001, AI-MON-002

### SRE/DevOps
- OPS-DEP-001 through OPS-DEP-005
- OPS-MON-001 through OPS-MON-005

### Data Protection Officer
- DAT-PRV-001 through DAT-PRV-005
- CMP-AUD-003 through CMP-AUD-005

---

**Document Owner:** สุรศักดิ์ ศรีสะอาด  
**Last Updated:** 2026-02-14  
**Version:** 8.1.0  
**Status:** Approved
