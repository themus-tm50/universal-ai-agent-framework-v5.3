# Policy-to-Control Mapping
## Universal Enterprise AI Architect v8.1

---

## Table of Contents
1. [Overview](#overview)
2. [Framework Mapping](#framework-mapping)
3. [Policy Hierarchy](#policy-hierarchy)
4. [Control Mapping Tables](#control-mapping-tables)
5. [Implementation Requirements](#implementation-requirements)

---

## 1. Overview

### Purpose
This document provides the complete mapping from external regulatory frameworks to internal policies and technical controls, enabling traceable compliance and audit readiness.

### Scope
- ISO 27001 mapping
- PDPA mapping
- SOC 2 mapping
- NIST mapping
- PCI DSS mapping
- GDPR mapping
- HIPAA mapping

---

## 2. Framework Mapping

### 2.1 ISO 27001 to Internal Controls

| ISO Control | Internal Policy | Control ID | Technical Implementation | Evidence Location | Owner |
|------------|-----------------|------------|----------------------|-------------------|-------|
| A.5.1 Information Security Policies | Information Security Policy | GOV-ARC-001 | Policy management system | Confluence | CISO |
| A.5.2 Review of Policies | Policy Review Process | GOV-REV-005 | Review calendar | Confluence | CISO |
| A.6.1 Internal Organization | Organization Structure | GOV-ARC-001 | Org chart | HR System | HR Director |
| A.6.1.1 Security Roles | RACI Matrix | GOV-ARC-001 | Role definitions | Confluence | Enterprise Architect |
| A.6.2 Mobile Devices | Mobile Device Policy | SEC-IAM-001 | MDM solution | MDM Console | IT Admin |
| A.6.2.1 Teleworking | Remote Work Policy | SEC-IAM-001 | VPN + MFA | VPN Logs | IT Admin |
| A.7.1 Prior to Employment | Background Check Policy | OPS-DEP-001 | HR process | HR Records | HR Director |
| A.7.2 During Employment | Security Awareness | SEC-APP-005 | Training LMS | Training Records | Security Champion |
| A.7.2.1 Management Responsibility | Security Training | SEC-APP-005 | Training program | LMS | HR Director |
| A.7.2.2 Information Security Awareness | Security Awareness | SEC-APP-005 | Phishing simulations | Phishing Results | Security Team |
| A.7.3 Termination Responsibilities | Offboarding Process | OPS-DEP-001 | Offboarding checklist | HR System | HR Director |
| A.8.1 Responsibility for Assets | Asset Management | DAT-PRV-001 | CMDB | ServiceNow | IT Admin |
| A.8.1.1 Asset Inventory | Asset Inventory | DAT-PRV-001 | Asset discovery | CMDB | IT Admin |
| A.8.1.2 Asset Ownership | Data Classification | DAT-PRV-001 | Classification tool | Data Catalog | Data Owner |
| A.8.2 Information Classification | Data Classification | DAT-PRV-001 | Classification tool | Data Catalog | Data Owner |
| A.8.2.1 Classification Labels | Classification Policy | DAT-PRV-001 | Labeling system | SharePoint | Data Owner |
| A.8.2.2 Information Handling | Handling Procedures | DAT-PRV-002 | DLP solution | DLP Logs | DPO |
| A.8.2.3 Asset Transfer | Transfer Policy | DAT-PRV-002 | Transfer logging | DLP Logs | Data Owner |
| A.8.3 Media Handling | Media Handling Policy | DAT-PRV-002 | Encryption | BitLocker | IT Admin |
| A.8.3.1 Media Disposal | Disposal Process | DAT-PRV-004 | Disposal certificates | Records | IT Admin |
| A.8.3.2 Media Transport | Transport Policy | DAT-PRV-002 | Tracking system | Tracking Logs | IT Admin |
| A.9.1 Business Requirements of Access Control | Access Control Policy | SEC-IAM-001 | IAM solution | IAM System | Security Architect |
| A.9.2 User Access Management | User Provisioning | SEC-IAM-002 | IdM solution | IdM Logs | IT Admin |
| A.9.2.1 User Registration | User Lifecycle | SEC-IAM-002 | HR integration | IdM Logs | IT Admin |
| A.9.2.2 Privilege Management | Privilege Access | SEC-IAM-005 | PAM solution | PAM Logs | Security Architect |
| A.9.2.3 Access Rights Review | Access Review | SEC-IAM-003 | Review process | Review Reports | Security Team |
| A.9.2.4 Access Revocation | De-provisioning | SEC-IAM-002 | Offboarding | IdM Logs | IT Admin |
| A.9.3 User Responsibilities | User Policy | SEC-IAM-001 | Acceptable Use | AUP Records | IT Admin |
| A.9.4 System & Application Access | Access Control | SEC-IAM-001 | MFA | IAM Logs | Security Architect |
| A.9.4.1 Information Access Restriction | RBAC | SEC-IAM-001 | Role assignments | IAM System | Security Architect |
| A.9.4.2 Secure Authentication | MFA | SEC-IAM-001 | MFA solution | MFA Logs | Security Architect |
| A.9.4.3 Password Management | Password Policy | SEC-IAM-002 | Password policy | AD Settings | IT Admin |
| A.9.4.4 System Access Restriction | Network Segmentation | SEC-NET-001 | VPC design | Cloud Console | Network Engineer |
| A.9.4.5 Secure Log-on | Session Management | SEC-IAM-001 | Session timeout | App Logs | Security Architect |
| A.9.4.6 Monitoring | Activity Monitoring | OPS-MON-001 | SIEM | SIEM Dashboard | SOC Team |
| A.9.4.7 Restrictions | Connection Restrictions | SEC-NET-002 | Firewall rules | Firewall Logs | Network Engineer |
| A.10.1 Cryptographic Controls | Cryptography Policy | SEC-NET-004 | Encryption | KMS Logs | Security Architect |
| A.10.1.1 Crypto Policy | Encryption Standards | SEC-NET-004 | TLS 1.2+ | Scanner Reports | Security Architect |
| A.10.1.2 Key Management | Key Management | SEC-NET-004 | HSM | Vault Logs | Security Architect |
| A.11.1 Secure Areas | Physical Security | SEC-NET-001 | Access control | Badge Logs | Facilities |
| A.11.1.1 Secure Areas | Physical Access | SEC-NET-001 | Badge system | Access Logs | Facilities |
| A.11.1.2 Entry Points | Security zones | SEC-NET-001 | Reception | Badge Logs | Facilities |
| A.11.2 Equipment Security | Equipment Policy | SEC-NET-001 | Asset tracking | CMDB | IT Admin |
| A.11.2.1 Equipment Siting | Server Room Policy | SEC-NET-001 | Datacenter access | Access Logs | Facilities |
| A.11.2.2 Power Supply | Power冗余 | OPS-MON-001 | UPS monitoring | Monitoring | Facilities |
| A.11.2.3 Cabling Security | Cabling | SEC-NET-001 | Cable management | Physical | IT Admin |
| A.11.2.4 Equipment Maintenance | Maintenance Policy | OPS-DEP-001 | Maintenance schedule | Tickets | IT Admin |
| A.11.2.5 Secure Removal | Equipment Disposal | DAT-PRV-004 | Disposal process | Certificates | IT Admin |
| A.12.1 Operational Procedures | Operational Security | OPS-DEP-001 | Runbooks | Confluence | SRE Lead |
| A.12.1.1 Change Management | Change Management | GOV-APP-003 | Change process | ServiceNow | Change Manager |
| A.12.1.2 Capacity Management | Capacity Planning | OPS-MON-001 | Monitoring | Dashboards | SRE Lead |
| A.12.1.3 Separation | Environment Separation | SEC-NET-001 | Network isolation | VPC Design | Network Engineer |
| A.12.2 Protection from Malware | Anti-Malware | SEC-APP-003 | EDR solution | EDR Console | Security Team |
| A.12.2.1 Malware Detection | AV/EDR | SEC-APP-003 | Scanning | EDR Logs | Security Team |
| A.12.3 Backup | Backup Policy | OPS-MON-005 | Backup solution | Backup Reports | SRE Lead |
| A.12.3.1 Information Backup | Backup Verification | OPS-MON-005 | Backup tests | Test Reports | SRE Lead |
| A.12.4 Logging | Logging Policy | OPS-MON-002 | Log collection | ELK Stack | SRE Lead |
| A.12.4.1 Event Logging | Audit Logging | CMP-AUD-002 | Audit trails | ELK Stack | Security Architect |
| A.12.4.2 Protection of Logs | Log Integrity | CMP-AUD-002 | Immutable storage | S3/WORM | Security Architect |
| A.12.4.3 Administrator Logs | Admin Logging | CMP-AUD-002 | Admin logs | SIEM | Security Team |
| A.12.5 Control of Operational Software | Patch Management | SEC-APP-003 | Patch management | Patch Manager | IT Admin |
| A.12.6 Technical Vulnerability | Vulnerability Management | SEC-APP-003 | Scanner | Vulnerability Reports | Security Team |
| A.12.6.1 Vulnerability Response | Patch Policy | SEC-APP-003 | SLAs | Patch Reports | IT Admin |
| A.13.1 Network Security | Network Security | SEC-NET-001 | Firewall | Firewall Rules | Network Engineer |
| A.13.1.1 Network Controls | Network Segmentation | SEC-NET-001 | VPC | Cloud Console | Network Engineer |
| A.13.1.2 Security of Network Services | VPN | SEC-NET-001 | VPN | VPN Logs | Network Engineer |
| A.13.2 Information Transfer | Transfer Policy | DAT-PRV-002 | DLP | DLP Logs | DPO |
| A.14.1 System Acquisition | Secure Development | SEC-APP-005 | SDLC | GitHub | Security Champion |
| A.14.1.1 Security Requirements | Security Requirements | GOV-ARC-001 | Requirements | JIRA | Security Architect |
| A.14.2 Security Development | Secure SDLC | SEC-APP-005 | SAST/DAST | Scan Reports | Security Champion |
| A.14.2.1 Secure Development Policy | Secure Coding | SEC-APP-005 | Guidelines | Confluence | Security Champion |
| A.14.2.2 Change Control | Change Control | GOV-APP-003 | CI/CD | Jenkins | DevOps |
| A.14.2.3 Technical Review | Code Review | GOV-REV-003 | Review process | GitHub | Tech Lead |
| A.14.2.4 System Acceptance | Acceptance Testing | OPS-DEP-002 | Test reports | Test Logs | QA Lead |
| A.15.1 Supplier Relationships | Vendor Management | GOV-APP-002 | Vendor assessment | Vendor Portal | Procurement |
| A.15.1.1 Information Security | Vendor Policy | GOV-APP-002 | Contracts | Contracts | Legal |
| A.15.2 Supplier Service Delivery | SLA Management | GOV-APP-002 | SLA monitoring | Monitoring | Vendor Manager |
| A.16.1 Management of Security Incidents | Incident Response | OPS-MON-004 | IR plan | ServiceNow | Security Team |
| A.16.1.1 Incident Management | Incident Process | OPS-MON-004 | Response process | ServiceNow | Security Team |
| A.16.1.2 Incident Reporting | Reporting | OPS-MON-004 | Escalation | ServiceNow | Security Team |
| A.16.1.3 Evidence Collection | Forensics | OPS-MON-004 | Evidence | Forensics | Security Team |
| A.17.1 Business Continuity | BCP | OPS-MON-004 | DR plan | DR Documents | COO |
| A.17.1.1 BCP Planning | DR Planning | OPS-MON-004 | DR tests | Test Reports | SRE Lead |
| A.17.2 Redundancy | HA/DR | OPS-DEP-001 | Redundancy | Monitoring | SRE Lead |
| A.18.1 Compliance with Legal | Legal Compliance | CMP-AUD-001 | Compliance | G-Drive | Legal |
| A.18.1.1 Intellectual Property | IP Policy | DAT-PRV-001 | Classification | IP Register | Legal |
| A.18.1.2 Recording | Audit Trails | CMP-AUD-001 | Logging | ELK Stack | Security Architect |
| A.18.1.3 Personal Data Protection | PDPA Compliance | DAT-PRV-001 | DPO | DPO Records | DPO |
| A.18.1.4 Privacy | Privacy Policy | DAT-PRV-001 | Privacy | Privacy Notice | DPO |
| A.18.2 Review | Compliance Review | CMP-AUD-001 | Reviews | Reports | Compliance |

---

## 3. Policy Hierarchy

```
┌─────────────────────────────────────────────────────────────────┐
│                     EXTERNAL FRAMEWORKS                           │
│     ISO 27001 | PDPA | GDPR | SOC2 | PCI DSS | HIPAA          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ENTERPRISE POLICIES                          │
│  Security Policy | Data Policy | Acceptable Use Policy          │
│  | HR Security Policy | Vendor Policy                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      STANDARDS & PROCEDURES                       │
│  Security Standards | Data Handling Standards | Access Standards │
│  | Encryption Standards | Network Standards                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        TECHNICAL CONTROLS                         │
│  IAM | DLP | SIEM | EDR | WAF | Vulnerability Scanner         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      EVIDENCE & AUDIT                             │
│  Logs | Reports | Certificates | Review Records                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Control Mapping Tables

### 4.1 PDPA Mapping

| PDPA Article | Requirement | Internal Policy | Control ID | Technical Implementation | Evidence |
|--------------|-------------|-----------------|------------|------------------------|----------|
| Section 23 | Consent Required | Privacy Policy | DAT-PRV-001 | Consent management | Consent DB |
| Section 24 | Purpose Limitation | Privacy Policy | DAT-PRV-001 | Purpose tracking | System config |
| Section 25 | Data Minimization | Data Policy | DAT-PRV-001 | Collection limits | DLP rules |
| Section 26 | Accuracy | Data Quality Policy | DAT-PRV-001 | Data validation | QC reports |
| Section 27 | Storage Limitation | Retention Policy | DAT-PRV-004 | Auto-deletion | Retention logs |
| Section 28 | Security | Security Policy | SEC-NET-004 | Encryption | Encryption logs |
| Section 29 | Breach Notification | Incident Response | OPS-MON-004 | Breach process | Incident records |
| Section 30 | Cross-border | Data Transfer Policy | DAT-PRV-002 | Transfer controls | Transfer logs |
| Section 37 | Data Breach | Breach Response | OPS-MON-004 | Response plan | Breach reports |
| Section 40 | Consent | Consent Management | DAT-PRV-001 | Consent platform | Consent records |
| Section 41 | Access Rights | Subject Access | DAT-PRV-005 | SAR process | SAR logs |
| Section 42 | Correction | Data Correction | DAT-PRV-005 | Correction process | Correction logs |
| Section 43 | Deletion | Right to Deletion | DAT-PRV-005 | Deletion process | Deletion logs |
| Section 44 | Restriction | Processing Restriction | DAT-PRV-005 | Restriction flags | System logs |
| Section 45 | Portability | Data Portability | DAT-PRV-005 | Export function | Export logs |

### 4.2 SOC 2 Mapping

| Trust Service Criteria | Requirement | Control ID | Evidence |
|-----------------------|-------------|------------|----------|
| CC6.1 Logical Access | Secure authentication | SEC-IAM-001 | IAM logs |
| CC6.2 Logical Access | Authorization | SEC-IAM-001 | Access logs |
| CC6.3 Logical Access | Password management | SEC-IAM-002 | Password policy |
| CC6.4 Logical Access | Access review | SEC-IAM-03 | Review reports |
| CC6.5 Logical Access | Multi-factor auth | SEC-IAM-01 | MFA logs |
| CC6.6 Logical Access | Change management | GOV-APP-03 | Change logs |
| CC6.7 Logical Access | Security incidents | OPS-MON-04 | Incident reports |
| CC7.1 System Operations | Vulnerability management | SEC-APP-03 | Vulnerability scans |
| CC7.2 System Operations | Patch management | SEC-APP-03 | Patch reports |
| CC7.4 System Operations | Incident response | OPS-MON-04 | Response logs |
| CC8.1 Change Management | Change process | GOV-APP-03 | Change records |
| CC8.2 Change Management | Testing | OPS-DEP-02 | Test results |
| CC9.1 Risk Assessment | Risk assessment | Risk Register | Risk reports |
| CC9.2 Risk Mitigation | Mitigation | Control Matrix | Mitigation plans |

---

## 5. Implementation Requirements

### 5.1 Control Implementation Checklist

- [ ] All policies documented in central repository
- [ ] Policies mapped to external frameworks
- [ ] Technical controls implemented
- [ ] Evidence collection automated
- [ ] Control owners assigned
- [ ] Review schedules established
- [ ] Gap analysis completed
- [ ] Remediation plan in place

### 5.2 Audit Readiness Checklist

- [ ] All controls have evidence location documented
- [ ] Evidence is accessible within 60 seconds
- [ ] Control owners can provide evidence on demand
- [ ] Recent audit completed with no findings
- [ ] Remediation items addressed

---

**Document Owner:** สุรศักดิ์ ศรีสะอาด  
**Last Updated:** 2026-02-14  
**Version:** 8.1.0  
**Status:** Approved
