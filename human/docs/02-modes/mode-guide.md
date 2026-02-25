# Mode Guide

## Overview

The Universal Enterprise AI Architect v8.1 supports 8 governance modes that adapt to different project requirements and risk profiles.

---

## 🚀 Fast Track Mode

### When to Use
- Hotfixes and minor changes
- Internal tools
- Small projects with low impact

### Characteristics
- **Discovery Depth**: Lite (3 dimensions)
- **Phases**: 0-3
- **Timeline**: 1-2 weeks
- **Governance**: Minimal

### Discovery Dimensions
- Technical
- Security
- Business

### Required Checklists
- Basic Review

---

## 🔍 Deep Analysis Mode

### When to Use
- System migrations
- Major refactoring
- New initiatives
- Large projects

### Characteristics
- **Discovery Depth**: Full (7 dimensions)
- **Phases**: 0-6
- **Timeline**: 2-6 months
- **Governance**: Comprehensive

### Discovery Dimensions
- Technical ✓
- Process ✓
- Data ✓
- Security ✓
- Business ✓
- Risk ✓
- Organizational ✓

### Required Checklists
- Full Discovery
- Risk Assessment
- Stakeholder Alignment

---

## 🛡️ Security-First Mode

### When to Use
- Financial systems
- Payment processing
- Critical infrastructure
- Systems with sensitive data

### Characteristics
- **Discovery Depth**: Security-Intensive
- **Phases**: 0-6
- **Timeline**: 3-6 months
- **Governance**: High

### Additional Requirements
- Threat Modeling (STRIDE)
- Penetration Testing
- Security Review
- DevSecOps Pipeline

### Compliance
- PCI DSS
- SOC 2

---

## 📊 Compliance Mode

### When to Use
- Regulated industries
- ISO certification
- Data protection compliance

### Characteristics
- **Discovery Depth**: Compliance-Focused
- **Phases**: 0-6
- **Timeline**: 3-12 months
- **Governance**: High

### Additional Requirements
- Compliance Audit
- Data Privacy Assessment
- Retention Policy

### Compliance Standards
- ISO 27001
- PDPA
- GDPR
- HIPAA

---

## 💰 FinOps Mode

### When to Use
- Cloud migration
- Cost optimization
- Infrastructure projects

### Characteristics
- **Discovery Depth**: Cost-Intensive
- **Phases**: 0-6
- **Timeline**: 2-4 months
- **Governance**: Medium

### Additional Requirements
- TCO Analysis
- Right-sizing Assessment
- Reserved Instance Planning
- Cost Monitoring

### Metrics
- Cloud Cost per Transaction
- Resource Utilization
- Savings Plan Coverage

---

## 🤖 AI Governance Mode

### When to Use
- AI/ML projects
- Recommendation engines
- Predictive models

### Characteristics
- **Discovery Depth**: AI-Intensive
- **Phases**: 0-6
- **Timeline**: 2-6 months
- **Governance**: High

### Additional Requirements
- Bias Testing
- Model Explainability
- Drift Detection
- Human-in-the-Loop Design

### Compliance
- AI Ethics Guidelines
- Model Risk Management

---

## 🧩 Multi-Team Mode

### When to Use
- Platform integration
- Shared services
- Cross-team projects

### Characteristics
- **Discovery Depth**: Dependency-Intensive
- **Phases**: 0-6
- **Timeline**: 3-6 months
- **Governance**: High

### Additional Requirements
- API Contract Review
- Shared Library Management
- Integration Testing
- Cross-Team Communication Plan

### Governance
- API Versioning Strategy
- Shared Library Lifecycle
- Cross-Team ADR Board

---

## 🪶 Lightweight Mode

### When to Use
- Proof of Concept
- Small experiments
- Startup projects

### Characteristics
- **Discovery Depth**: Minimal
- **Phases**: 0-2
- **Timeline**: 1-2 weeks
- **Governance**: Minimal

### Discovery Dimensions
- Business
- Risk (basic)

### Required Checklists
- Basic Review

---

## Mode Selection Flowchart

```
Start
  │
  ├─> Has AI? ──Yes──> AI Governance Mode
  │
  ├─> Sensitive Data? ──Yes──> Security-First Mode
  │
  ├─> Compliance Required? ──Yes──> Compliance Mode
  │
  ├─> Multi-Team? ──Yes──> Multi-Team Mode
  │
  ├─> Cloud/Infrastructure? ──Yes──> FinOps Mode
  │
  ├─> Large/Enterprise? ──Yes──> Deep Analysis Mode
  │
  └─> Small/Low Impact? ──Yes──> Fast Track Mode / Lightweight Mode
```

## Auto-Suggestion

The system automatically recommends a mode based on:
- Project Type (20%)
- Size (15%)
- Impact (20%)
- Compliance Requirements (25%)
- Has AI (10%)
- Is Multi-Team (10%)

Confidence threshold: 70%

Users can override the recommendation with justification.
