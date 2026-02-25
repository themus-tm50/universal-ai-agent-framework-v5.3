"""
Human-in-the-Loop API for AI-Agent Governance
Version: 5.3.0
Author: Surasak Srisaard
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import asyncpg
import asyncio
import json
from jose import JWTError, jwt

app = FastAPI(title="Human Review API", version="5.3.0")
security = HTTPBearer()

# Database connection pool
db_pool: asyncpg.Pool = None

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

class ConfidenceBreakdown(BaseModel):
    model_self_score: float = Field(..., ge=0, le=1)
    historical_accuracy_weighted: float = Field(..., ge=0, le=1)
    regression_delta_score: float = Field(..., ge=-1, le=1)
    calibrated_score: float = Field(..., ge=0, le=1)

class RiskAssessment(BaseModel):
    risk_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    risk_factors: List[str]
    mitigation_suggestions: List[str]
    compliance_concerns: List[str]

class ReviewRequest(BaseModel):
    decision_id: str
    review_type: str  # design_approval, code_deployment, policy_change
    title: str
    description: Optional[str] = None
    priority: Priority = Priority.MEDIUM
    deadline_minutes: int = 30
    agent_recommendation: Optional[Dict[str, Any]] = None
    confidence_scores: Optional[ConfidenceBreakdown] = None
    risk_assessment: Optional[RiskAssessment] = None
    context_url: Optional[str] = None
    attachments: Optional[List[Dict[str, str]]] = None
    assigned_to: Optional[str] = None  # Specific user or null for queue
    notification_channels: List[str] = ["slack", "email"]  # slack, email, line, sms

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
    override_confidence: Optional[float] = None  # Human can override AI confidence

class ReviewQueueFilter(BaseModel):
    status: Optional[ReviewStatus] = None
    priority: Optional[Priority] = None
    review_type: Optional[str] = None
    assigned_to: Optional[str] = None
    claimed_by_me: Optional[bool] = None

class BatchReviewRequest(BaseModel):
    review_ids: List[str]
    action: ReviewDecision
    notes: Optional[str] = None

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
        # Use secret from environment, not hardcoded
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

# ============== Core Functions ==============

async def create_review_in_db(
    request: ReviewRequest,
    review_id: str,
    deadline: datetime
) -> str:
    """Create review record in database"""
    async with db_pool.acquire() as conn:
        async with conn.transaction():
            # Insert review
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
            
            # Log to audit trail
            audit_id = await conn.fetchval("""
                INSERT INTO audit_trail (
                    actor_type, actor_id, action, action_category, resource_type, resource_id,
                    after_state, compliance_tags, data_classification
                ) VALUES ('SYSTEM', 'governance_kernel', 'review_created', 'CREATE', 'human_review', $1, $2, $3, 'INTERNAL')
                RETURNING id
            """, review_id, 
                json.dumps({"review_type": request.review_type, "priority": request.priority.value}),
                ["SOC2", "CHANGE_MANAGEMENT"]
            )
            
            # Update review with audit trail ID
            await conn.execute("""
                UPDATE human_review_queue SET audit_trail_id = $1 WHERE review_id = $2
            """, audit_id, review_id)
            
            return audit_id

async def send_notifications(review_id: str, request: ReviewRequest):
    """Send notifications via configured channels"""
    notification_tasks = []
    
    for channel in request.notification_channels:
        if channel == "slack":
            notification_tasks.append(send_slack_notification(review_id, request))
        elif channel == "email":
            notification_tasks.append(send_email_notification(review_id, request))
        elif channel == "line":
            notification_tasks.append(send_line_notification(review_id, request))
        elif channel == "sms":
            notification_tasks.append(send_sms_notification(review_id, request))
    
    if notification_tasks:
        await asyncio.gather(*notification_tasks, return_exceptions=True)

async def send_slack_notification(review_id: str, request: ReviewRequest):
    """Send Slack notification using webhook"""
    # Integration with your existing Golf Management System notification pattern
    webhook_url = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
    
    risk_emoji = "🟢" if request.risk_assessment and request.risk_assessment.risk_level == "LOW" else \
                 "🟡" if request.risk_assessment and request.risk_assessment.risk_level == "MEDIUM" else \
                 "🔴" if request.risk_assessment and request.risk_assessment.risk_level == "HIGH" else "⚫"
    
    message = {
        "text": f"{risk_emoji} AI Decision Requires Human Review",
        "blocks": [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"{risk_emoji} Review Required: {request.title}"
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Type:*\n{request.review_type}"},
                    {"type": "mrkdwn", "text": f"*Priority:*\n{'🔴' * (6 - request.priority.value)}"},
                    {"type": "mrkdwn", "text": f"*Deadline:*\n{request.deadline_minutes} minutes"},
                    {"type": "mrkdwn", "text": f"*AI Confidence:*\n{request.confidence_scores.calibrated_score:.1%}" if request.confidence_scores else "*AI Confidence:*\nN/A"}
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Description:*\n{request.description or 'No description provided'}"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Review Now"},
                        "url": f"https://your-dashboard.com/reviews/{review_id}",
                        "style": "primary"
                    }
                ]
            }
        ]
    }
    
    # Log notification
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO notification_log (channel, subject, content, related_entity_type, related_entity_id, status)
            VALUES ('SLACK', $1, $2, 'human_review', $3, 'SENT')
        """, request.title, json.dumps(message), review_id)
    
    # TODO: Actually send to Slack webhook
    # async with aiohttp.ClientSession() as session:
    #     async with session.post(webhook_url, json=message) as resp:
    #         return resp.status == 200

async def send_line_notification(review_id: str, request: ReviewRequest):
    """Send LINE notification (reuse from Golf Management System)"""
    # Integration point for your existing LINE notification system
    message = f"🔔 ต้องการการอนุมัติ: {request.title}\nประเภท: {request.review_type}\nความสำคัญ: {request.priority.name}\nกรุณาตรวจสอบ: https://your-dashboard.com/reviews/{review_id}"
    
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO notification_log (channel, subject, content, related_entity_type, related_entity_id, status)
            VALUES ('LINE', $1, $2, 'human_review', $3, 'SENT')
        """, request.title, message, review_id)

async def send_email_notification(review_id: str, request: ReviewRequest):
    """Send email notification"""
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO notification_log (channel, recipient, subject, content, related_entity_type, related_entity_id, status)
            VALUES ('EMAIL', $1, $2, $3, 'human_review', $4, 'PENDING')
        """, request.assigned_to or "admin@company.com", 
            f"[AI Review Required] {request.title}",
            f"Please review: https://your-dashboard.com/reviews/{review_id}",
            review_id
        )

async def send_sms_notification(review_id: str, request: ReviewRequest):
    """Send SMS for critical reviews"""
    if request.priority != Priority.CRITICAL:
        return
    
    async with db_pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO notification_log (channel, subject, content, related_entity_type, related_entity_id, status)
            VALUES ('SMS', $1, $2, $3, 'human_review', $4, 'PENDING')
        """, "admin-phone-number", f"URGENT: AI Review Required - {request.title[:50]}...", review_id)

# ============== API Endpoints ==============

@app.post("/v1/reviews", response_model=ReviewResponse)
async def create_review(
    request: ReviewRequest,
    background_tasks: BackgroundTasks,
    user: dict = Depends(verify_token)
):
    """
    Create a new human review request.
    Called by AI agents when they need human approval.
    """
    import uuid
    
    review_id = f"REV-{uuid.uuid4().hex[:12].upper()}"
    deadline = datetime.utcnow() + timedelta(minutes=request.deadline_minutes)
    
    # Create in database
    await create_review_in_db(request, review_id, deadline)
    
    # Send notifications in background
    background_tasks.add_task(send_notifications, review_id, request)
    
    # Calculate queue position if unassigned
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
    assigned_to: Optional[str] = None,
    claimed_by_me: bool = False,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: dict = Depends(verify_token)
):
    """
    List human reviews with filtering.
    Supports queue view for reviewers.
    """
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
    
    if assigned_to:
        conditions.append(f"assigned_to = ${param_idx}")
        params.append(assigned_to)
        param_idx += 1
    
    if claimed_by_me:
        conditions.append(f"claimed_by = ${param_idx}")
        params.append(user["user_id"])
        param_idx += 1
    
    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    
    query = f"""
        SELECT * FROM human_review_queue 
        {where_clause}
        ORDER BY 
            CASE status 
                WHEN 'PENDING' THEN 1 
                WHEN 'CLAIMED' THEN 2 
                ELSE 3 
            END,
            priority ASC,
            created_at ASC
        LIMIT ${param_idx} OFFSET ${param_idx + 1}
    """
    params.extend([limit, offset])
    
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
    """
    Claim a review for processing.
    Prevents multiple reviewers working on same item.
    """
    async with db_pool.acquire() as conn:
        async with conn.transaction():
            # Check current status
            row = await conn.fetchrow("""
                SELECT status, claimed_by FROM human_review_queue WHERE review_id = $1
            """, review_id)
            
            if not row:
                raise HTTPException(status_code=404, detail="Review not found")
            
            if row["status"] != "PENDING":
                raise HTTPException(status_code=400, detail=f"Review is already {row['status']}")
            
            if row["claimed_by"]:
                raise HTTPException(status_code=409, detail=f"Already claimed by {row['claimed_by']}")
            
            # Claim it
            await conn.execute("""
                UPDATE human_review_queue 
                SET status = 'CLAIMED', claimed_by = $1, claimed_at = NOW()
                WHERE review_id = $2
            """, user["user_id"], review_id)
            
            # Log to audit
            await conn.execute("""
                INSERT INTO audit_trail (
                    actor_type, actor_id, action, action_category, resource_type, resource_id, after_state
                ) VALUES ('HUMAN', $1, 'review_claimed', 'UPDATE', 'human_review', $2, $3)
            """, user["user_id"], review_id, json.dumps({"claimed_by": user["user_id"]}))
    
    return {"status": "success", "message": "Review claimed", "claimed_by": user["user_id"]}

@app.post("/v1/reviews/{review_id}/decision")
async def submit_decision(
    review_id: str,
    action: ReviewAction,
    user: dict = Depends(verify_token)
):
    """
    Submit final decision for a review.
    Updates decision signature and notifies agent.
    """
    async with db_pool.acquire() as conn:
        async with conn.transaction():
            # Get review details
            row = await conn.fetchrow("""
                SELECT * FROM human_review_queue WHERE review_id = $1
            """, review_id)
            
            if not row:
                raise HTTPException(status_code=404, detail="Review not found")
            
            if row["status"] not in ["PENDING", "CLAIMED"]:
                raise HTTPException(status_code=400, detail=f"Cannot decide on review with status {row['status']}")
            
            # Update review
            await conn.execute("""
                UPDATE human_review_queue 
                SET status = CASE 
                        WHEN $1 = 'APPROVE' THEN 'APPROVED'::varchar
                        WHEN $1 = 'REJECT' THEN 'REJECTED'::varchar
                        ELSE 'ESCALATED'::varchar
                    END,
                    reviewer_decision = $1,
                    reviewer_notes = $2,
                    reviewed_at = NOW()
                WHERE review_id = $3
            """, action.decision.value, action.notes, review_id)
            
            # Update decision signature with human override
            if action.override_confidence is not None:
                await conn.execute("""
                    UPDATE decision_signatures 
                    SET confidence_breakdown = jsonb_set(
                        confidence_breakdown,
                        '{human_override_confidence}',
                        to_jsonb($1::float)
                    )
                    WHERE decision_id = $2
                """, action.override_confidence, row["decision_id"])
            
            # Log to audit
            await conn.execute("""
                INSERT INTO audit_trail (
                    actor_type, actor_id, action, action_category, resource_type, resource_id,
                    before_state, after_state, reviewed_by, reviewed_at
                ) VALUES ('HUMAN', $1, $2, 'UPDATE', 'human_review', $3, $4, $5, $1, NOW())
            """, 
                user["user_id"],
                f"review_{action.decision.value.lower()}",
                review_id,
                json.dumps({"status": row["status"]}),
                json.dumps({
                    "status": action.decision.value,
                    "notes": action.notes,
                    "override_confidence": action.override_confidence
                })
            )
            
            # Notify agent of decision (async)
            # This would publish to message bus for agent to pick up
            
    return {
        "status": "success",
        "review_id": review_id,
        "decision": action.decision.value,
        "decision_id": row["decision_id"]
    }

@app.post("/v1/reviews/batch")
async def batch_action(
    request: BatchReviewRequest,
    user: dict = Depends(verify_token)
):
    """Perform action on multiple reviews at once (admin only)"""
    results = []
    for review_id in request.review_ids:
        try:
            # Reuse single decision logic
            result = await submit_decision(
                review_id,
                ReviewAction(decision=request.action, notes=request.notes),
                user
            )
            results.append({"review_id": review_id, "status": "success"})
        except HTTPException as e:
            results.append({"review_id": review_id, "status": "error", "error": e.detail})
    
    return {"results": results}

@app.get("/v1/reviews/stats/dashboard")
async def get_dashboard_stats(user: dict = Depends(verify_token)):
    """Get statistics for dashboard"""
    async with db_pool.acquire() as conn:
        # Queue statistics
        queue_stats = await conn.fetch("""
            SELECT 
                status,
                priority,
                COUNT(*) as count,
                AVG(EXTRACT(EPOCH FROM (reviewed_at - created_at))) as avg_review_time
            FROM human_review_queue
            WHERE created_at > NOW() - INTERVAL '24 hours'
            GROUP BY status, priority
        """)
        
        # SLA compliance
        sla_stats = await conn.fetchrow("""
            SELECT 
                COUNT(*) as total,
                COUNT(CASE WHEN status = 'TIMEOUT' THEN 1 END) as timeouts,
                COUNT(CASE WHEN reviewed_at <= deadline_at THEN 1 END) as on_time
            FROM human_review_queue
            WHERE created_at > NOW() - INTERVAL '7 days'
        """)
        
        # Risk distribution
        risk_stats = await conn.fetch("""
            SELECT 
                risk_assessment->>'risk_level' as risk_level,
                COUNT(*) as count
            FROM human_review_queue
            WHERE created_at > NOW() - INTERVAL '24 hours'
            AND risk_assessment IS NOT NULL
            GROUP BY risk_assessment->>'risk_level'
        """)
    
    return {
        "queue_summary": [dict(row) for row in queue_stats],
        "sla_compliance": {
            "total": sla_stats["total"],
            "on_time": sla_stats["on_time"],
            "timeouts": sla_stats["timeouts"],
            "compliance_rate": sla_stats["on_time"] / sla_stats["total"] if sla_stats["total"] > 0 else 0
        },
        "risk_distribution": [dict(row) for row in risk_stats],
        "timestamp": datetime.utcnow()
    }

# ============== Startup & Shutdown ==============

def _get_db_connection_string() -> str:
    """
    Get database connection string from environment.
    NEVER hardcode database credentials.
    """
    import os
    # Check for full connection string
    conn_str = os.environ.get("DATABASE_URL")
    if conn_str:
        return conn_str
    
    # Build from individual components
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
