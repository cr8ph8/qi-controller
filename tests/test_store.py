"""Tests for session store."""

import pytest

from qi_controller.models import QuotientState
from qi_controller.store import SessionStore


def test_create_session():
    """Test creating a new session."""
    store = SessionStore()
    session_id = "test-session-1"
    
    state = store.create_session(session_id)
    
    assert state.session_id == session_id
    assert state.q == 0.0
    assert store.session_exists(session_id)


def test_get_session():
    """Test retrieving a session."""
    store = SessionStore()
    session_id = "test-session-1"
    
    # Create session
    created_state = store.create_session(session_id)
    
    # Retrieve session
    retrieved_state = store.get_session(session_id)
    
    assert retrieved_state is created_state
    assert retrieved_state.session_id == session_id


def test_get_nonexistent_session():
    """Test getting a session that doesn't exist."""
    store = SessionStore()
    
    state = store.get_session("nonexistent")
    
    assert state is None


def test_session_exists():
    """Test checking if session exists."""
    store = SessionStore()
    session_id = "test-session-1"
    
    assert not store.session_exists(session_id)
    
    store.create_session(session_id)
    
    assert store.session_exists(session_id)


def test_delete_session():
    """Test deleting a session."""
    store = SessionStore()
    session_id = "test-session-1"
    
    # Create session
    store.create_session(session_id)
    assert store.session_exists(session_id)
    
    # Delete session
    result = store.delete_session(session_id)
    
    assert result is True
    assert not store.session_exists(session_id)


def test_delete_nonexistent_session():
    """Test deleting a session that doesn't exist."""
    store = SessionStore()
    
    result = store.delete_session("nonexistent")
    
    assert result is False


def test_get_all_sessions():
    """Test getting all sessions."""
    store = SessionStore()
    
    # Initially empty
    assert len(store.get_all_sessions()) == 0
    
    # Create multiple sessions
    store.create_session("session-1")
    store.create_session("session-2")
    store.create_session("session-3")
    
    all_sessions = store.get_all_sessions()
    
    assert len(all_sessions) == 3
    assert "session-1" in all_sessions
    assert "session-2" in all_sessions
    assert "session-3" in all_sessions


def test_session_state_persistence():
    """Test that session state changes persist in store."""
    store = SessionStore()
    session_id = "test-session"
    
    # Create session
    state = store.create_session(session_id)
    
    # Modify state
    state.update_quotient(10.5)
    
    # Retrieve session again
    retrieved_state = store.get_session(session_id)
    
    # Changes should persist (same object reference)
    assert retrieved_state.q == 10.5
