"""
Enterprise Governance API for Universal Enterprise AI Architect v8.1
Version: 8.1.0
Author: Surasak Srisaard
Description: Core API for project initiation, discovery, phase management, and governance
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, Query, Path
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncpg
import asyncio
import json
import uuid
from jose import JWTError, jwt

app = FastAPI(
    title="Enterprise Governance API",
    version="8.1.0",
    description="Universal Enterprise AI Architect v8.1 - Core Governance API"
)
security = HTTPBearer()

# Database connection pool
db_pool: asyncpg.Pool = None

# ============== Enums ==============

class ProjectType(str, Enum):
    SOFTWARE = "software"
    INFRASTRUCTURE = "infrastructure"
    DATA = "data"
    AI = "ai"
    BUSINESS_PROCESS = "business-process"
    OTHER = "other"

class ProjectSize(str, Enum):
    XS = "xs"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    ENTERPRISE = "enterprise"

class ProjectImpact(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class GovernanceMode(str, Enum):
    FAST_TRACK = "fast-track"
    DEEP_ANALYSIS = "deep-analysis"
    SECURITY_FIRST = "security-first"
    COMPLIANCE = "compliance"
    FINOPS = "finops"
    AI_GOVERNANCE = "ai-governance"
    MULTI_TEAM = "multi-team"
    LIGHTWEIGHT = "lightweight"

class PhaseStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    SKIPPED = "SKIPPED"
    BLOCKED = "BLOCKED"

class DiscoveryDimension(str, Enum):
    TECHNICAL = "technical"
    PROCESS = "process"
    DATA = "data"
    SECURITY = "security"
    BUSINESS = "business"
    RISK = "risk"
    ORGANIZATIONAL = "organizational"

class ReviewStatus(str, Enum):
    PENDING = "PENDING"
    CLAIMED = "CLAIMED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ESCALATED = "ESCALATED"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"

class ReviewDecision(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    REQUEST_CHANGES = "REQUEST_CHANGES"
    ESCALATE = "ESCALATE"

class Priority(int, Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    MINIMAL = 5

# ============== Pydantic Models ==============

class ProjectBrief(BaseModel):
    """Project brief schema for Phase 0"""
    projectName: str
    projectType: ProjectType
    description: Optional[str] = None
    size: ProjectSize
    impact: ProjectImpact
    teamSize: int = 1
    technologies: List[str] = []
    budget: Optional[float] = None
    cloudCostMonthly: Optional[float] = None
    timelineMonths: Optional[float] = None
    stakeholders: List[str] = []
    dependencies: List[str] = []
    complianceRequired: List[str] = []
    hasAI: bool = False
    hasSensitiveData: bool = False
    isMultiTeam: bool = False
    businessOwner: Optional[str] = None
    technicalOwner: Optional[str] = None
    riskAppetite: str = "medium"
    dataClassification: str = "internal"

class ProjectResponse(BaseModel):
    projectId: str
    projectName: str
    projectType: str
    mode: str
    status: str
    createdAt: datetime
    updatedAt: datetime

class PhaseConfig(BaseModel):
    phase: str
    status: PhaseStatus
    depth: str
    dimensions: List[str] = []
    startedAt: Optional[datetime] = None
    completedAt: Optional[datetime] = None
    deliverables: List[str] = []

class DiscoveryResult(BaseModel):
    dimension: DiscoveryDimension
    status: str
    findings: Dict[str, Any] = {}
    risks: List[str] = []
    recommendations: List[str] = []
    score: float = 0.0

class ModeRecommendation(BaseModel):
    recommendedMode: GovernanceMode
    confidence: float
    alternativeModes: List[str] = []
    justification: str
    requiredChecklists: List[str] = []

class DependencyItem(BaseModel):
    dependencyId: str
    type: str
    name: str
    version: Optional[str] = None
    status: str = "active"
    criticality: str = "medium"
    owner: Optional[str] = None
    apiContract: Optional[Dict[str, Any]] = None

class ConfidenceBreakdown(BaseModel):
    model_self_score: float = Field(..., ge=0, le=1)
    historical_accuracy_weighted: float = Field(..., ge=0, le=1)
    regression_delta_score: float = Field(..., ge=-1, le=1)
    calibrated_score: float = Field(..., ge=0, le=1)

class RiskAssessment(BaseModel):
    risk_level: str
    risk_factors: List[str]
    mitigation_suggestions: List[str]
    compliance_concerns: List[str]

class ReviewRequest(BaseModel):
    decision_id: str
    review_type: str
    title: str
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM
    deadline_minutes: int = 30
    agent_recommendation: Optional[Dict[str, Any]] = None
    confidence_scores: Optional[ConfidenceBreakdown] = None
    risk_assessment: Optional[RiskAssessment] = None
    context_url: Optional[str] = None
    attachments: Optional[List[Dict[str, str]]] = None
    assigned_to: Optional[str] = None
    notification_channels: List[str] = ["slack", "email"]

class ReviewResponse(BaseModel):
    review_id: str
    decision_id: str
    status: ReviewStatus
    priority: int
    created_at: datetime
    deadline_at: datetime
    assigned_to: Optional[str]
    queue_position: Optional[int]

class ReviewDetail(BaseModel):
    review_id: str
    decision_id: str
    status: ReviewStatus
    priority: int
    title: str
    description: Optional[str]
    review_type: str
    agent_recommendation: Optional[Dict[str, Any]]
    confidence_scores: Optional[ConfidenceBreakdown]
    risk_assessment: Optional[RiskAssessment]
    context_url: Optional[str]
    attachments: Optional[List[Dict[str, str]]]
    created_at: datetime
    deadline_at: datetime
    assigned_to: Optional[str]
    claimed_by: Optional[str]
    claimed_at: Optional[datetime]
    reviewer_decision: Optional[ReviewDecision]
    reviewer_notes: Optional[str]
    reviewed_at: Optional[datetime]

class ReviewAction(BaseModel):
    decision: ReviewDecision
    notes: Optional[str] = None
    override_confidence: Optional[float] = None

# ============== Authentication ==============

def _get_jwt_secret() -> str:
    """
    Get JWT secret from environment or raise error.
    NEVER use hardcoded secrets in production.
    """
    import os
    secret = os.environ.get("JWT_SECRET_KEY")
    if not secret:
        raise RuntimeError(
            "JWT_SECRET_KEY environment variable must be set. "
            "For development, set JWT_SECRET_KEY=your-secret-here"
        )
    return secret


async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token and return user info"""
    try:
        secret = _get_jwt_secret()
        payload = jwt.decode(credentials.credentials, secret, algorithms=["HS256"])
        return {
            "user_id": payload.get("sub"),
            "role": payload.get("role", "reviewer"),
            "email": payload.get("email")
        }
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def require_admin(user: dict = Depends(verify_token)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

# ============== Phase 0: Project Initiation ==============

@app.post("/v1/projects", response_model=ProjectResponse)
async def create_project(
    brief: ProjectBrief,
    user: dict = Depends(verify_token)
):
    """
    Phase 0: Project Initiation
    Create a new project with automatic mode recommendation
    """
    project_id = f"PRJ-{uuid.uuid4().hex[:12].upper()}"
    now = datetime.utcnow()
    
    # Auto-suggest mode based on project characteristics
    mode_recommendation = await calculate_mode_recommendation(brief)
    
    # Store project in database
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO enterprise_projects (
                project_id, project_name, project_type, size, impact,
                team_size, technologies, budget, cloud_cost_monthly,
                timeline_months, stakeholders, dependencies,
                compliance_required, has_ai, has_sensitive_data,
                is_multi_team, business_owner, technical_owner,
                risk_appetite, data_classification,
                governance_mode, status, created_at, updated_at,
                created_by
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, $22, $23, $24, $25)
        """,
            project_id, brief.projectName, brief.projectType.value, brief.size.value,
            brief.impact.value, brief.teamSize, json.dumps(brief.technologies),
            brief.budget, brief.cloudCostMonthly, brief.timelineMonths,
            json.dumps(brief.stakeholders), json.dumps(brief.dependencies),
            json.dumps(brief.complianceRequired), brief.hasAI, brief.hasSensitiveData,
            brief.isMultiTeam, brief.businessOwner, brief.technicalOwner,
            brief.riskAppetite, brief.dataClassification,
            mode_recommendation.recommendedMode.value, "INITIATED", now, now,
            user.get("user_id")
        )
        
        # Log to audit trail
        await conn.execute("""
            INSERT INTO audit_trail (
                actor_type, actor_id, action, action_category,
                resource_type, resource_id, after_state
            ) VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, 'HUMAN', user.get("user_id"), 'project_created', 'CREATE',
            'enterprise_project', project_id,
            json.dumps({"project_name": brief.projectName, "mode": mode_recommendation.recommendedMode.value})
        )
    
    return ProjectResponse(
        projectId=project_id,
        projectName=brief.projectName,
        projectType=brief.projectType.value,
        mode=mode_recommendation.recommendedMode.value,
        status="INITIATED",
        createdAt=now,
        updatedAt=now
    )

async def calculate_mode_recommendation(brief: ProjectBrief) -> ModeRecommendation:
    """
    Auto-suggest governance mode based on project characteristics
    Implements the mode selection logic from mode-selection-rules.json
    """
    # AI Governance mode if has AI
    if brief.hasAI:
        return ModeRecommendation(
            recommendedMode=GovernanceMode.AI_GOVERNANCE,
            confidence=0.95,
            alternativeModes=["deep-analysis"],
            justification="Project involves AI/ML components requiring AI governance",
            requiredChecklists=["bias-testing", "explainability", "model-risk", "drift-detection"]
        )
    
    # Security-First for financial/payment systems
    if any(x in brief.complianceRequired for x in ["PCI-DSS", "SOC2"]) or brief.hasSensitiveData:
        return ModeRecommendation(
            recommendedMode=GovernanceMode.SECURITY_FIRST,
            confidence=0.9,
            alternativeModes=["compliance", "deep-analysis"],
            justification="Project requires security compliance (PCI-DSS/SOC2) or handles sensitive data",
            requiredChecklists=["security-review", "threat-modeling", "penetration-testing"]
        )
    
    # Compliance mode for regulated industries
    if any(x in brief.complianceRequired for x in ["ISO27001", "PDPA", "GDPR", "HIPAA"]):
        return ModeRecommendation(
            recommendedMode=GovernanceMode.COMPLIANCE,
            confidence=0.85,
            alternativeModes=["security-first"],
            justification="Project requires compliance with data protection regulations",
            requiredChecklists=["compliance-audit", "data-privacy", "retention-policy"]
        )
    
    # Multi-Team for cross-team projects
    if brief.isMultiTeam or brief.teamSize >= 3:
        return ModeRecommendation(
            recommendedMode=GovernanceMode.MULTI_TEAM,
            confidence=0.9,
            alternativeModes=["deep-analysis"],
            justification="Project involves multiple teams requiring coordination",
            requiredChecklists=["api-contracts", "shared-library", "integration-testing"]
        )
    
    # FinOps for infrastructure/cloud projects
    if brief.projectType == ProjectType.INFRASTRUCTURE or (brief.cloudCostMonthly and brief.cloudCostMonthly > 5000):
        return ModeRecommendation(
            recommendedMode=GovernanceMode.FINOPS,
            confidence=0.7,
            alternativeModes=["deep-analysis"],
            justification="Infrastructure project or high cloud cost requiring FinOps",
            requiredChecklists=["cost-analysis", "right-sizing", "reservation-planning"]
        )
    
    # Fast Track for small projects
    if brief.size in [ProjectSize.XS, ProjectSize.SMALL] and brief.impact in [ProjectImpact.LOW, ProjectImpact.MEDIUM]:
        return ModeRecommendation(
            recommendedMode=GovernanceMode.FAST_TRACK,
            confidence=0.85,
            alternativeModes=["lightweight"],
            justification="Small project with low-medium impact suitable for fast track",
            requiredChecklists=["basic-review"]
        )
    
    # Default to Deep Analysis for large/critical projects
    if brief.size in [ProjectSize.LARGE, ProjectSize.ENTERPRISE] or brief.impact == ProjectImpact.CRITICAL:
        return ModeRecommendation(
            recommendedMode=GovernanceMode.DEEP_ANALYSIS,
            confidence=0.8,
            alternativeModes=["security-first"],
            justification="Large or critical project requiring thorough analysis",
            requiredChecklists=["full-discovery", "risk-assessment", "stakeholder-alignment"]
        )
    
    # Default
    return ModeRecommendation(
        recommendedMode=GovernanceMode.DEEP_ANALYSIS,
        confidence=0.6,
        alternativeModes=["fast-track"],
        justification="Default mode based on project characteristics",
        requiredChecklists=["standard-discovery"]
    )

@app.get("/v1/projects/{project_id}/mode-recommendation", response_model=ModeRecommendation)
async def get_mode_recommendation(
    project_id: str = Path(..., description="Project ID"),
    user: dict = Depends(verify_token)
):
    """Get mode recommendation for an existing project"""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT project_type, size, impact, team_size, has_ai,
                   has_sensitive_data, is_multi_team, cloud_cost_monthly,
                   compliance_required
            FROM enterprise_projects WHERE project_id = $1
        """, project_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Project not found")
    
    # Reconstruct brief for calculation
    brief = ProjectBrief(
        projectName="",
        projectType=ProjectType(row["project_type"]),
        size=ProjectSize(row["size"]),
        impact=ProjectImpact(row["impact"]),
        teamSize=row["team_size"],
        hasAI=row["has_ai"],
        hasSensitiveData=row["has_sensitive_data"],
        isMultiTeam=row["is_multi_team"],
        cloudCostMonthly=row["cloud_cost_monthly"],
        complianceRequired=json.loads(row["compliance_required"]) if row["compliance_required"] else []
    )
    
    return await calculate_mode_recommendation(brief)

@app.get("/v1/projects/{project_id}/phases", response_model=List[PhaseConfig])
async def get_project_phases(
    project_id: str = Path(..., description="Project ID"),
    user: dict = Depends(verify_token)
):
    """Get phase configuration for a project based on its mode"""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT governance_mode, project_type
            FROM enterprise_projects WHERE project_id = $1
        """, project_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Project not found")
    
    # Get phase configuration based on mode
    mode = row["governance_mode"]
    project_type = row["project_type"]
    
    # Load phase configuration (simplified - would load from rules in production)
    phases = get_phase_configuration(mode, project_type)
    
    return phases

def get_phase_configuration(mode: str, project_type: str) -> List[PhaseConfig]:
    """Get phase configuration based on mode and project type"""
    base_phases = [
        PhaseConfig(
            phase="Phase 0: Project Initiation",
            status=PhaseStatus.COMPLETED,
            depth="comprehensive",
            dimensions=["project-profile"],
            deliverables=["project-brief", "mode-recommendation"]
        ),
        PhaseConfig(
            phase="Phase 1: Adaptive Discovery",
            status=PhaseStatus.IN_PROGRESS,
            depth="full" if mode != "fast-track" else "lite",
            dimensions=["technical", "process", "data", "security", "business", "risk", "organizational"],
            deliverables=["discovery-report", "risk-register", "requirements"]
        ),
        PhaseConfig(
            phase="Phase 2: Strategic Planning",
            status=PhaseStatus.NOT_STARTED,
            depth="full",
            dimensions=["roi", "risk-mitigation", "resource-planning"],
            deliverables=["strategic-plan", "roi-analysis", "risk-mitigation-plan"]
        ),
        PhaseConfig(
            phase="Phase 3: Intelligent Execution",
            status=PhaseStatus.NOT_STARTED,
            depth="full",
            dimensions=["devsecops", "finops", "quality-assurance"],
            deliverables=["executed-solution", "test-results", "deployment"]
        ),
        PhaseConfig(
            phase="Phase 4: Comprehensive Validation",
            status=PhaseStatus.NOT_STARTED,
            depth="full",
            dimensions=["quality-gates", "user-acceptance", "knowledge-capture"],
            deliverables=["validation-report", "post-mortem", "documentation"]
        ),
        PhaseConfig(
            phase="Phase 5: Enterprise Integration",
            status=PhaseStatus.NOT_STARTED,
            depth="full" if mode not in ["fast-track", "lightweight"] else "skipped",
            dimensions=["multi-team-governance", "security-champion", "finops-practice"],
            deliverables=["integration-plan", "governance-setup"]
        ),
        PhaseConfig(
            phase="Phase 6: Organizational Learning",
            status=PhaseStatus.NOT_STARTED,
            depth="full" if mode not in ["fast-track", "lightweight"] else "skipped",
            dimensions=["knowledge-analytics", "framework-retrospective", "community"],
            deliverables=["analytics-report", "improvements", "pattern-registration"]
        )
    ]
    
    return base_phases

# ============== Phase 1: Discovery Dimensions ==============

@app.post("/v1/projects/{project_id}/discovery", response_model=List[DiscoveryResult])
async def run_discovery(
    project_id: str = Path(..., description="Project ID"),
    dimensions: Optional[List[DiscoveryDimension]] = None,
    user: dict = Depends(verify_token)
):
    """
    Phase 1: Run Discovery across specified dimensions
    """
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT governance_mode, project_type
            FROM enterprise_projects WHERE project_id = $1
        """, project_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Project not found")
    
    # Determine which dimensions to run based on mode
    mode = row["governance_mode"]
    project_type = row["project_type"]
    
    if dimensions is None:
        dimensions = get_dimensions_for_mode(mode, project_type)
    
    results = []
    for dim in dimensions:
        result = await run_dimension_discovery(project_id, dim)
        results.append(result)
    
    return results

def get_dimensions_for_mode(mode: str, project_type: str) -> List[DiscoveryDimension]:
    """Get discovery dimensions based on mode"""
    if mode == "fast-track" or mode == "lightweight":
        return [DiscoveryDimension.TECHNICAL, DiscoveryDimension.SECURITY, DiscoveryDimension.BUSINESS]
    
    return [
        DiscoveryDimension.TECHNICAL,
        DiscoveryDimension.PROCESS,
        DiscoveryDimension.DATA,
        DiscoveryDimension.SECURITY,
        DiscoveryDimension.BUSINESS,
        DiscoveryDimension.RISK,
        DiscoveryDimension.ORGANIZATIONAL
    ]

async def run_dimension_discovery(project_id: str, dimension: DiscoveryDimension) -> DiscoveryResult:
    """Run discovery for a specific dimension"""
    # In production, this would run actual discovery logic
    # For now, return placeholder results
    
    findings = {
        "dimension": dimension.value,
        "status": "completed",
        "summary": f"Discovery completed for {dimension.value} dimension"
    }
    
    return DiscoveryResult(
        dimension=dimension,
        status="completed",
        findings=findings,
        risks=[f"Potential risk in {dimension.value}"],
        recommendations=[f"Recommendation for {dimension.value}"],
        score=0.75
    )

# ============== Dependency Hub ==============

@app.get("/v1/projects/{project_id}/dependencies", response_model=List[DependencyItem])
async def get_dependencies(
    project_id: str = Path(..., description="Project ID"),
    user: dict = Depends(verify_token)
):
    """Get all dependencies for a project"""
    async with db_pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT * FROM project_dependencies
            WHERE project_id = $1 AND status = 'active'
        """, project_id)
    
    return [DependencyItem(
        dependencyId=row["dependency_id"],
        type=row["dependency_type"],
        name=row["name"],
        version=row["version"],
        status=row["status"],
        criticality=row["criticality"],
        owner=row["owner"],
        apiContract=json.loads(row["api_contract"]) if row["api_contract"] else None
    ) for row in rows]

@app.post("/v1/projects/{project_id}/dependencies")
async def add_dependency(
    project_id: str,
    dependency: DependencyItem,
    user: dict = Depends(verify_token)
):
    """Add a dependency to a project"""
    dependency_id = f"DEP-{uuid.uuid4().hex[:12].upper()}"
    
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO project_dependencies (
                project_id, dependency_id, dependency_type, name, version,
                status, criticality, owner, api_contract
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
        """,
            project_id, dependency_id, dependency.type, dependency.name,
            dependency.version, dependency.status, dependency.criticality,
            dependency.owner, json.dumps(dependency.apiContract) if dependency.apiContract else None
        )
    
    return {"dependency_id": dependency_id, "status": "created"}

@app.get("/v1/dependencies/graph")
async def get_dependency_graph(
    user: dict = Depends(verify_token)
):
    """Get cross-project dependency graph"""
    async with db_pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT 
                p.project_id,
                p.project_name,
                d.dependency_id,
                d.name as dependency_name,
                d.dependency_type,
                d.criticality
            FROM enterprise_projects p
            LEFT JOIN project_dependencies d ON p.project_id = d.project_id
            WHERE d.status = 'active'
            ORDER BY p.project_id
        """)
    
    # Build graph structure
    graph = {}
    for row in rows:
        project_id = row["project_id"]
        if project_id not in graph:
            graph[project_id] = {
                "project_id": project_id,
                "project_name": row["project_name"],
                "dependencies": []
            }
        if row["dependency_id"]:
            graph[project_id]["dependencies"].append({
                "dependency_id": row["dependency_id"],
                "name": row["dependency_name"],
                "type": row["dependency_type"],
                "criticality": row["criticality"]
            })
    
    return list(graph.values())

# ============== Human Review Integration ==============

@app.post("/v1/reviews", response_model=ReviewResponse)
async def create_review(
    request: ReviewRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(verify_token)
):
    """
    Create a new human review request.
    Integrates with existing human_review_api.py
    """
    review_id = f"REV-{uuid.uuid4().hex[:12].upper()}"
    deadline = datetime.utcnow() + timedelta(minutes=request.deadline_minutes)
    
    # Create in database
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO human_review_queue (
                review_id, decision_id, review_type, title, description,
                priority, deadline_at, assigned_to, agent_recommendation,
                confidence_scores, risk_assessment, context_url, attachments,
                notification_channels, status
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, 'PENDING')
        """, 
            review_id, request.decision_id, request.review_type, request.title,
            request.description, request.priority.value, deadline,
            request.assigned_to, 
            json.dumps(request.agent_recommendation) if request.agent_recommendation else None,
            json.dumps(request.confidence_scores.dict()) if request.confidence_scores else None,
            json.dumps(request.risk_assessment.dict()) if request.risk_assessment else None,
            request.context_url,
            json.dumps(request.attachments) if request.attachments else None,
            json.dumps(request.notification_channels)
        )
    
    # Calculate queue position
    queue_position = None
    if not request.assigned_to:
        async with db_pool.acquire() as conn:
            count = await conn.fetchval("""
                SELECT COUNT(*) FROM human_review_queue 
                WHERE status = 'PENDING' 
                AND priority <= $1 
                AND created_at <= $2
            """, request.priority.value, datetime.utcnow())
            queue_position = count
    
    return ReviewResponse(
        review_id=review_id,
        decision_id=request.decision_id,
        status=ReviewStatus.PENDING,
        priority=request.priority.value,
        created_at=datetime.utcnow(),
        deadline_at=deadline,
        assigned_to=request.assigned_to,
        queue_position=queue_position
    )

@app.get("/v1/reviews", response_model=List[ReviewDetail])
async def list_reviews(
    status: Optional[ReviewStatus] = None,
    priority: Optional[Priority] = None,
    review_type: Optional[str] = None,
    limit: int = Query(50, ge=1, le=100),
    user: dict = Depends(verify_token)
):
    """List human reviews with filtering"""
    conditions = []
    params = []
    param_idx = 1
    
    if status:
        conditions.append(f"status = ${param_idx}")
        params.append(status.value)
        param_idx += 1
    
    if priority:
        conditions.append(f"priority = ${param_idx}")
        params.append(priority.value)
        param_idx += 1
    
    if review_type:
        conditions.append(f"review_type = ${param_idx}")
        params.append(review_type)
        param_idx += 1
    
    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    
    query = f"""
        SELECT * FROM human_review_queue 
        {where_clause}
        ORDER BY priority ASC, created_at ASC
        LIMIT ${param_idx} OFFSET ${param_idx + 1}
    """
    params.extend([limit, 0])
    
    async with db_pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
    
    return [ReviewDetail(
        review_id=row["review_id"],
        decision_id=row["decision_id"],
        status=ReviewStatus(row["status"]),
        priority=row["priority"],
        title=row["title"],
        description=row["description"],
        review_type=row["review_type"],
        agent_recommendation=json.loads(row["agent_recommendation"]) if row["agent_recommendation"] else None,
        confidence_scores=ConfidenceBreakdown(**json.loads(row["confidence_scores"])) if row["confidence_scores"] else None,
        risk_assessment=RiskAssessment(**json.loads(row["risk_assessment"])) if row["risk_assessment"] else None,
        context_url=row["context_url"],
        attachments=json.loads(row["attachments"]) if row["attachments"] else None,
        created_at=row["created_at"],
        deadline_at=row["deadline_at"],
        assigned_to=row["assigned_to"],
        claimed_by=row["claimed_by"],
        claimed_at=row["claimed_at"],
        reviewer_decision=ReviewDecision(row["reviewer_decision"]) if row["reviewer_decision"] else None,
        reviewer_notes=row["reviewer_notes"],
        reviewed_at=row["reviewed_at"]
    ) for row in rows]

@app.get("/v1/reviews/{review_id}", response_model=ReviewDetail)
async def get_review(review_id: str, user: dict = Depends(verify_token)):
    """Get detailed information about a specific review"""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT * FROM human_review_queue WHERE review_id = $1
        """, review_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Review not found")
    
    return ReviewDetail(
        review_id=row["review_id"],
        decision_id=row["decision_id"],
        status=ReviewStatus(row["status"]),
        priority=row["priority"],
        title=row["title"],
        description=row["description"],
        review_type=row["review_type"],
        agent_recommendation=json.loads(row["agent_recommendation"]) if row["agent_recommendation"] else None,
        confidence_scores=ConfidenceBreakdown(**json.loads(row["confidence_scores"])) if row["confidence_scores"] else None,
        risk_assessment=RiskAssessment(**json.loads(row["risk_assessment"])) if row["risk_assessment"] else None,
        context_url=row["context_url"],
        attachments=json.loads(row["attachments"]) if row["attachments"] else None,
        created_at=row["created_at"],
        deadline_at=row["deadline_at"],
        assigned_to=row["assigned_to"],
        claimed_by=row["claimed_by"],
        claimed_at=row["claimed_at"],
        reviewer_decision=ReviewDecision(row["reviewer_decision"]) if row["reviewer_decision"] else None,
        reviewer_notes=row["reviewer_notes"],
        reviewed_at=row["reviewed_at"]
    )

@app.post("/v1/reviews/{review_id}/claim")
async def claim_review(review_id: str, user: dict = Depends(verify_token)):
    """Claim a review for processing"""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT status, claimed_by FROM human_review_queue WHERE review_id = $1
        """, review_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Review not found")
        
        if row["status"] != "PENDING":
            raise HTTPException(status_code=400, detail=f"Review is already {row['status']}")
        
        if row["claimed_by"]:
            raise HTTPException(status_code=409, detail=f"Already claimed by {row['claimed_by']}")
        
        await conn.execute("""
            UPDATE human_review_queue 
            SET status = 'CLAIMED', claimed_by = $1, claimed_at = NOW()
            WHERE review_id = $2
        """, user["user_id"], review_id)
    
    return {"status": "success", "message": "Review claimed", "claimed_by": user["user_id"]}

@app.post("/v1/reviews/{review_id}/decision")
async def submit_decision(
    review_id: str,
    action: ReviewAction,
    user: dict = Depends(verify_token)
):
    """Submit final decision for a review"""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT * FROM human_review_queue WHERE review_id = $1
        """, review_id)
        
        if not row:
            raise HTTPException(status_code=404, detail="Review not found")
        
        if row["status"] not in ["PENDING", "CLAIMED"]:
            raise HTTPException(status_code=400, detail=f"Cannot decide on review with status {row['status']}")
        
        status_map = {
            "APPROVE": "APPROVED",
            "REJECT": "REJECTED",
            "REQUEST_CHANGES": "CLAIMED",
            "ESCALATE": "ESCALATED"
        }
        
        new_status = status_map.get(action.decision.value, "CLAIMED")
        
        await conn.execute("""
            UPDATE human_review_queue 
            SET status = $1,
                reviewer_decision = $2,
                reviewer_notes = $3,
                reviewed_at = NOW()
            WHERE review_id = $4
        """, new_status, action.decision.value, action.notes, review_id)
    
    return {
        "status": "success",
        "review_id": review_id,
        "decision": action.decision.value
    }

# ============== Dashboard & Analytics ==============

@app.get("/v1/dashboard/stats")
async def get_dashboard_stats(user: dict = Depends(verify_token)):
    """Get governance dashboard statistics"""
    async with db_pool.acquire() as conn:
        # Project stats
        project_stats = await conn.fetchrow("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN status = 'INITIATED' THEN 1 END) as initiated,
                COUNT(CASE WHEN status = 'IN_PROGRESS' THEN 1 END) as in_progress,
                COUNT(CASE WHEN status = 'COMPLETED' THEN 1 END) as completed
            FROM enterprise_projects
            WHERE created_at > NOW() - INTERVAL '30 days'
        """)
        
        # Review stats
        review_stats = await conn.fetchrow("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN status = 'PENDING' THEN 1 END) as pending,
                COUNT(CASE WHEN status = 'APPROVED' THEN 1 END) as approved,
                COUNT(CASE WHEN status = 'REJECTED' THEN 1 END) as rejected,
                COUNT(CASE WHEN status = 'TIMEOUT' THEN 1 END) as timeouts
            FROM human_review_queue
            WHERE created_at > NOW() - INTERVAL '24 hours'
        """)
        
        # Mode distribution
        mode_dist = await conn.fetch("""
            SELECT governance_mode, COUNT(*) as count
            FROM enterprise_projects
            GROUP BY governance_mode
        """)
    
    return {
        "projects": {
            "total": project_stats["total"],
            "initiated": project_stats["initiated"],
            "in_progress": project_stats["in_progress"],
            "completed": project_stats["completed"]
        },
        "reviews": {
            "total": review_stats["total"],
            "pending": review_stats["pending"],
            "approved": review_stats["approved"],
            "rejected": review_stats["rejected"],
            "timeouts": review_stats["timeouts"]
        },
        "mode_distribution": [dict(row) for row in mode_dist],
        "timestamp": datetime.utcnow()
    }

# ============== Startup & Shutdown ==============

def _get_db_connection_string() -> str:
    """
    Get database connection string from environment.
    NEVER hardcode database credentials.
    """
    import os
    conn_str = os.environ.get("DATABASE_URL")
    if conn_str:
        return conn_str
    
    host = os.environ.get("DB_HOST", "localhost")
    port = os.environ.get("DB_PORT", "5432")
    user = os.environ.get("DB_USER", "admin")
    password = os.environ.get("DB_PASSWORD")
    dbname = os.environ.get("DB_NAME", "governance")
    
    if not password:
        raise RuntimeError(
            "Database password must be set via DB_PASSWORD or DATABASE_URL environment variable"
        )
    
    return f"postgresql://{user}:{password}@{host}:{port}/{dbname}"


@app.on_event("startup")
async def startup():
    global db_pool
    db_pool = await asyncpg.create_pool(
        _get_db_connection_string(),
        min_size=5,
        max_size=20
    )

@app.on_event("shutdown")
async def shutdown():
    await db_pool.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)
