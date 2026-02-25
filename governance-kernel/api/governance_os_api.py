"""
Governance OS API v9.0
Self-Enforcing Governance Operating System
Provides endpoints for governance entity management, state machine operations, and telemetry
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timedelta
from enum import Enum
import json
import asyncio
from functools import lru_cache
import uuid

# ============================================
# ENUMS
# ============================================

class EntityType(str, Enum):
    CONTROL = "Control"
    RISK = "Risk"
    MODEL = "Model"
    KPI = "KPI"

class ControlType(str, Enum):
    PREVENTIVE = "Preventive"
    DETECTIVE = "Detective"
    CORRECTIVE = "Corrective"
    COMPENSATING = "Compensating"
    DETERRENT = "Deterrent"

class ControlCategory(str, Enum):
    SECURITY = "Security"
    COMPLIANCE = "Compliance"
    OPERATIONAL = "Operational"
    FINANCIAL = "Financial"
    TECHNICAL = "Technical"
    GOVERNANCE = "Governance"

class EntityStatus(str, Enum):
    # Common statuses
    DRAFT = "Draft"
    APPROVED = "Approved"
    ACTIVE = "Active"
    ARCHIVED = "Archived"
    
    # Control specific
    VIOLATED = "Violated"
    REMEDIATED = "Remediated"
    
    # Risk specific
    MITIGATED = "Mitigated"
    ACCEPTED = "Accepted"
    TRANSFERRED = "Transferred"
    CLOSED = "Closed"
    
    # Model specific
    IN_REVIEW = "In Review"
    REJECTED = "Deployed"
    RETIRED = "Retired"
    UNDER_REVIEW = "Under Review"
    
    # KPI specific
    NOT_MET = "Not Met"
    MET = "Met"
    EXCEEDED = "Exceeded"

class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class RiskCategory(str, Enum):
    STRATEGIC = "Strategic"
    OPERATIONAL = "Operational"
    SECURITY = "Security"
    COMPLIANCE = "Compliance"
    FINANCIAL = "Financial"
    TECHNICAL = "Technical"
    REPUTATIONAL = "Reputational"
    AI_ML = "AI/ML"

# ============================================
# PYDANTIC MODELS
# ============================================

class OwnerInfo(BaseModel):
    user_id: str
    name: str
    email: str
    role: Optional[str] = None
    team: Optional[str] = None


class ControlBase(BaseModel):
    control_id: str = Field(..., pattern=r"^CTRL-[A-Z]{3,4}-[0-9]{4}$")
    control_name: str = Field(..., min_length=5, max_length=200)
    control_type: ControlType
    control_category: ControlCategory
    description: str = Field(..., min_length=10)
    owner: OwnerInfo
    status: EntityStatus = EntityStatus.DRAFT
    effectiveness_rating: Optional[int] = Field(None, ge=1, le=5)
    evidence_location: Optional[str] = None
    automation_level: Optional[str] = None
    test_frequency: Optional[str] = None
    related_risks: List[str] = []
    related_policies: List[str] = []


class ControlCreate(ControlBase):
    created_by: str


class ControlUpdate(BaseModel):
    control_name: Optional[str] = None
    description: Optional[str] = None
    owner: Optional[OwnerInfo] = None
    status: Optional[EntityStatus] = None
    effectiveness_rating: Optional[int] = Field(None, ge=1, le=5)
    evidence_location: Optional[str] = None
    automation_level: Optional[str] = None
    test_frequency: Optional[str] = None
    related_risks: Optional[List[str]] = None
    related_policies: Optional[List[str]] = None


class ControlResponse(ControlBase):
    id: int
    previous_status: Optional[str] = None
    status_changed_at: Optional[datetime] = None
    status_changed_by: Optional[str] = None
    last_tested: Optional[datetime] = None
    next_test_due: Optional[datetime] = None
    compliance_mappings: List[Dict[str, Any]] = []
    created_at: datetime
    updated_at: datetime
    created_by: str
    updated_by: Optional[str] = None
    version: str = "1.0.0"
    state_history: List[Dict[str, Any]] = []
    pending_transitions: List[Dict[str, Any]] = []

    class Config:
        from_attributes = True


class RiskBase(BaseModel):
    risk_id: str = Field(..., pattern=r"^RISK-[A-Z]{3,4}-[0-9]{4}$")
    risk_name: str = Field(..., min_length=5, max_length=200)
    risk_category: RiskCategory
    description: str = Field(..., min_length=10)
    risk_owner: OwnerInfo
    probability: int = Field(..., ge=1, le=5)
    impact: int = Field(..., ge=1, le=5)
    status: EntityStatus = EntityStatus.DRAFT
    mitigation_strategy: Optional[str] = None
    mitigation_actions: List[Dict[str, Any]] = []
    residual_risk_score: Optional[int] = Field(None, ge=1, le=25)
    related_controls: List[str] = []
    related_assets: List[str] = []
    review_frequency: Optional[str] = None


class RiskCreate(RiskBase):
    created_by: str


class RiskResponse(RiskBase):
    id: int
    risk_score: int
    risk_level: RiskLevel
    residual_risk_level: Optional[RiskLevel] = None
    last_reviewed: Optional[datetime] = None
    next_review_due: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    created_by: str
    updated_by: Optional[str] = None
    version: str = "1.0.0"
    state_history: List[Dict[str, Any]] = []

    class Config:
        from_attributes = True


class ModelBase(BaseModel):
    model_id: str = Field(..., pattern=r"^MODEL-[A-Z]{3,4}-[0-9]{4}$")
    model_name: str = Field(..., min_length=3, max_length=200)
    model_version: str
    model_type: str
    description: str = Field(..., min_length=10)
    owner: OwnerInfo
    risk_tier: RiskLevel
    approval_status: EntityStatus = EntityStatus.DRAFT


class ModelCreate(ModelBase):
    created_by: str


class ModelResponse(ModelBase):
    id: int
    approval_workflow: Dict[str, Any] = {}
    bias_testing: Dict[str, Any] = {}
    performance_metrics: Dict[str, Any] = {}
    monitoring_config: Dict[str, Any] = {}
    related_controls: List[str] = []
    related_risks: List[str] = {}
    deployment_info: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    created_by: str
    state_history: List[Dict[str, Any]] = []

    class Config:
        from_attributes = True


class KPIBase(BaseModel):
    kpi_id: str = Field(..., pattern=r"^KPI-[A-Z]{3,4}-[0-9]{4}$")
    kpi_name: str = Field(..., min_length=5, max_length=200)
    kpi_category: str
    description: str = Field(..., min_length=10)
    metric_definition: Dict[str, Any]
    target_value: float
    threshold_config: Dict[str, Any]
    status: EntityStatus = EntityStatus.DRAFT
    data_source: Dict[str, Any]
    owner: OwnerInfo
    escalation_config: Dict[str, Any] = {}
    related_controls: List[str] = []
    related_risks: List[str] = []


class KPICreate(KPIBase):
    created_by: str


class KPIResponse(KPIBase):
    id: int
    current_value: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    created_by: str
    updated_by: Optional[str] = None
    version: str = "1.0.0"
    state_history: List[Dict[str, Any]] = []

    class Config:
        from_attributes = True


# ============================================
# STATE MACHINE MODELS
# ============================================

class StateTransitionRequest(BaseModel):
    entity_type: EntityType
    entity_id: str
    to_state: EntityStatus
    trigger: str
    reason: Optional[str] = None
    approved_by: List[Dict[str, str]] = []


class StateTransitionResponse(BaseModel):
    transition_id: str
    entity_type: str
    entity_id: str
    from_state: str
    to_state: str
    trigger: str
    success: bool
    message: str
    executed_at: datetime
    executed_by: Optional[str] = None
    auto_executed: bool = False


class StateHistoryResponse(BaseModel):
    entity_type: str
    entity_id: str
    transitions: List[Dict[str, Any]]


# ============================================
# TELEMETRY MODELS
# ============================================

class DashboardWidget(BaseModel):
    widget_id: str
    widget_name: str
    widget_type: str
    position: Dict[str, int]
    data_source: Dict[str, Any]
    visualization_config: Dict[str, Any] = {}
    thresholds: Dict[str, float] = {}


class DashboardCreate(BaseModel):
    dashboard_id: str = Field(..., pattern=r"^DASH-[A-Z]{3,4}-[0-9]{4}$")
    dashboard_name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    dashboard_type: str
    widgets: List[DashboardWidget] = []
    layout_config: Dict[str, Any] = {"columns": 12, "row_height": 80}


class DashboardResponse(DashboardCreate):
    id: int
    filter_config: Dict[str, Any] = {}
    refresh_config: Dict[str, Any] = {}
    alert_config: Dict[str, Any] = {}
    permissions: Dict[str, Any] = {}
    created_by: str
    created_at: datetime
    updated_at: datetime
    version: str = "1.0.0"
    is_default: bool = False
    is_template: bool = False
    tags: List[str] = []

    class Config:
        from_attributes = True


class TelemetrySummary(BaseModel):
    total_controls: int
    active_controls: int
    violated_controls: int
    total_risks: int
    active_risks: int
    critical_risks: int
    total_models: int
    deployed_models: int
    total_kpis: int
    active_kpis: int
    met_kpis: int
    compliance_score: float
    risk_heatmap_data: Dict[str, Any] = {}


class ComplianceScoreResponse(BaseModel):
    framework: str
    score: float
    total_controls: int
    compliant_controls: int
    non_compliant_controls: int
    by_category: Dict[str, Dict[str, int]] = {}


# ============================================
# VIOLATION MODELS
# ============================================

class ViolationBase(BaseModel):
    entity_type: EntityType
    entity_id: str
    violation_type: str
    severity: RiskLevel
    description: str
    detected_by: Optional[str] = "system"
    detection_method: Optional[str] = None
    business_impact: Optional[str] = None


class ViolationCreate(ViolationBase):
    pass


class ViolationResponse(ViolationBase):
    id: int
    violation_id: str
    status: str = "Open"
    detected_at: datetime
    affected_systems: List[str] = []
    affected_data: List[str] = []
    remediation_plan: Optional[str] = None
    remediation_owner: Optional[str] = None
    remediation_deadline: Optional[datetime] = None
    related_incidents: List[str] = []
    related_audits: List[str] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================
# API ROUTER
# ============================================

router = APIRouter(prefix="/api/v9/governance", tags=["Governance OS v9.0"])

# In-memory storage (replace with database in production)
controls_db: Dict[str, ControlResponse] = {}
risks_db: Dict[str, RiskResponse] = {}
models_db: Dict[str, ModelResponse] = {}
kpis_db: Dict[str, KPIResponse] = {}
dashboards_db: Dict[str, DashboardResponse] = {}
violations_db: Dict[str, ViolationResponse] = {}

# State machine definitions (loaded from JSON in production)
STATE_MACHINES = {
    "Control": {
        "initial_state": "Draft",
        "states": {
            "Draft": {"allowed_transitions": ["Approved", "Archived"]},
            "Approved": {"allowed_transitions": ["Active", "Draft"]},
            "Active": {"allowed_transitions": ["Violated", "Archived"]},
            "Violated": {"allowed_transitions": ["Remediated", "Active"]},
            "Remediated": {"allowed_transitions": ["Active"]},
            "Archived": {"allowed_transitions": ["Draft"]}
        }
    },
    "Risk": {
        "initial_state": "Draft",
        "states": {
            "Draft": {"allowed_transitions": ["Approved"]},
            "Approved": {"allowed_transitions": ["Active"]},
            "Active": {"allowed_transitions": ["Mitigated", "Accepted", "Transferred"]},
            "Mitigated": {"allowed_transitions": ["Closed", "Active"]},
            "Accepted": {"allowed_transitions": ["Active", "Closed"]},
            "Transferred": {"allowed_transitions": ["Closed"]},
            "Closed": {"allowed_transitions": ["Archived"]},
            "Archived": {"allowed_transitions": []}
        }
    },
    "Model": {
        "initial_state": "Draft",
        "states": {
            "Draft": {"allowed_transitions": ["In Review"]},
            "In Review": {"allowed_transitions": ["Approved", "Rejected"]},
            "Approved": {"allowed_transitions": ["Deployed"]},
            "Deployed": {"allowed_transitions": ["Under Review", "Retired"]},
            "Under Review": {"allowed_transitions": ["Deployed", "Retired"]},
            "Rejected": {"allowed_transitions": ["Draft", "Archived"]},
            "Retired": {"allowed_transitions": ["Archived"]},
            "Archived": {"allowed_transitions": []}
        }
    },
    "KPI": {
        "initial_state": "Draft",
        "states": {
            "Draft": {"allowed_transitions": ["Active"]},
            "Active": {"allowed_transitions": ["Under Review", "Archived"]},
            "Under Review": {"allowed_transitions": ["Active", "Not Met"]},
            "Not Met": {"allowed_transitions": ["Active", "Archived"]},
            "Met": {"allowed_transitions": ["Active"]},
            "Exceeded": {"allowed_transitions": ["Active"]},
            "Archived": {"allowed_transitions": []}
        }
    }
}


# ============================================
# HEALTH CHECK
# ============================================

@router.get("/health")
async def health_check():
    """Health check endpoint for Governance OS"""
    return {
        "status": "healthy",
        "version": "9.0.0",
        "service": "Governance OS",
        "timestamp": datetime.utcnow().isoformat()
    }


# ============================================
# CONTROL ENDPOINTS
# ============================================

@router.post("/controls", response_model=ControlResponse, status_code=201)
async def create_control(control: ControlCreate):
    """Create a new governance control"""
    if control.control_id in controls_db:
        raise HTTPException(status_code=400, detail="Control ID already exists")
    
    response = ControlResponse(
        id=len(controls_db) + 1,
        **control.dict(),
        compliance_mappings=[],
        state_history=[],
        pending_transitions=[]
    )
    controls_db[control.control_id] = response
    return response


@router.get("/controls", response_model=List[ControlResponse])
async def list_controls(
    status: Optional[EntityStatus] = None,
    category: Optional[ControlCategory] = None,
    owner_id: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """List all controls with optional filters"""
    results = list(controls_db.values())
    
    if status:
        results = [c for c in results if c.status == status]
    if category:
        results = [c for c in results if c.control_category == category]
    if owner_id:
        results = [c for c in results if c.owner.user_id == owner_id]
    
    return results[offset:offset + limit]


@router.get("/controls/{control_id}", response_model=ControlResponse)
async def get_control(control_id: str):
    """Get a specific control by ID"""
    if control_id not in controls_db:
        raise HTTPException(status_code=404, detail="Control not found")
    return controls_db[control_id]


@router.put("/controls/{control_id}", response_model=ControlResponse)
async def update_control(control_id: str, control: ControlUpdate):
    """Update an existing control"""
    if control_id not in controls_db:
        raise HTTPException(status_code=404, detail="Control not found")
    
    existing = controls_db[control_id]
    update_data = control.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(existing, field, value)
    
    existing.updated_at = datetime.utcnow()
    controls_db[control_id] = existing
    return existing


@router.delete("/controls/{control_id}", status_code=204)
async def delete_control(control_id: str):
    """Delete a control"""
    if control_id not in controls_db:
        raise HTTPException(status_code=404, detail="Control not found")
    del controls_db[control_id]


# ============================================
# RISK ENDPOINTS
# ============================================

@router.post("/risks", response_model=RiskResponse, status_code=201)
async def create_risk(risk: RiskCreate):
    """Create a new risk"""
    if risk.risk_id in risks_db:
        raise HTTPException(status_code=400, detail="Risk ID already exists")
    
    risk_score = risk.probability * risk.impact
    risk_level = RiskLevel.LOW if risk_score <= 5 else \
                  RiskLevel.MEDIUM if risk_score <= 10 else \
                  RiskLevel.HIGH if risk_score <= 15 else RiskLevel.CRITICAL
    
    response = RiskResponse(
        id=len(risks_db) + 1,
        **risk.dict(),
        risk_score=risk_score,
        risk_level=risk_level,
        state_history=[]
    )
    risks_db[risk.risk_id] = response
    return response


@router.get("/risks", response_model=List[RiskResponse])
async def list_risks(
    status: Optional[EntityStatus] = None,
    category: Optional[RiskCategory] = None,
    level: Optional[RiskLevel] = None,
    limit: int = 100,
    offset: int = 0
):
    """List all risks with optional filters"""
    results = list(risks_db.values())
    
    if status:
        results = [r for r in results if r.status == status]
    if category:
        results = [r for r in results if r.risk_category == category]
    if level:
        results = [r for r in results if r.risk_level == level]
    
    return results[offset:offset + limit]


@router.get("/risks/{risk_id}", response_model=RiskResponse)
async def get_risk(risk_id: str):
    """Get a specific risk by ID"""
    if risk_id not in risks_db:
        raise HTTPException(status_code=404, detail="Risk not found")
    return risks_db[risk_id]


@router.put("/risks/{risk_id}", response_model=RiskResponse)
async def update_risk(risk_id: str, risk: RiskCreate):
    """Update an existing risk"""
    if risk_id not in risks_db:
        raise HTTPException(status_code=404, detail="Risk not found")
    
    existing = risks_db[risk_id]
    update_data = risk.dict(exclude_unset=True)
    
    # Recalculate risk score if probability or impact changed
    if 'probability' in update_data or 'impact' in update_data:
        prob = update_data.get('probability', existing.probability)
        imp = update_data.get('impact', existing.impact)
        existing.risk_score = prob * imp
        existing.risk_level = RiskLevel.LOW if existing.risk_score <= 5 else \
                              RiskLevel.MEDIUM if existing.risk_score <= 10 else \
                              RiskLevel.HIGH if existing.risk_score <= 15 else RiskLevel.CRITICAL
    
    for field, value in update_data.items():
        setattr(existing, field, value)
    
    existing.updated_at = datetime.utcnow()
    risks_db[risk_id] = existing
    return existing


# ============================================
# MODEL ENDPOINTS
# ============================================

@router.post("/models", response_model=ModelResponse, status_code=201)
async def create_model(model: ModelCreate):
    """Create a new AI model entry"""
    if model.model_id in models_db:
        raise HTTPException(status_code=400, detail="Model ID already exists")
    
    response = ModelResponse(
        id=len(models_db) + 1,
        **model.dict(),
        approval_workflow={
            "required_approvers": [],
            "current_stage": "Draft",
            "started_at": None,
            "completed_at": None
        },
        bias_testing={"tested": False},
        performance_metrics={},
        monitoring_config={"drift_detection_enabled": False},
        state_history=[]
    )
    models_db[model.model_id] = response
    return response


@router.get("/models", response_model=List[ModelResponse])
async def list_models(
    status: Optional[EntityStatus] = None,
    risk_tier: Optional[RiskLevel] = None,
    limit: int = 100,
    offset: int = 0
):
    """List all AI models"""
    results = list(models_db.values())
    
    if status:
        results = [m for m in results if m.approval_status == status]
    if risk_tier:
        results = [m for m in results if m.risk_tier == risk_tier]
    
    return results[offset:offset + limit]


@router.get("/models/{model_id}", response_model=ModelResponse)
async def get_model(model_id: str):
    """Get a specific model by ID"""
    if model_id not in models_db:
        raise HTTPException(status_code=404, detail="Model not found")
    return models_db[model_id]


# ============================================
# KPI ENDPOINTS
# ============================================

@router.post("/kpis", response_model=KPIResponse, status_code=201)
async def create_kpi(kpi: KPICreate):
    """Create a new KPI"""
    if kpi.kpi_id in kpis_db:
        raise HTTPException(status_code=400, detail="KPI ID already exists")
    
    response = KPIResponse(
        id=len(kpis_db) + 1,
        **kpi.dict(),
        current_value=None,
        state_history=[]
    )
    kpis_db[kpi.kpi_id] = response
    return response


@router.get("/kpis", response_model=List[KPIResponse])
async def list_kpis(
    status: Optional[EntityStatus] = None,
    category: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """List all KPIs"""
    results = list(kpis_db.values())
    
    if status:
        results = [k for k in results if k.status == status]
    if category:
        results = [k for k in results if k.kpi_category == category]
    
    return results[offset:offset + limit]


@router.get("/kpis/{kpi_id}", response_model=KPIResponse)
async def get_kpi(kpi_id: str):
    """Get a specific KPI by ID"""
    if kpi_id not in kpis_db:
        raise HTTPException(status_code=404, detail="KPI not found")
    return kpis_db[kpi_id]


@router.put("/kpis/{kpi_id}/value")
async def update_kpi_value(kpi_id: str, value: float):
    """Update KPI current value and check thresholds"""
    if kpi_id not in kpis_db:
        raise HTTPException(status_code=404, detail="KPI not found")
    
    kpi = kpis_db[kpi_id]
    old_value = kpi.current_value
    kpi.current_value = value
    kpi.updated_at = datetime.utcnow()
    
    # Check thresholds
    thresholds = kpi.threshold_config
    status_changed = False
    new_status = kpi.status
    
    if "warning_threshold" in thresholds and "critical_threshold" in thresholds:
        if value >= thresholds.get("critical_threshold", float('inf')):
            new_status = EntityStatus.UNDER_REVIEW
            status_changed = True
        elif value >= thresholds.get("warning_threshold", float('inf')):
            new_status = EntityStatus.UNDER_REVIEW
            status_changed = True
        elif value >= kpi.target_value:
            new_status = EntityStatus.MET
            status_changed = True
        elif value < kpi.target_value * 0.8:
            new_status = EntityStatus.NOT_MET
            status_changed = True
    
    if status_changed:
        old_status = kpi.status
        kpi.status = new_status
        # Record state transition
        kpi.state_history.append({
            "from_state": old_status,
            "to_state": new_status,
            "changed_at": datetime.utcnow().isoformat(),
            "reason": "value_update"
        })
    
    kpis_db[kpi_id] = kpi
    
    return {
        "kpi_id": kpi_id,
        "old_value": old_value,
        "new_value": value,
        "status": kpi.status,
        "status_changed": status_changed
    }


# ============================================
# STATE MACHINE ENDPOINTS
# ============================================

@router.post("/state/transition", response_model=StateTransitionResponse)
async def transition_state(request: StateTransitionRequest):
    """Execute a state transition on a governance entity"""
    entity_type = request.entity_type.value
    
    # Get the entity
    entity_db = {
        "Control": controls_db,
        "Risk": risks_db,
        "Model": models_db,
        "KPI": kpis_db
    }.get(entity_type)
    
    if not entity_db or request.entity_id not in entity_db:
        raise HTTPException(status_code=404, detail=f"{entity_type} not found")
    
    entity = entity_db[request.entity_id]
    current_state = entity.status.value if hasattr(entity.status, 'value') else str(entity.status)
    target_state = request.to_state.value if hasattr(request.to_state, 'value') else str(request.to_state)
    
    # Validate transition
    state_machine = STATE_MACHINES.get(entity_type, {})
    allowed_states = state_machine.get("states", {}).get(current_state, {}).get("allowed_transitions", [])
    
    if target_state not in allowed_states:
        return StateTransitionResponse(
            transition_id=str(uuid.uuid4()),
            entity_type=entity_type,
            entity_id=request.entity_id,
            from_state=current_state,
            to_state=target_state,
            trigger=request.trigger,
            success=False,
            message=f"Invalid transition from {current_state} to {target_state}. Allowed: {allowed_states}",
            executed_at=datetime.utcnow()
        )
    
    # Execute transition
    old_status = entity.status
    entity.status = request.to_state
    entity.updated_at = datetime.utcnow()
    
    # Record transition in state history
    if hasattr(entity, 'state_history'):
        entity.state_history.append({
            "from_state": current_state,
            "to_state": target_state,
            "trigger": request.trigger,
            "reason": request.reason,
            "changed_at": datetime.utcnow().isoformat(),
            "approved_by": request.approved_by
        })
    
    entity_db[request.entity_id] = entity
    
    return StateTransitionResponse(
        transition_id=str(uuid.uuid4()),
        entity_type=entity_type,
        entity_id=request.entity_id,
        from_state=current_state,
        to_state=target_state,
        trigger=request.trigger,
        success=True,
        message=f"Successfully transitioned from {current_state} to {target_state}",
        executed_at=datetime.utcnow(),
        auto_executed=False
    )


@router.get("/state/history/{entity_type}/{entity_id}", response_model=StateHistoryResponse)
async def get_state_history(entity_type: str, entity_id: str):
    """Get state transition history for an entity"""
    entity_db = {
        "Control": controls_db,
        "Risk": risks_db,
        "Model": models_db,
        "KPI": kpis_db
    }.get(entity_type)
    
    if not entity_db or entity_id not in entity_db:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    entity = entity_db[entity_id]
    transitions = entity.state_history if hasattr(entity, 'state_history') else []
    
    return StateHistoryResponse(
        entity_type=entity_type,
        entity_id=entity_id,
        transitions=transitions
    )


@router.get("/state/valid-transitions/{entity_type}/{entity_id}")
async def get_valid_transitions(entity_type: str, entity_id: str):
    """Get valid next states for an entity"""
    entity_db = {
        "Control": controls_db,
        "Risk": risks_db,
        "Model": models_db,
        "KPI": kpis_db
    }.get(entity_type)
    
    if not entity_db or entity_id not in entity_db:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    entity = entity_db[entity_id]
    current_state = entity.status.value if hasattr(entity.status, 'value') else str(entity.status)
    
    state_machine = STATE_MACHINES.get(entity_type, {})
    allowed_states = state_machine.get("states", {}).get(current_state, {}).get("allowed_transitions", [])
    
    return {
        "entity_type": entity_type,
        "entity_id": entity_id,
        "current_state": current_state,
        "valid_transitions": allowed_states
    }


# ============================================
# TELEMETRY ENDPOINTS
# ============================================

@router.get("/telemetry/summary", response_model=TelemetrySummary)
async def get_telemetry_summary():
    """Get overall governance telemetry summary"""
    
    # Calculate metrics
    total_controls = len(controls_db)
    active_controls = len([c for c in controls_db.values() if c.status == EntityStatus.ACTIVE])
    violated_controls = len([c for c in controls_db.values() if c.status == EntityStatus.VIOLATED])
    
    total_risks = len(risks_db)
    active_risks = len([r for r in risks_db.values() if r.status == EntityStatus.ACTIVE])
    critical_risks = len([r for r in risks_db.values() if r.risk_level == RiskLevel.CRITICAL])
    
    total_models = len(models_db)
    deployed_models = len([m for m in models_db.values() if m.approval_status == EntityStatus.ACTIVE])
    
    total_kpis = len(kpis_db)
    active_kpis = len([k for k in kpis_db.values() if k.status == EntityStatus.ACTIVE])
    met_kpis = len([k for k in kpis_db.values() if k.status == EntityStatus.MET])
    
    # Calculate compliance score
    if total_controls > 0:
        compliance_score = (active_controls / total_controls) * 100
    else:
        compliance_score = 0.0
    
    # Build risk heatmap data
    risk_heatmap = {}
    for risk in risks_db.values():
        key = f"{risk.probability},{risk.impact}"
        risk_heatmap[key] = risk_heatmap.get(key, 0) + 1
    
    return TelemetrySummary(
        total_controls=total_controls,
        active_controls=active_controls,
        violated_controls=violated_controls,
        total_risks=total_risks,
        active_risks=active_risks,
        critical_risks=critical_risks,
        total_models=total_models,
        deployed_models=deployed_models,
        total_kpis=total_kpis,
        active_kpis=active_kpis,
        met_kpis=met_kpis,
        compliance_score=round(compliance_score, 2),
        risk_heatmap_data=risk_heatmap
    )


@router.get("/telemetry/compliance/{framework}", response_model=ComplianceScoreResponse)
async def get_compliance_score(framework: str = "ISO27001"):
    """Get compliance score for a specific framework"""
    total_controls = len(controls_db)
    active_controls = len([c for c in controls_db.values() if c.status == EntityStatus.ACTIVE])
    
    if total_controls > 0:
        score = (active_controls / total_controls) * 100
    else:
        score = 0.0
    
    # Calculate by category
    by_category = {}
    for category in ControlCategory:
        cat_controls = [c for c in controls_db.values() if c.control_category == category]
        cat_active = len([c for c in cat_controls if c.status == EntityStatus.ACTIVE])
        by_category[category.value] = {
            "total": len(cat_controls),
            "compliant": cat_active,
            "non_compliant": len(cat_controls) - cat_active
        }
    
    return ComplianceScoreResponse(
        framework=framework,
        score=round(score, 2),
        total_controls=total_controls,
        compliant_controls=active_controls,
        non_compliant_controls=total_controls - active_controls,
        by_category=by_category
    )


# ============================================
# DASHBOARD ENDPOINTS
# ============================================

@router.post("/dashboards", response_model=DashboardResponse, status_code=201)
async def create_dashboard(dashboard: DashboardCreate):
    """Create a new dashboard"""
    if dashboard.dashboard_id in dashboards_db:
        raise HTTPException(status_code=400, detail="Dashboard ID already exists")
    
    response = DashboardResponse(
        id=len(dashboards_db) + 1,
        **dashboard.dict(),
        created_by="system",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    dashboards_db[dashboard.dashboard_id] = response
    return response


@router.get("/dashboards", response_model=List[DashboardResponse])
async def list_dashboards(
    dashboard_type: Optional[str] = None,
    is_default: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0
):
    """List all dashboards"""
    results = list(dashboards_db.values())
    
    if dashboard_type:
        results = [d for d in results if d.dashboard_type == dashboard_type]
    if is_default is not None:
        results = [d for d in results if d.is_default == is_default]
    
    return results[offset:offset + limit]


@router.get("/dashboards/{dashboard_id}", response_model=DashboardResponse)
async def get_dashboard(dashboard_id: str):
    """Get a specific dashboard"""
    if dashboard_id not in dashboards_db:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    return dashboards_db[dashboard_id]


# ============================================
# VIOLATION ENDPOINTS
# ============================================

@router.post("/violations", response_model=ViolationResponse, status_code=201)
async def create_violation(violation: ViolationCreate):
    """Report a new violation"""
    violation_id = f"VIO-{uuid.uuid4().hex[:8].upper()}"
    
    response = ViolationResponse(
        id=len(violations_db) + 1,
        violation_id=violation_id,
        **violation.dict(),
        status="Open",
        detected_at=datetime.utcnow(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    violations_db[violation_id] = response
    return response


@router.get("/violations", response_model=List[ViolationResponse])
async def list_violations(
    status: Optional[str] = None,
    severity: Optional[RiskLevel] = None,
    entity_type: Optional[EntityType] = None,
    limit: int = 100,
    offset: int = 0
):
    """List all violations"""
    results = list(violations_db.values())
    
    if status:
        results = [v for v in results if v.status == status]
    if severity:
        results = [v for v in results if v.severity == severity]
    if entity_type:
        results = [v for v in results if v.entity_type == entity_type]
    
    return results[offset:offset + limit]


@router.get("/violations/{violation_id}", response_model=ViolationResponse)
async def get_violation(violation_id: str):
    """Get a specific violation"""
    if violation_id not in violations_db:
        raise HTTPException(status_code=404, detail="Violation not found")
    return violations_db[violation_id]


@router.put("/violations/{violation_id}/remediate")
async def remediate_violation(
    violation_id: str,
    remediation_plan: str,
    remediation_owner: str,
    remediation_deadline: datetime
):
    """Update violation with remediation plan"""
    if violation_id not in violations_db:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    violation = violations_db[violation_id]
    violation.remediation_plan = remediation_plan
    violation.remediation_owner = remediation_owner
    violation.remediation_deadline = remediation_deadline
    violation.status = "Under Investigation"
    violation.updated_at = datetime.utcnow()
    
    violations_db[violation_id] = violation
    return violation


@router.put("/violations/{violation_id}/close")
async def close_violation(
    violation_id: str,
    closure_reason: str,
    closure_status: str = "Closed"
):
    """Close a violation"""
    if violation_id not in violations_db:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    violation = violations_db[violation_id]
    violation.status = closure_status
    violation.closure_reason = closure_reason
    violation.closed_at = datetime.utcnow()
    violation.updated_at = datetime.utcnow()
    
    violations_db[violation_id] = violation
    return violation


# ============================================
# WEBSOCKET FOR REAL-TIME UPDATES
# ============================================

class ConnectionManager:
    """WebSocket connection manager for real-time telemetry"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass


manager = ConnectionManager()


@router.websocket("/ws/telemetry")
async def telemetry_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time telemetry updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Send telemetry update every 5 seconds
            await asyncio.sleep(5)
            
            summary = await get_telemetry_summary()
            await manager.broadcast({
                "type": "telemetry_update",
                "data": summary.dict(),
                "timestamp": datetime.utcnow().isoformat()
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@router.websocket("/ws/violations")
async def violations_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time violation alerts"""
    await manager.connect(websocket)
    try:
        while True:
            # Check for new violations every 10 seconds
            await asyncio.sleep(10)
            
            open_violations = [v for v in violations_db.values() if v.status == "Open"]
            critical = [v for v in open_violations if v.severity == RiskLevel.CRITICAL]
            
            if critical:
                await manager.broadcast({
                    "type": "critical_violation",
                    "data": {"count": len(critical), "violations": [v.dict() for v in critical]},
                    "timestamp": datetime.utcnow().isoformat()
                })
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ============================================
# AUTO-ENFORCEMENT ENDPOINTS
# ============================================

@router.post("/enforce/check-all")
async def check_all_entities(background_tasks: BackgroundTasks):
    """Trigger enforcement check on all entities"""
    # This would run background checks for compliance violations
    # and auto-transition entities based on rules
    
    results = {
        "controls_checked": len(controls_db),
        "risks_checked": len(risks_db),
        "models_checked": len(models_db),
        "kpis_checked": len(kpis_db),
        "violations_detected": 0,
        "auto_transitions": 0,
        "alerts_generated": 0
    }
    
    # Check controls for violations
    for control in controls_db.values():
        if control.status == EntityStatus.ACTIVE:
            # Check if next test is overdue
            if control.next_test_due and control.next_test_due < datetime.utcnow():
                results["violations_detected"] += 1
                # Auto-transition to Violated
                control.status = EntityStatus.VIOLATED
                control.state_history.append({
                    "from_state": "Active",
                    "to_state": "Violated",
                    "trigger": "auto_enforcement",
                    "reason": "Test overdue",
                    "changed_at": datetime.utcnow().isoformat()
                })
                results["auto_transitions"] += 1
    
    # Check KPIs for threshold breaches
    for kpi in kpis_db.values():
        if kpi.status == EntityStatus.ACTIVE and kpi.current_value is not None:
            thresholds = kpi.threshold_config
            if "critical_threshold" in thresholds and kpi.current_value >= thresholds["critical_threshold"]:
                results["violations_detected"] += 1
                kpi.status = EntityStatus.UNDER_REVIEW
                kpi.state_history.append({
                    "from_state": "Active",
                    "to_state": "Under Review",
                    "trigger": "auto_enforcement",
                    "reason": "Critical threshold breached",
                    "changed_at": datetime.utcnow().isoformat()
                })
                results["auto_transitions"] += 1
                results["alerts_generated"] += 1
    
    return {
        "status": "completed",
        "results": results,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/enforce/pending-actions")
async def get_pending_enforcement_actions():
    """Get list of pending enforcement actions"""
    actions = []
    
    # Check for overdue tests
    for control in controls_db.values():
        if control.status == EntityStatus.ACTIVE and control.next_test_due:
            if control.next_test_due < datetime.utcnow():
                actions.append({
                    "action_type": "control_test_overdue",
                    "entity_type": "Control",
                    "entity_id": control.control_id,
                    "control_name": control.control_name,
                    "due_date": control.next_test_due.isoformat(),
                    "severity": "High"
                })
    
    # Check for KPI threshold breaches
    for kpi in kpis_db.values():
        if kpi.status == EntityStatus.ACTIVE and kpi.current_value is not None:
            thresholds = kpi.threshold_config
            if "critical_threshold" in thresholds and kpi.current_value >= thresholds["critical_threshold"]:
                actions.append({
                    "action_type": "kpi_threshold_breach",
                    "entity_type": "KPI",
                    "entity_id": kpi.kpi_id,
                    "kpi_name": kpi.kpi_name,
                    "current_value": kpi.current_value,
                    "threshold": thresholds["critical_threshold"],
                    "severity": "Critical"
                })
    
    # Check for open violations
    for violation in violations_db.values():
        if violation.status == "Open":
            actions.append({
                "action_type": "violation_open",
                "entity_type": violation.entity_type,
                "entity_id": violation.entity_id,
                "violation_id": violation.violation_id,
                "severity": violation.severity.value,
                "detected_at": violation.detected_at.isoformat()
            })
    
    return {
        "total_actions": len(actions),
        "actions": actions
    }


# ============================================
# EXPORT ENDPOINTS
# ============================================

@router.get("/export/{entity_type}")
async def export_entities(entity_type: str, format: str = "json"):
    """Export governance entities"""
    entity_db = {
        "controls": controls_db,
        "risks": risks_db,
        "models": models_db,
        "kpis": kpis_db,
        "dashboards": dashboards_db,
        "violations": violations_db
    }.get(entity_type.lower())
    
    if not entity_db:
        raise HTTPException(status_code=400, detail="Invalid entity type")
    
    if format == "json":
        return {
            "entity_type": entity_type,
            "count": len(entity_db),
            "data": [v.dict() for v in entity_db.values()],
            "exported_at": datetime.utcnow().isoformat()
        }
    else:
        raise HTTPException(status_code=400, detail="Unsupported format. Use 'json'")


# ============================================
# APPLICATION FACTORY (for FastAPI)
# ============================================

def create_app() -> APIRouter:
    """Create and configure the Governance OS API"""
    return router


# Default export
__all__ = ["router", "create_app", "EntityType", "EntityStatus", "RiskLevel"]
