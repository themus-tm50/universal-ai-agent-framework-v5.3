# SRE (Site Reliability Engineering) Playbook

## Overview
Site Reliability Engineering combines software engineering and operations to build and run reliable systems.

## Core Principles

### 1. Toil Reduction
- Automate repetitive tasks
- Measure toil
- Eliminate root causes

### 2. Error Budgets
- Define reliability targets
- Balance velocity vs reliability
- Allow controlled risk-taking

### 3. Service Level Indicators (SLIs)
| Type | Description |
|------|-------------|
| Availability | % of requests successful |
| Latency | Response time percentiles |
| Error Rate | % of failed requests |
| Throughput | Requests per second |

### 4. Service Level Objectives (SLOs)
- Specific, measurable targets
- Based on user needs
- Documented and communicated

### 5. Service Level Agreements (SLAs)
- Contractual commitments
- Consequences for missing
- Legal/business binding

## Practices

### Monitoring
- Golden signals: latency, traffic, errors, saturation
- SLI dashboards
- Alerting thresholds

### Incident Management
- Runbooks
- Post-mortems (blameless)
- Continuous improvement

### Change Management
- Progressive rollouts
- Feature flags
- Canary deployments

### Capacity Planning
- Demand forecasting
- Performance testing
- Cost optimization

## On-Call

### Responsibilities
- Respond to alerts
- Triage incidents
- Escalate when needed

### Best Practices
- Clear escalation paths
- Appropriate workload
- Mental health matters
