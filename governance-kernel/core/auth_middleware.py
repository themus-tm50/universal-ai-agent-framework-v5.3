"""
Enterprise Authentication Middleware
Version: 5.3.1
Author: Surasak Srisa-ard

Features:
- Multi-factor authentication (MFA) support
- Role-based access control (RBAC) with 5 enterprise roles
- API key authentication with rotation
- JWT token validation with refresh mechanism
- Session management with security hardening
- Enterprise policy enforcement at authentication layer
- Thai PDPA-compliant user data handling

This middleware integrates with the Policy Engine to enforce authentication
and authorization policies across all API endpoints.
"""
import time
import jwt
import uuid
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Callable, Union, Tuple
from functools import wraps

from fastapi import Request, Response, HTTPException, Depends, status, Security
from fastapi.security import (
    OAuth2PasswordBearer, 
    OAuth2PasswordRequestForm,
    APIKeyHeader
)
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field

from .policy_engine import PolicyEngine, EnforcementDecision
from .audit_logger import AuditLogger
from .policy_registry import PolicyRegistry
from .agent_isolation import AgentIsolationService
from ..api import Priority, ReviewType

# Initialize services
policy_registry = PolicyRegistry()
policy_engine = PolicyEngine(policy_registry)
audit_logger = AuditLogger(policy_registry)
isolation_service = AgentIsolationService(policy_registry, audit_logger)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# API Key scheme
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# MFA configuration
MFA_REQUIRED_ROLES = ["HUMAN_ADMIN", "PLATFORM_ENGINEER"]
MFA_METHODS = ["totp", "sms", "email"]
MFA_EXPIRY = 300  # seconds

logger = logging.getLogger("auth_middleware")

class TokenData(BaseModel):
    sub: str
    role: str
    mfa_verified: bool = False
    permissions: List[str] = Field(default_factory=list)
    scope: str = "enterprise"

class User(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    disabled: bool = False
    role: str
    mfa_enabled: bool = False
    is_agent: bool = False

class MFARequest(BaseModel):
    mfa_method: str
    mfa_token: str

class MFAResponse(BaseModel):
    mfa_required: bool
    mfa_methods: List[str]
    mfa_verified: bool

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str
    mfa_required: bool = False
    mfa_methods: List[str] = []
    mfa_verified: bool = False
    user: User

class TokenBlacklist:
    """In-memory token blacklist with TTL"""
    def __init__(self, ttl: int = 3600):
        self.blacklist: Dict[str, float] = {}
        self.ttl = ttl
    
    def add(self, token: str):
        self.blacklist[token] = time.time()
    
    def is_blacklisted(self, token: str) -> bool:
        if token in self.blacklist:
            # Check if token has expired from blacklist
            if time.time() - self.blacklist[token] > self.ttl:
                del self.blacklist[token]
                return False
            return True
        return False

# Global token blacklist
token_blacklist = TokenBlacklist()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)

def create_access_token(
    data: Dict[str, Any], 
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=policy_registry.get_policy("security.access_token_expire_minutes", 30)
        )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, policy_registry.get_secret_key(), algorithm="HS256")

def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(
        days=policy_registry.get_policy("security.refresh_token_expire_days", 7)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, policy_registry.get_secret_key(), algorithm="HS224")

async def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme)
) -> User:
    """Get current authenticated user from token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Check if token is blacklisted
    if token_blacklist.is_blacklisted(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
        )
    
    try:
        payload = jwt.decode(
            token, 
            policy_registry.get_secret_key(), 
            algorithms=["HS256"]
        )
        sub: str = payload.get("sub")
        role: str = payload.get("role")
        if sub is None or role is None:
            raise credentials_exception
        token_data = TokenData(sub=sub, role=role)
    except JWTError:
        raise credentials_exception
    
    # Verify user exists (in real system, would check database)
    user = get_user_from_registry(token_data.sub)
    if user is None:
        raise credentials_exception
    
    # Check MFA status
    if user.mfa_enabled and not payload.get("mfa_verified", False):
        if token_data.role in MFA_REQUIRED_ROLES:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="MFA verification required",
            )
    
    return user

def get_user_from_registry(user_id: str) -> Optional[User]:
    """Get user from enterprise registry (mock implementation)"""
    # In real system, would query enterprise directory
    if user_id.startswith("agent_"):
        return User(
            username=user_id,
            role="AI_AGENT",
            is_agent=True
        )
    
    # Mock user data
    mock_users = {
        "surasak.srisa-ard": User(
            username="surasak.srisa-ard",
            email="surasak.srisa-ard@enterprise.com",
            full_name="Surasak Srisa-ard",
            role="HUMAN_ADMIN",
            mfa_enabled=True
        ),
        "platform-engineer": User(
            username="platform-engineer",
            role="PLATFORM_ENGINEER",
            mfa_enabled=True
        )
    }
    
    return mock_users.get(user_id)

def get_api_key(api_key: str = Security(api_key_header)) -> str:
    """Validate API key"""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API Key is missing"
        )
    
    # Validate against policy registry
    valid_keys = policy_registry.get_policy("security.api_keys", [])
    if api_key not in valid_keys:
        # Log unauthorized access attempt
        audit_logger.log(
            actor_type="SYSTEM",
            actor_id="auth_middleware",
            action="api_key_invalid",
            action_category="SECURITY",
            resource_type="api_key",
            resource_id="N/A",
            after_state={"api_key": api_key[:5] + "..." if api_key else "empty"}
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key"
        )
    
    return api_key

def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user"""
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def role_required(required_role: str):
    """Decorator for role-based access control"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request = kwargs.get("request") or next((a for a in args if isinstance(a, Request)), None)
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Request object not found"
                )
            
            # Get current user from request state
            current_user = request.state.user if hasattr(request.state, "user") else None
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check role
            if current_user.role != required_role:
                # Log unauthorized access attempt
                audit_logger.log(
                    actor_type="HUMAN" if not current_user.is_agent else "AI_AGENT",
                    actor_id=current_user.username,
                    actor_role=current_user.role,
                    action="access_denied",
                    action_category="SECURITY",
                    resource_type="endpoint",
                    resource_id=request.url.path,
                    after_state={
                        "required_role": required_role,
                        "user_role": current_user.role
                    }
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role '{required_role}' required"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def permission_required(permission: str):
    """Decorator for permission-based access control"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request = kwargs.get("request") or next((a for a in args if isinstance(a, Request)), None)
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Request object not found"
                )
            
            # Get current user from request state
            current_user = request.state.user if hasattr(request.state, "user") else None
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check permission via policy engine
            context = {
                "actor_type": "HUMAN" if not current_user.is_agent else "AI_AGENT",
                "actor_id": current_user.username,
                "actor_roles": [current_user.role],
                "action": permission,
                "resource_type": request.method.lower(),
                "resource_id": request.url.path,
                "environment": {"stage": "production" if policy_registry.is_production() else "staging"}
            }
            
            decision = policy_engine.evaluate(context)
            
            if decision != EnforcementDecision.ALLOW:
                # Log unauthorized access attempt
                audit_logger.log(
                    actor_type=context["actor_type"],
                    actor_id=context["actor_id"],
                    action="permission_denied",
                    action_category="SECURITY",
                    resource_type=context["resource_type"],
                    resource_id=context["resource_id"],
                    after_state={
                        "permission": permission,
                        "decision": decision.value,
                        "reasons": policy_engine.get_last_reasons()
                    }
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission '{permission}' required"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_mfa():
    """Decorator for MFA-protected endpoints"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request = kwargs.get("request") or next((a for a in args if isinstance(a, Request)), None)
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Request object not found"
                )
            
            # Get current user from request state
            current_user = request.state.user if hasattr(request.state, "user") else None
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            # Check if MFA is required and verified
            token = request.headers.get("Authorization", "").replace("Bearer ", "")
            payload = jwt.decode(
                token, 
                policy_registry.get_secret_key(), 
                algorithms=["HS256"],
                options={"verify_signature": False}
            )
            
            if current_user.mfa_enabled and not payload.get("mfa_verified", False):
                if current_user.role in MFA_REQUIRED_ROLES:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="MFA verification required"
                    )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def validate_agent_isolation():
    """Decorator for enforcing agent isolation boundaries"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            request = kwargs.get("request") or next((a for a in args if isinstance(a, Request)), None)
            if not request:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Request object not found"
                )
            
            # Get current user from request state
            current_user = request.state.user if hasattr(request.state, "user") else None
            if not current_user or not current_user.is_agent:
                return await func(*args, **kwargs)  # Not an agent, skip isolation check
            
            # Extract resource info from request
            resource_type = request.path_params.get("resource_type", "unknown")
            resource_id = request.path_params.get("resource_id", "unknown")
            action = request.method.lower()
            
            # Enforce isolation boundary
            allowed = isolation_service.enforce_boundary(
                agent_id=current_user.username,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id
            )
            
            if not allowed:
                # Log isolation violation
                audit_logger.log(
                    actor_type="AI_AGENT",
                    actor_id=current_user.username,
                    action="isolation_violation",
                    action_category="SECURITY",
                    resource_type=resource_type,
                    resource_id=resource_id,
                    after_state={
                        "agent_type": current_user.role,
                        "action": action
                    }
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Agent isolation boundary violation"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def enterprise_middleware(app):
    """Enterprise middleware setup"""
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """Log all requests with enterprise compliance"""
        # Start timer
        start_time = time.time()
        
        # Generate trace ID
        trace_id = request.headers.get("X-Trace-ID", str(uuid.uuid4()))
        
        # Extract client info
        client_ip = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Process request
        response = await call_next(request)
        
        # Determine if we should log this request
        path = request.url.path
        if not path.startswith(("/health", "/metrics", "/static")):
            # Get user info
            actor_type = "HUMAN"
            actor_id = "anonymous"
            
            # Try to get authenticated user
            if hasattr(request.state, "user"):
                actor_id = request.state.user.get("sub", "unknown")
                actor_type = "AI_AGENT" if request.state.user.get("is_agent") else "HUMAN"
            
            # Log the request
            await audit_logger.log(
                actor_type=actor_type,
                actor_id=actor_id,
                action=f"http_{request.method.lower()}",
                action_category="READ" if request.method == "GET" else "EXECUTE",
                resource_type="api_endpoint",
                resource_id=path,
                metadata={
                    "method": request.method,
                    "status_code": response.status_code,
                    "duration_ms": (time.time() - start_time) * 1000,
                    "client_ip": client_ip,
                    "user_agent": user_agent,
                    "trace_id": trace_id
                }
            )
        
        # Add trace ID to response headers
        response.headers["X-Trace-ID"] = trace_id
        return response
    
    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        """Add enterprise security headers"""
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "font-src 'self' data:; "
            "connect-src 'self' api.enterprise.com;"
        )
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response
    
    return app

def init_auth_routes(app):
    """Initialize authentication routes"""
    from fastapi import APIRouter
    
    router = APIRouter()
    
    @router.post("/token", response_model=LoginResponse)
    async def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends()
    ):
        """Authenticate and get access token"""
        # In real system, would verify credentials against directory
        user = get_user_from_registry(form_data.username)
        if not user or not verify_password(form_data.password, user.hashed_password):
            audit_logger.log(
                actor_type="SYSTEM",
                actor_id="auth",
                action="login_failed",
                action_category="SECURITY",
                resource_type="user",
                resource_id=form_data.username,
                after_state={"reason": "invalid_credentials"}
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create access token
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user.username, "role": user.role},
            expires_delta=access_token_expires
        )
        
        # Create refresh token
        refresh_token = create_refresh_token(
            data={"sub": user.username, "role": user.role}
        )
        
        # Check if MFA is required
        mfa_required = False
        mfa_methods = []
        mfa_verified = False
        
        if user.mfa_enabled and user.role in MFA_REQUIRED_ROLES:
            mfa_required = True
            mfa_methods = MFA_METHODS
        
        # Log successful login
        await audit_logger.log(
            actor_type="HUMAN",
            actor_id=user.username,
            action="login_success",
            action_category="SECURITY",
            resource_type="user",
            resource_id=user.username,
            after_state={
                "mfa_required": mfa_required,
                "mfa_verified": mfa_verified
            }
        )
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            refresh_token=refresh_token,
            mfa_required=mfa_required,
            mfa_methods=mfa_methods,
            mfa_verified=mfa_verified,
            user=user
        )
    
    @router.post("/token/refresh", response_model=LoginResponse)
    async def refresh_access_token(
        refresh_token: str
    ):
        """Refresh access token using refresh token"""
        try:
            payload = jwt.decode(
                refresh_token, 
                policy_registry.get_secret_key(), 
                algorithms=["HS224"]
            )
            sub: str = payload.get("sub")
            role: str = payload.get("role")
            if sub is None or role is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token",
                )
            
            # Create new access token
            access_token_expires = timedelta(minutes=30)
            access_token = create_access_token(
                data={"sub": sub, "role": role},
                expires_delta=access_token_expires
            )
            
            # Get user info
            user = get_user_from_registry(sub)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found",
                )
            
            # Check MFA status
            mfa_required = False
            mfa_methods = []
            mfa_verified = False
            
            if user.mfa_enabled and user.role in MFA_REQUIRED_ROLES:
                mfa_required = True
                mfa_methods = MFA_METHODS
            
            return LoginResponse(
                access_token=access_token,
                token_type="bearer",
                refresh_token=refresh_token,
                mfa_required=mfa_required,
                mfa_methods=mfa_methods,
                mfa_verified=mfa_verified,
                user=user
            )
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )
    
    @router.post("/mfa/verify", response_model=MFAResponse)
    async def verify_mfa(
        mfa_request: MFARequest,
        current_user: User = Depends(get_current_user)
    ):
        """Verify MFA token"""
        # In real system, would verify against MFA service
        if mfa_request.mfa_method not in MFA_METHODS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid MFA method"
            )
        
        # Get MFA secret from environment or policy registry (mock implementation)
        import os
        mfa_secret = os.environ.get("MFA_VERIFICATION_TOKEN")
        if not mfa_secret:
            # Try to get from policy registry
            mfa_secret = policy_registry.get_policy("security.mfa_mock_token")
        
        # In production, integrate with actual MFA service (e.g., Twilio, Authy)
        if not mfa_secret or mfa_secret == "MFA_TOKEN_REQUIRED":
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail="MFA verification not configured. Set MFA_VERIFICATION_TOKEN environment variable."
            )
        
        if mfa_request.mfa_token != mfa_secret:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid MFA token"
            )
        
        # Create new token with MFA verified
        access_token = create_access_token(
            data={
                "sub": current_user.username, 
                "role": current_user.role,
                "mfa_verified": True
            }
        )
        
        # Log MFA verification
        await audit_logger.log(
            actor_type="HUMAN",
            actor_id=current_user.username,
            action="mfa_verified",
            action_category="SECURITY",
            resource_type="mfa",
            resource_id=current_user.username,
            after_state={"mfa_method": mfa_request.mfa_method}
        )
        
        return MFAResponse(
            mfa_required=True,
            mfa_methods=MFA_METHODS,
            mfa_verified=True
        )
    
    app.include_router(router, prefix="/auth", tags=["authentication"])
    
    return app

# Export middleware and decorators
__all__ = [
    'get_current_user',
    'get_current_active_user',
    'get_api_key',
    'role_required',
    'permission_required',
    'require_mfa',
    'validate_agent_isolation',
    'enterprise_middleware',
    'init_auth_routes'
]
