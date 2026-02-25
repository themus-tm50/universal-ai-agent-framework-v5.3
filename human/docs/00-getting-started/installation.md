# Getting Started Guide

## Prerequisites

Before implementing the Universal Enterprise AI Architect v8.1 framework, ensure you have:

- **Python 3.9+** - For running the FastAPI governance kernel
- **PostgreSQL 14+** - For the governance database
- **Node.js 18+** - For frontend integrations
- **Git** - For version control
- **Docker & Docker Compose** - For containerization (optional)

## Quick Start

### 1. Clone the Repository

```
bash
git clone https://github.com/your-org/universal-ai-agent-framework-v5.3.git
cd universal-ai-agent-framework-v5.3
```

### 2. Set Up the Database

```
bash
# Using PostgreSQL directly
psql -U admin -d governance -f database/schema-v8.1.sql

# Or using Docker
docker-compose up -d postgres
```

### 3. Install Python Dependencies

```
bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```
bash
cp .env.example .env
# Edit .env with your configuration
```

### 5. Run the Governance API

```
bash
# Development
python governance-kernel/api/enterprise_governance_api.py

# Or with uvicorn
uvicorn governance-kernel.api.enterprise_governance_api:app --reload
```

The API will be available at `http://localhost:8081`

## Initial Setup

### 1. Create Your First Project

```
bash
curl -X POST http://localhost:8081/v1/projects \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "projectName": "My First Project",
    "projectType": "software",
    "size": "medium",
    "impact": "high",
    "teamSize": 5
  }'
```

### 2. Check Mode Recommendation

```
bash
curl http://localhost:8081/v1/projects/<project_id>/mode-recommendation \
  -H "Authorization: Bearer <token>"
```

### 3. Run Discovery

```
bash
curl -X POST http://localhost:8081/v1/projects/<project_id>/discovery \
  -H "Authorization: Bearer <token>" \
  -d '["technical", "security", "business"]'
```

## Project Structure

```
universal-ai-agent-framework-v5.3/
├── machine/                 # Machine-readable configs
│   ├── schemas/            # JSON schemas
│   ├── rules/              # Rule configurations
│   ├── checklists/         # Checklists
│   └── metrics/            # KPI definitions
├── human/                  # Human-readable docs
│   ├── docs/               # Documentation
│   ├── governance/         # Governance guides
│   ├── knowledge/          # Knowledge base
│   ├── playbook/           # Playbooks
│   └── community/          # Community resources
├── governance-kernel/      # API implementation
│   └── api/                # FastAPI endpoints
└── database/               # Database schemas
```

## Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql://admin:secret@localhost:5432/governance

# JWT
JWT_SECRET=your-secret-key

# API
API_HOST=0.0.0.0
API_PORT=8081

# Integrations (optional)
JIRA_URL=https://your-domain.atlassian.net
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
```

### Database Configuration

The governance kernel uses PostgreSQL. Key tables:

- `enterprise_projects` - Project registry
- `project_dependencies` - Dependency tracking
- `human_review_queue` - Review requests
- `audit_trail` - Audit log
- `policy_versions` - Policy management

## Next Steps

1. **Review the Documentation**
   - Read the README.md for overview
   - Check the CHANGELOG.md for updates

2. **Explore the Knowledge Base**
   - Review compliance requirements
   - Check risk library
   - Look at pattern catalog

3. **Set Up Integrations**
   - Configure Jira integration
   - Set up Slack notifications
   - Enable CI/CD webhooks

4. **Onboard Your Team**
   - Share the documentation
   - Set up Community of Practice
   - Conduct training sessions

## Support

- **Documentation**: See the `human/` directory
- **Issues**: Create an issue in the repository
- **Questions**: Reach out to the framework owner

## Version Information

- **Framework Version**: 8.1.0
- **Last Updated**: 2026-02-14
- **Owner**: สุรศักดิ์ ศรีสะอาด
