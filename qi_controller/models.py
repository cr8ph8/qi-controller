"""Data models for the quotient-based controller."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4


class PolicyMode(str, Enum):
    """Policy enforcement mode."""
    OFF = "off"
    SHADOW = "shadow"
    ENFORCE = "enforce"


class DecisionType(str, Enum):
    """Decision types for controller."""
    ALLOW = "ALLOW"
    DENY = "DENY"


@dataclass
class QuotientState:
    """Represents the current quotient state for a session."""
    session_id: str
    q: float = 0.0  # Current quotient value
    last_updated: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    def update_quotient(self, delta_q: float) -> None:
        """Update quotient by delta_q (ΔQ)."""
        self.q += delta_q
        self.last_updated = datetime.now(timezone.utc)


@dataclass
class Decision:
    """Represents a controller decision."""
    decision: DecisionType
    run_id: str
    session_id: str
    q_value: float
    energy: float
    mode: PolicyMode
    policy_version: str = "stub-v1"  # Stub only for now
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    def to_dict(self) -> dict:
        """Convert decision to dictionary for JSON serialization."""
        return {
            "decision": self.decision.value,
            "run_id": self.run_id,
            "session_id": self.session_id,
            "q_value": self.q_value,
            "energy": self.energy,
            "mode": self.mode.value,
            "policy_version": self.policy_version,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class RunRequest:
    """Request model for /run endpoint."""
    session_id: str
    resource_usage: list[float]  # Resource usage vector for energy calculation
