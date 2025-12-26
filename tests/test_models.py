"""Tests for data models."""

from datetime import datetime

import pytest

from qi_controller.models import (
    Decision,
    DecisionType,
    PolicyMode,
    QuotientState,
)


def test_quotient_state_initialization():
    """Test QuotientState initializes with correct defaults."""
    session_id = "test-session-1"
    state = QuotientState(session_id=session_id)
    
    assert state.session_id == session_id
    assert state.q == 0.0
    assert isinstance(state.last_updated, datetime)


def test_quotient_state_update():
    """Test QuotientState update_quotient method."""
    state = QuotientState(session_id="test-session")
    initial_time = state.last_updated
    
    # Update quotient
    state.update_quotient(5.0)
    
    assert state.q == 5.0
    assert state.last_updated >= initial_time
    
    # Update again
    state.update_quotient(-3.0)
    assert state.q == 2.0


def test_decision_to_dict():
    """Test Decision to_dict serialization."""
    decision = Decision(
        decision=DecisionType.ALLOW,
        run_id="run-123",
        session_id="session-456",
        q_value=10.5,
        energy=25.0,
        mode=PolicyMode.SHADOW,
        policy_version="v1.0",
    )
    
    result = decision.to_dict()
    
    assert result["decision"] == "ALLOW"
    assert result["run_id"] == "run-123"
    assert result["session_id"] == "session-456"
    assert result["q_value"] == 10.5
    assert result["energy"] == 25.0
    assert result["mode"] == "shadow"
    assert result["policy_version"] == "v1.0"
    assert "timestamp" in result


def test_policy_mode_enum():
    """Test PolicyMode enum values."""
    assert PolicyMode.OFF.value == "off"
    assert PolicyMode.SHADOW.value == "shadow"
    assert PolicyMode.ENFORCE.value == "enforce"


def test_decision_type_enum():
    """Test DecisionType enum values."""
    assert DecisionType.ALLOW.value == "ALLOW"
    assert DecisionType.DENY.value == "DENY"
