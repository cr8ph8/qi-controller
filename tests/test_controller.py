"""Tests for controller logic."""

import pytest

from qi_controller.controller import QuotientController
from qi_controller.models import DecisionType, PolicyMode, QuotientState


def test_calculate_energy():
    """Test energy calculation as sum of squares."""
    controller = QuotientController()
    
    # Test simple case
    energy = controller.calculate_energy([3, 4])
    assert energy == 9 + 16  # 3^2 + 4^2 = 25
    
    # Test with zeros
    energy = controller.calculate_energy([0, 0, 0])
    assert energy == 0
    
    # Test with negative values
    energy = controller.calculate_energy([-2, 3])
    assert energy == 4 + 9  # (-2)^2 + 3^2 = 13
    
    # Test with single value
    energy = controller.calculate_energy([5])
    assert energy == 25


def test_calculate_delta_q():
    """Test ΔQ calculation."""
    controller = QuotientController()
    
    # ΔQ should be -energy
    delta_q = controller.calculate_delta_q(10.0)
    assert delta_q == -10.0
    
    delta_q = controller.calculate_delta_q(0.0)
    assert delta_q == 0.0


def test_make_decision_shadow_mode():
    """Test decision making in shadow mode always returns ALLOW."""
    controller = QuotientController(mode=PolicyMode.SHADOW)
    state = QuotientState(session_id="test-session")
    
    decision = controller.make_decision(state, [3, 4])
    
    # Shadow mode always allows
    assert decision.decision == DecisionType.ALLOW
    assert decision.session_id == "test-session"
    assert decision.energy == 25  # 3^2 + 4^2
    assert decision.mode == PolicyMode.SHADOW
    assert decision.policy_version == "stub-v1"
    assert decision.run_id  # Should have a run_id
    
    # State should be updated with ΔQ = -25
    assert state.q == -25.0


def test_make_decision_off_mode():
    """Test decision making in off mode always returns ALLOW."""
    controller = QuotientController(mode=PolicyMode.OFF)
    state = QuotientState(session_id="test-session")
    
    decision = controller.make_decision(state, [2, 2])
    
    assert decision.decision == DecisionType.ALLOW
    assert decision.mode == PolicyMode.OFF
    assert decision.energy == 8  # 2^2 + 2^2


def test_make_decision_updates_state():
    """Test that making decisions updates the quotient state."""
    controller = QuotientController()
    state = QuotientState(session_id="test-session")
    
    # Initial state
    assert state.q == 0.0
    
    # First decision
    decision1 = controller.make_decision(state, [1, 1])  # energy = 2
    assert state.q == -2.0
    assert decision1.q_value == -2.0
    
    # Second decision
    decision2 = controller.make_decision(state, [2, 0])  # energy = 4
    assert state.q == -6.0  # -2 + (-4)
    assert decision2.q_value == -6.0


def test_make_decision_deterministic():
    """Test that decisions are deterministic given same inputs."""
    controller = QuotientController()
    state = QuotientState(session_id="test-session")
    
    resource_usage = [3, 4, 5]
    
    decision1 = controller.make_decision(state, resource_usage)
    
    # Reset state
    state.q = 0.0
    
    decision2 = controller.make_decision(state, resource_usage)
    
    # Results should be the same (except run_id which is unique)
    assert decision1.energy == decision2.energy
    assert decision1.q_value == decision2.q_value
    assert decision1.decision == decision2.decision
