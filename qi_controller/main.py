"""FastAPI application for qi-controller."""

from contextlib import asynccontextmanager
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from qi_controller.controller import QuotientController
from qi_controller.logger import DecisionLogger
from qi_controller.models import PolicyMode
from qi_controller.store import SessionStore


# Pydantic models for API
class SessionCreateRequest(BaseModel):
    """Request to create a new session."""
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session ID. If not provided, one will be generated."
    )


class SessionCreateResponse(BaseModel):
    """Response for session creation."""
    session_id: str
    q: float
    message: str


class RunRequest(BaseModel):
    """Request to run controller decision."""
    session_id: str = Field(description="Session ID to use for this run")
    resource_usage: list[float] = Field(
        description="Resource usage vector for energy calculation"
    )


class RunResponse(BaseModel):
    """Response from controller run."""
    decision: str
    run_id: str
    session_id: str
    q_value: float
    energy: float
    mode: str
    policy_version: str


# Global state
store = SessionStore()
logger = DecisionLogger()
# Initialize controller immediately for compatibility with TestClient
controller = QuotientController(mode=PolicyMode.SHADOW)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    # Startup: controller is already initialized globally
    yield
    # Shutdown: cleanup if needed
    pass


# Create FastAPI app
app = FastAPI(
    title="Qi-Controller",
    description="A quotient-based controller using FastAPI",
    version="0.1.0",
    lifespan=lifespan,
)


@app.post("/session", response_model=SessionCreateResponse)
async def create_session(request: SessionCreateRequest):
    """
    Create a new session with initial quotient state.
    
    Args:
        request: Session creation request with optional session_id
        
    Returns:
        Session details including session_id and initial Q value
    """
    # Generate session_id if not provided
    session_id = request.session_id or str(uuid4())
    
    # Check if session already exists
    if store.session_exists(session_id):
        raise HTTPException(
            status_code=409,
            detail=f"Session {session_id} already exists"
        )
    
    # Create new session
    state = store.create_session(session_id)
    
    # Log session creation
    logger.log_session_created(session_id)
    
    return SessionCreateResponse(
        session_id=state.session_id,
        q=state.q,
        message="Session created successfully"
    )


@app.post("/run", response_model=RunResponse)
async def run_controller(request: RunRequest):
    """
    Run the controller to make a decision based on resource usage.
    
    Args:
        request: Run request with session_id and resource_usage
        
    Returns:
        Decision details including ALLOW/DENY, Q value, energy, etc.
    """
    # Get session state
    state = store.get_session(request.session_id)
    if not state:
        raise HTTPException(
            status_code=404,
            detail=f"Session {request.session_id} not found"
        )
    
    # Make decision using controller
    decision = controller.make_decision(state, request.resource_usage)
    
    # Log decision
    logger.log_decision(decision)
    
    return RunResponse(
        decision=decision.decision.value,
        run_id=decision.run_id,
        session_id=decision.session_id,
        q_value=decision.q_value,
        energy=decision.energy,
        mode=decision.mode.value,
        policy_version=decision.policy_version,
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "mode": controller.mode.value if controller else "not_initialized"
    }
