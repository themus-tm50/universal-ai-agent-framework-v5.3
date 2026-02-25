# CI/CD Pipeline Documentation
## Governance OS v9.0

---

## Overview

The CI/CD pipeline for Governance OS is designed with enterprise-grade quality gates, security automation, and zero-downtime deployments.

**Pipeline Philosophy:** "Every commit is a potential production release"

---

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DEVELOPER WORKFLOW                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  PULL REQUEST                                                  │
│  ├── Code Quality (Black, Ruff)                               │
│  ├── Security Scan (Bandit, Safety, Trivy)                    │
│  ├── Schema Validation (JSON Schema, OPA)                     │
│  ├── Unit Tests (pytest, 80% coverage)                        │
│  └── Quick Integration Test                                    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼ (Merge to main)
┌─────────────────────────────────────────────────────────────────┐
│  MAIN BRANCH                                                   │
│  ├── Full Integration Tests (15 tests)                          │
│  ├── Chaos Engineering (6 failure scenarios)                   │
│  ├── Performance Baseline (k6)                                │
│  └── Build & Push Docker Image                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STAGING DEPLOYMENT                                            │
│  ├── Database Migration Check                                 │
│  ├── Blue-Green Deployment                                      │
│  ├── Smoke Tests                                              │
│  └── Approval Gate                                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼ (Tag: v*)
┌─────────────────────────────────────────────────────────────────┐
│  PRODUCTION DEPLOYMENT                                         │
│  ├── Blue-Green Deployment                                      │
│  ├── Smoke Tests                                               │
│  ├── Automated Rollback (on failure)                           │
│  └── Slack Notification                                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Workflows

### 1. PR Checks (`.github/workflows/pr-checks.yml`)

**Triggers:** Pull requests to `main` or `develop`

**Jobs:**
| Job | Purpose | Time |
|-----|---------|------|
| `lint` | Code formatting (Black), linting (Ruff), security (Bandit, Safety) | 2 min |
| `validate-schemas` | JSON Schema validation, OPA policy compilation | 1 min |
| `unit-tests` | pytest with coverage, 80% threshold | 3 min |
| `docker-build` | Docker image build, Trivy vulnerability scan | 5 min |
| `quick-integration` | Fast integration tests (no chaos) | 5 min |

**Quality Gates:**
- ✅ Code formatted with Black
- ✅ No linting errors (Ruff)
- ✅ Security scan passed (Bandit -ll)
- ✅ No critical vulnerabilities (Safety)
- ✅ Unit test coverage ≥ 80%
- ✅ Docker image builds successfully
- ✅ No critical CVEs in image (Trivy)

### 2. Integration Tests (`.github/workflows/integration-tests.yml`)

**Triggers:**
- Push to `main` or `develop`
- Daily schedule (2 AM UTC)
- Manual dispatch (with category selection)

**Categories:**
- `all` - Full test suite (15 tests)
- `lifecycle` - E2E lifecycle tests only (3 tests)
- `chaos` - Chaos engineering tests only (6 tests)
- `quick` - Fast tests without chaos

**Jobs:**
| Job | Purpose | Time |
|-----|---------|------|
| `full-integration` | All 15 integration tests | 15-20 min |
| `lifecycle-tests` | E2E lifecycle tests | 10 min |
| `chaos-tests` | Failure scenario tests | 15 min |
| `quick-tests` | Fast integration tests | 5 min |
| `performance-baseline` | k6 load testing (main only) | 10 min |

**Success Criteria:**
- **MVP:** 13/15 tests pass (87%)
- **Production:** 15/15 tests pass (100%)

### 3. Deployment (`.github/workflows/deploy.yml`)

**Triggers:**
- Push to `main` (staging)
- Tag `v*` (production)
- Manual dispatch

**Environments:**
- **Staging:** `https://staging.governance-os.example.com`
- **Production:** `https://governance-os.example.com`

**Deployment Strategy:** Blue-Green
- Zero-downtime deployments
- Instant rollback capability
- Automated smoke tests
- Slack notifications

**Jobs:**
| Job | Purpose | Time |
|-----|---------|------|
| `build` | Build and push Docker image to GHCR | 5 min |
| `migration-check` | Validate database migrations | 3 min |
| `deploy-staging` | Deploy to staging environment | 5 min |
| `deploy-production` | Blue-green deployment to production | 10 min |
| `rollback` | Automated rollback on failure | 2 min |

---

## Local Development

### Makefile Commands

```bash
# Install dependencies
make install-dev

# Run all tests
make test

# Run specific test categories
make test-unit        # Fast unit tests
make test-integration # Full integration tests
make test-lifecycle   # E2E lifecycle tests
make test-chaos       # Chaos engineering tests

# Code quality
make lint             # Check code style
make format           # Auto-format code
make security         # Run security scans

# Docker operations
make docker-up        # Start infrastructure
make docker-down      # Stop infrastructure
make docker-logs      # View logs

# Database
make migrate          # Run migrations
make migrate-check    # Check migration status

# Full CI pipeline locally
make ci
```

---

## Security Automation

### SAST (Static Application Security Testing)

**Tool:** Bandit  
**Configuration:** `-ll` (medium and high severity)  
**Integration:** PR checks, blocks merge on failures

### SCA (Software Composition Analysis)

**Tool:** Safety  
**Purpose:** Check Python dependencies for known CVEs  
**Integration:** PR checks, weekly Dependabot updates

### Container Scanning

**Tool:** Trivy  
**Scans:** OS packages, application dependencies  
**Integration:** Docker build job, uploads SARIF to GitHub Security tab

### Secret Scanning

**Tool:** GitHub Advanced Security  
**Scans:** Commits for leaked credentials  
**Integration:** Automatic on all pushes

---

## Quality Gates

### Code Coverage

| Component | Minimum | Target |
|-----------|---------|--------|
| Unit Tests | 80% | 90% |
| Integration Tests | N/A | 100% scenarios |

### Performance Baseline

| Metric | Threshold |
|--------|-----------|
| API Response Time (p95) | < 200ms |
| Database Query Time (p95) | < 50ms |
| Cache Hit Rate | > 80% |
| Error Rate | < 0.1% |

### Security Score

| Level | Criteria |
|-------|----------|
| 🔴 Critical | 0 vulnerabilities |
| 🟠 High | 0 vulnerabilities |
| 🟡 Medium | < 5 vulnerabilities |
| 🟢 Low | Acceptable |

---

## Deployment Environments

### Staging

**Purpose:** Pre-production validation  
**Data:** Synthetic data (no PII)  
**Access:** Development team  
**Auto-deploy:** On every merge to `main`

### Production

**Purpose:** Live system  
**Data:** Real production data  
**Access:** Limited (SRE team)  
**Deploy:** Only on version tags (`v*`)

**Protection Rules:**
- Required reviewers: 2
- Required status checks: All must pass
- Required deployments: Staging first

---

## Rollback Procedures

### Automatic Rollback

Triggered when:
- Smoke tests fail
- Health checks fail
- Error rate > 1%

**Process:**
1. Detect failure
2. Switch traffic to previous color (blue/green)
3. Notify Slack
4. Keep failed deployment for investigation (5 minutes)
5. Cleanup after investigation

### Manual Rollback

```bash
# Using kubectl
kubectl rollout undo deployment/governance-api -n governance-production

# Verify rollback
kubectl rollout status deployment/governance-api -n governance-production
```

---

## Notifications

### Slack Integration

**Channels:**
- `#governance-os-ci` - Build notifications
- `#governance-os-deployments` - Deployment notifications
- `#governance-os-alerts` - Failure alerts

**Events:**
- ✅ Build success
- ❌ Build failure
- 🚀 Deployment start
- ✅ Deployment success
- ⚠️ Rollback triggered

---

## Troubleshooting

### Common Issues

**Issue:** Integration tests timeout  
**Solution:** Increase Docker resources (CPU/Memory)

**Issue:** OPA policies fail to compile  
**Solution:** Run `make opa-check` locally

**Issue:** Database migration fails  
**Solution:** Check migration order, run `make migrate-check`

**Issue:** Docker build fails  
**Solution:** Clear cache `make docker-clean`, then `make docker-build`

### Debug Commands

```bash
# View workflow logs
gh run list
gh run view <run-id>

# Check PR status
gh pr checks

# Trigger manual workflow
gh workflow run integration-tests.yml -f test_category=chaos
```

---

## Best Practices

1. **Never skip CI checks** - All checks must pass before merge
2. **Write tests first** - TDD for new features
3. **Keep builds fast** - Target < 10 minutes for PR checks
4. **Monitor post-deploy** - Watch metrics for 30 minutes after deploy
5. **Document failures** - Update runbooks when issues occur

---

## Configuration

### Required Secrets

| Secret | Purpose |
|--------|---------|
| `GITHUB_TOKEN` | Package registry access |
| `KUBECONFIG_STAGING` | Staging cluster access |
| `KUBECONFIG_PRODUCTION` | Production cluster access |
| `SLACK_WEBHOOK_URL` | Slack notifications |

### Branch Protection

**Main branch:**
- Require pull request reviews (2)
- Require status checks to pass
- Require conversation resolution
- Include administrators

---

## Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Deployment Frequency | Daily | TBD |
| Lead Time for Changes | < 1 day | TBD |
| Change Failure Rate | < 5% | TBD |
| Mean Time to Recovery | < 30 min | TBD |

---

**Document Version:** 1.0  
**Last Updated:** 2026-02-14  
**Maintainer:** สุรศักดิ์ ศรีสะอาด
